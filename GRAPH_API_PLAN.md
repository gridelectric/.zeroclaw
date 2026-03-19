# Phase 3 Microsoft Graph and M365 Connectors Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Add a production-usable Microsoft Graph connector family to Artemis with backend-owned delegated device-code auth, email operations first, and read-only SharePoint/OneDrive/OneNote access in the same phase.

**Architecture:** Artemis keeps Microsoft identity separate from LLM providers. The Rust backend owns Graph auth, token storage, connector health, sync state, approval gates, and Graph REST calls. The PWA remains a thin operator surface for connector status and login initiation; privileged actions stay in the backend and are exposed to the agent as explicit tools, not generic HTTP calls.

**Tech Stack:** Rust 2021, Tokio, Reqwest, Serde, Axum, existing Artemis runtime, macOS-first secret storage via system keychain, Microsoft Graph REST v1.0, Microsoft Entra delegated device authorization grant, local PWA status/connect UI.

---

## Summary

This plan replaces the current high-level Phase 3 bullets with a decision-complete implementation path. The user selected these decisions and they are now locked:

- Auth model: backend-owned delegated device code first
- Mailbox model: each user connects only their own mailbox
- Scope: email core plus broader Microsoft 365 read-only document access
- Non-mail Graph scope in this phase: SharePoint, OneDrive, and OneNote read/search only
- No shared mailboxes, no app permissions, no browser PKCE-first design, no write access to docs in this phase

The first shippable Phase 3 milestone is:

1. Sign in to Microsoft Graph from Artemis
2. Verify token health and tenant binding
3. Read inbox mail, fetch message/thread detail, create draft replies, send approved drafts, move/archive messages, and set categories
4. Read SharePoint sites and document libraries, OneDrive files, and OneNote notebooks/pages
5. Persist sync cursors and connector health in `.smart-env/`
6. Surface connector status in CLI, HTTP, and the local PWA
7. Expose Graph actions to the agent through explicit tool contracts with approval classes

This plan assumes a single Entra tenant and a local macOS operator environment.

## Microsoft Setup: Exact Tenant and App Registration Steps

### Entra app registration

Create one Entra app registration specifically for Artemis Phase 3.

- Name: `Artemis Local Graph`
- Supported account types: `Accounts in this organizational directory only`
- Platform: public client / mobile and desktop application
- Public client flows: enabled
- Client secret: do not create one for this phase
- Redirect URIs: not required for device code; do not add a web redirect just to satisfy habit
- Tenant: single tenant only

This choice is aligned with Microsoft’s current device authorization guidance and avoids building a second auth surface before it is needed. Source families to rely on during execution:
- [Microsoft identity platform device authorization grant](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-device-code)
- [Application registration in Microsoft Entra](https://learn.microsoft.com/en-us/graph/auth-register-app-v2)

### API permissions to add now

Add only delegated permissions. Do not add application permissions in this phase.

Required identity and refresh scopes:
- `User.Read`
- `openid`
- `profile`
- `offline_access`

Required mail scopes:
- `Mail.ReadWrite`
- `Mail.Send`
- `MailboxSettings.Read`

Required non-mail read-only scopes:
- `Files.Read`
- `Sites.Read.All`
- `Notes.Read`

Why this exact set:
- `Mail.ReadWrite` covers mail read plus reply-draft flows
- `Mail.Send` is required to actually send
- `MailboxSettings.Read` is needed for mailbox settings and category-related surfaces
- `Files.Read` covers the signed-in user’s OneDrive read access
- `Sites.Read.All` is needed for SharePoint site and library reads
- `Notes.Read` covers OneNote read-only access

Do not add these in Phase 3:
- `Mail.ReadWrite.Shared`
- `Mail.Send.Shared`
- `Files.ReadWrite`
- `Sites.ReadWrite.All`
- `Notes.ReadWrite`
- any Calendar write scope
- any application permission

### Consent and tenant validation

Because this is a business tenant, the plan assumes the operator can complete or obtain tenant consent.

Execution checklist:
- Add the delegated permissions above
- Grant admin consent if tenant policy requires it
- Validate that the signed-in test user can consent and can access their own mailbox and files
- Record the tenant ID, client ID, and tested user principal in operator notes
- Confirm the tenant’s SharePoint hostname for later config, for example `contoso.sharepoint.com`

If admin consent is blocked, Phase 3 stops before implementation claims success.

## Config and Secret Model

### New runtime config surface

Add a dedicated Graph config profile in the config layer. Do not overload `LlmConfig`.

New types to add:
- `MicrosoftGraphProfile`
- `GraphScopes`
- `GraphAuthority`
- `GraphResourceTargets`
- `GraphConnectorStatus`
- `GraphAuthState`
- `GraphSyncState`

Minimum fields:
- `tenant_id`
- `client_id`
- `authority_base_url`
- `graph_base_url`
- `scopes`
- `sharepoint_hosts`
- `default_site_paths`
- `mail_poll_interval_secs`
- `page_size`
- `enabled`

Environment variables to define:
- `MICROSOFT_GRAPH_ENABLED`
- `MICROSOFT_GRAPH_TENANT_ID`
- `MICROSOFT_GRAPH_CLIENT_ID`
- `MICROSOFT_GRAPH_AUTHORITY_BASE_URL`
- `MICROSOFT_GRAPH_BASE_URL`
- `MICROSOFT_GRAPH_SCOPES`
- `MICROSOFT_GRAPH_SHAREPOINT_HOSTS`
- `MICROSOFT_GRAPH_DEFAULT_SITES`
- `MICROSOFT_GRAPH_MAIL_POLL_INTERVAL_SECS`
- `MICROSOFT_GRAPH_PAGE_SIZE`

Use these defaults unless overridden:
- `MICROSOFT_GRAPH_ENABLED=false`
- `MICROSOFT_GRAPH_AUTHORITY_BASE_URL=https://login.microsoftonline.com`
- `MICROSOFT_GRAPH_BASE_URL=https://graph.microsoft.com/v1.0`
- `MICROSOFT_GRAPH_MAIL_POLL_INTERVAL_SECS=1800`
- `MICROSOFT_GRAPH_PAGE_SIZE=25`

### Secret storage and token policy

Use a backend secret-store abstraction, not plain Markdown and not `.env`, for tokens.

Decision:
- Primary token store: system keychain via a Rust keychain-compatible crate
- Development-only fallback: encrypted or plainly marked insecure local file under `.smart-env/dev-secrets/graph-token.json`
- Fallback must require an explicit unsafe flag such as `ARTEMIS_ALLOW_INSECURE_LOCAL_TOKEN_STORE=true`

Persist these token artifacts:
- access token
- refresh token if returned
- expiry time
- tenant ID
- account/user principal
- granted scope set

Never persist tokens in:
- vault root markdown files
- `memory/`
- `logs/`
- browser local storage

## Key Changes

### 1. Graph auth and connector foundation

Create a new `agent-core/src/graph/` module family.

Create:
- `agent-core/src/graph/mod.rs`
- `agent-core/src/graph/types.rs`
- `agent-core/src/graph/auth.rs`
- `agent-core/src/graph/client.rs`
- `agent-core/src/graph/error.rs`
- `agent-core/src/graph/state.rs`
- `agent-core/src/graph/status.rs`

Modify:
- `agent-core/src/config/types.rs`
- `agent-core/src/config/loader.rs`
- `agent-core/src/runtime.rs`
- `agent-core/src/cli.rs`
- `agent-core/src/http/routes.rs`
- `agent-core/src/lib.rs`

Auth behavior to implement:
- Start device code: `POST {authority}/{tenant}/oauth2/v2.0/devicecode`
- Poll token: `POST {authority}/{tenant}/oauth2/v2.0/token`
- Handle Microsoft standard device-flow pending states cleanly
- Cache tokens in the secret store
- Refresh before expiry when possible
- Re-run login when refresh fails or scopes no longer match config
- Bind status to a single signed-in user per local Artemis instance

CLI commands to add:
- `graph login`
- `graph logout`
- `graph status`

HTTP endpoints to add:
- `GET /connectors/graph/status`
- `POST /connectors/graph/device-code/start`
- `POST /connectors/graph/device-code/poll`
- `POST /connectors/graph/logout`

Do not add browser PKCE or OBO in this phase.

### 2. Mail service layer

Create:
- `agent-core/src/graph/mail.rs`

Modify:
- `agent-core/src/tools/email.rs`
- `agent-core/src/interaction.rs`
- `agent-core/src/prompt.rs`

Implement these mail operations using direct Graph REST with `reqwest`:
- inbox list
  - `GET /me/mailFolders/inbox/messages`
- message get
  - `GET /me/messages/{id}`
- thread get
  - `GET /me/messages/{id}` then conversation expansion by `conversationId`
- create reply draft
  - `POST /me/messages/{id}/createReply`
- send draft
  - `POST /me/messages/{id}/send`
- move or archive
  - `POST /me/messages/{id}/move`
- categorize
  - `PATCH /me/messages/{id}` with `categories`
- list master categories
  - mailbox settings/category surface as needed for validation

Mail service rules:
- `mail list`, `mail read`, and thread summary are external-read tools
- `draft reply` is an external-write-preparation tool but must not send
- `send draft`, `move`, and `categorize` require explicit approval
- all write actions must log an auditable record with message ID, mailbox, actor, and outcome

CLI commands to add:
- `mail sync`
- `mail list`
- `mail read --message-id <id>`
- `mail thread --message-id <id>`
- `mail draft-reply --message-id <id>`
- `mail send-draft --message-id <id>`
- `mail move --message-id <id> --destination <folder>`
- `mail categorize --message-id <id> --category <name>`

### 3. SharePoint, OneDrive, and OneNote read services

Create:
- `agent-core/src/graph/files.rs`
- `agent-core/src/graph/sites.rs`
- `agent-core/src/graph/onenote.rs`

Implement read-only operations only.

SharePoint:
- resolve site by hostname/path
- list accessible configured sites
- list drives/document libraries for a site
- list children in a folder/library
- fetch file metadata
- fetch file content for text-friendly formats first

OneDrive:
- list root children
- walk folders
- fetch file metadata
- fetch file content for supported read formats

OneNote:
- list notebooks
- list sections
- list pages
- fetch page content or HTML/body representation

CLI commands to add:
- `sites list`
- `sites drives --site <site-id-or-path>`
- `files list --drive <drive-id> --item <optional-folder-id>`
- `files read --drive <drive-id> --item <item-id>`
- `onenote notebooks`
- `onenote pages --section <id>`
- `onenote read --page <id>`

Rules:
- no file upload
- no file move
- no page create/edit
- no SharePoint write
- no broad crawler over the entire tenant
- require configured host allowlist for SharePoint hostnames

### 4. Sync state and heartbeat integration

Create or extend:
- `agent-core/src/graph/state.rs`
- `agent-core/src/heartbeat.rs`

Persist machine sync state only under `.smart-env/graph/`:
- `mail/delta.json`
- `mail/last_sync.json`
- `sites/cache.json`
- `files/cache.json`
- `onenote/cache.json`
- `connector-health.json`

Mail sync design:
- first sync may use paged listing
- after first stable sync, move to delta-query workflow for mail where practical
- store delta links and checkpoints
- keep sync idempotent and resumable
- never dump raw mailbox contents into vault memory

Heartbeat jobs to add after core mail commands work:
- `graph-token-check`
- `mail-sync`
- `mail-triage-candidates`
- `docs-refresh-index`

All heartbeat jobs remain read-only or dry-run until write operations and approvals are verified.

### 5. Agent tool layer and approval model

Create:
- `agent-core/src/graph/approvals.rs`

Modify:
- `agent-core/src/tools/email.rs`
- `agent-core/src/tools/calendar.rs` only for stubs or future placeholders
- `agent-core/src/interaction.rs`
- `agent-core/src/prompt.rs`
- `TOOLS.md`
- `CHANNELS.md`
- `HEARTBEAT.md`

Tool families to expose to the model:
- `graph.mail.list`
- `graph.mail.read`
- `graph.mail.thread`
- `graph.mail.draft_reply`
- `graph.mail.send_draft`
- `graph.mail.move`
- `graph.mail.categorize`
- `graph.sites.list`
- `graph.files.list`
- `graph.files.read`
- `graph.onenote.list`
- `graph.onenote.read`

Approval classes:
- `safe_external_read`
- `reviewable_write_prep`
- `explicit_external_write`

Prompt-builder changes:
- include live connector capability summary
- include auth state summary
- include approval class boundaries
- explicitly state that Graph is enabled only for the signed-in user’s own mailbox and approved configured document surfaces

### 6. HTTP and PWA operator surfaces

Modify:
- `agent-core/src/http/routes.rs`
- `web/src/lib/api.ts`
- `web/src/App.tsx`

Minimum HTTP additions:
- Graph connector status
- device code start/poll/logout
- optional read-only mailbox preview endpoint only if it materially reduces operator friction
- no public general-purpose write endpoints unless the PWA immediately needs them

Minimum PWA additions:
- connector status card
- `Connect Microsoft` action
- display device code, verification URL, polling state, signed-in account, and token health
- show Graph enabled/disabled state separately from LLM provider status
- show approval-required badge for any future mail-send or move/categorize UI action

The PWA is not the authority. It is only the operator control surface for backend-owned connector state.

### 7. Documentation and operator setup

Modify:
- `README.md`
- `TOOLS.md`
- `CHANNELS.md`
- `HEARTBEAT.md`
- `.env.example`
- `TASKS.md`

Documentation must include:
- exact Entra app registration steps
- exact delegated permissions list
- how to enable public client flows
- why no client secret is used in this phase
- required env vars and defaults
- local login flow
- how to inspect connector status
- how to revoke access and log out
- scope boundary for this phase
- explicit non-goals

## Task Breakdown

### Task 1: Lock the Graph contract in config and docs
- Add `MicrosoftGraphProfile` and related types
- Add Graph env parsing and validation
- Update `.env.example`, `README.md`, and `TOOLS.md`
- Write failing config-loader tests first
- Verify startup fails loudly on partial Graph config and succeeds on valid config

### Task 2: Implement secret store and auth state
- Add a secret-store trait and keychain-backed implementation
- Add explicit insecure local fallback for tests/dev only
- Write failing auth-state tests first
- Implement token serialization, expiry checks, and logout
- Verify no secrets leak to logs or markdown files

### Task 3: Implement device-code auth
- Write mocked tests for device-code start and token poll
- Implement device-code endpoint calls with robust error mapping
- Add CLI `graph login`, `graph logout`, `graph status`
- Add HTTP status/login/poll/logout routes
- Verify full mocked auth flow and one manual tenant login

### Task 4: Implement core Graph HTTP client
- Add request builder, headers, correlation IDs, retry/backoff for 429 and transient 5xx
- Centralize Graph error parsing
- Add tenant-bound base URL and scope assertions
- Verify request/response contracts with mock Graph fixtures

### Task 5: Implement mail read surfaces
- Add inbox list, message get, thread fetch
- Add paging and page-size handling
- Add sync-state checkpoint file format
- Verify with mocked Graph responses, then manual `mail list` against a test mailbox

### Task 6: Implement mail draft/send/move/category flows
- Add create-reply, send, move, categorize
- Add approval classes and audit log records
- Verify writes are blocked without approval
- Verify approved sends and moves with a test mailbox only

### Task 7: Implement SharePoint and OneDrive read-only flows
- Add site resolution and allowed-host validation
- Add drive and item listing
- Add file content fetch for supported formats
- Verify least-privilege read behavior against configured sites only

### Task 8: Implement OneNote read-only flows
- Add notebook, section, page list/read
- Normalize page content into a format the agent can summarize
- Verify read-only behavior and no write routes exist

### Task 9: Add heartbeat and sync-state integration
- Add token health check and mail sync jobs
- Write logs under `logs/heartbeat/` and machine state under `.smart-env/graph/`
- Verify dry-run mode first, then enabled read-only sync

### Task 10: Expose tool contracts to the agent
- Add Graph tool registry and approval checks
- Thread connector capability state into prompt assembly
- Verify the agent only advertises Graph when connected and scoped correctly

### Task 11: Add PWA operator controls
- Add connector status panel and Microsoft connect flow
- Show signed-in identity and health
- Verify device-code flow from the browser against backend endpoints without storing Graph tokens in the browser

### Task 12: Final documentation, acceptance verification, and checklist updates
- Update `TASKS.md` as each Phase 3 item lands
- Run tests, manual login, manual mailbox flow, and manual docs-read flow
- Update docs with exact operator steps and known limitations

## Public Interfaces and Type Changes

### New CLI
- `graph login`
- `graph logout`
- `graph status`
- `mail sync`
- `mail list`
- `mail read`
- `mail thread`
- `mail draft-reply`
- `mail send-draft`
- `mail move`
- `mail categorize`
- `sites list`
- `sites drives`
- `files list`
- `files read`
- `onenote notebooks`
- `onenote pages`
- `onenote read`

### New HTTP
- `GET /connectors/graph/status`
- `POST /connectors/graph/device-code/start`
- `POST /connectors/graph/device-code/poll`
- `POST /connectors/graph/logout`

### New runtime types
- `MicrosoftGraphProfile`
- `GraphAuthState`
- `GraphConnectorStatus`
- `GraphSyncState`
- `ApprovalClass`
- mail/document service request and reply types

## Test Plan

### Unit and contract tests
- Graph config parsing
- secret-store behavior
- device-code request and poll contracts
- token refresh and expiry behavior
- Graph error mapping
- approval gating
- SharePoint host allowlist enforcement

### Integration tests with mocks
- `graph login` mocked flow
- mail list and message fetch
- draft reply and send flow
- move and categorize flow
- site/drive/file listing
- OneNote notebook/page fetch
- HTTP connector endpoints
- PWA API adapter behavior

### Manual acceptance scenarios
1. Configure `.env` with tenant and client IDs only, start Artemis, confirm Graph is disabled but well-formed.
2. Run `graph login`, complete Microsoft verification, and confirm `graph status` shows connected user, tenant, scopes, and expiry.
3. Run `mail list`, `mail read`, and `mail thread` against the signed-in user’s mailbox.
4. Create a reply draft, inspect it, then send only after explicit approval.
5. Move a test message to another folder and apply a category with approval.
6. Read a configured SharePoint site, a OneDrive file, and a OneNote page.
7. Run heartbeat dry-run and confirm connector health plus sync intent are logged.
8. Open the PWA and verify Graph connect/status works without browser-side token persistence.

## Assumptions and Defaults

- Tenant model is single-tenant only.
- Auth model is delegated device code only in this phase.
- Mailbox model is signed-in user’s own mailbox only.
- Shared mailboxes, delegated send-as, and app permissions are out of scope.
- SharePoint, OneDrive, and OneNote are read-only in this phase.
- Calendar write, task write, Teams chat, webhooks, subscriptions, and browser PKCE are deferred.
- Graph access is implemented with direct REST calls over `reqwest`, not a Graph SDK.
  Inference: this is the safest Rust choice for Artemis because it preserves control over auth, retries, logging, and approval boundaries without introducing an unstable or unnecessary SDK dependency.
- macOS keychain is the primary secret store; insecure local token files are test-only.
- `TASKS.md` remains the execution ledger and must be checked off as work lands.

## Source References to Use During Execution

- [Microsoft identity platform device authorization grant](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-device-code)
- [Register your app with the Microsoft identity platform](https://learn.microsoft.com/en-us/graph/auth-register-app-v2)
- [Get access on behalf of a user](https://learn.microsoft.com/en-us/graph/auth-v2-user)
- [Microsoft Graph permissions reference](https://learn.microsoft.com/en-us/graph/permissions-reference)
- [List messages](https://learn.microsoft.com/en-us/graph/api/user-list-messages?view=graph-rest-1.0)
- [Create reply](https://learn.microsoft.com/en-us/graph/api/message-createreply?view=graph-rest-1.0)
- [Send mail](https://learn.microsoft.com/en-us/graph/api/user-sendmail?view=graph-rest-1.0)
- [Move message](https://learn.microsoft.com/en-us/graph/api/message-move?view=graph-rest-1.0)
- [Delta query for messages](https://learn.microsoft.com/en-us/graph/delta-query-messages)
- [Get SharePoint site](https://learn.microsoft.com/en-us/graph/api/site-get?view=graph-rest-1.0)
- [List DriveItem children](https://learn.microsoft.com/en-us/graph/api/driveitem-list-children?view=graph-rest-1.0)
- [Download DriveItem content](https://learn.microsoft.com/en-us/graph/api/driveitem-get-content?view=graph-rest-1.0)
- [OneNote API overview](https://learn.microsoft.com/en-us/graph/onenote-concept-overview)
