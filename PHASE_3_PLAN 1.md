# Revised Phase 3 Microsoft 365 Connector Plan

**Summary:** This replaces the earlier Phase 3 expansion. The target is now a broader Microsoft 365 business agent, but the first executable tranche is locked to `mail + calendar + files`, with backend-owned Graph auth and a pruned version of your existing Entra app registration. Artemis will use Microsoft Graph as a connector family, not as the chat transport, and it will keep approval gates on all external writes.

## Locked Decisions

- Reuse the current Entra app registration instead of creating a new one.
- Revoke unrelated admin/device/security scopes now.
- First executable tranche:
  - Outlook mail: read, thread fetch, draft, send, move, categorize
  - Outlook calendar: read, availability lookup, create/update meetings
  - OneDrive / SharePoint / OneNote: read-first in the first pass
- Deferred from the first executable tranche:
  - Planner write flows
  - Teams chat/message operations
  - broad SharePoint write/admin actions
  - shared mailbox support
- Auth model remains:
  - delegated auth
  - backend-owned tokens
  - device code first
  - single signed-in user per Artemis instance

## Permission Plan

### Keep now for the first executable tranche
These are the permissions Artemis should actively depend on in the first implementation pass.

- `openid`
- `profile`
- `offline_access`
- `User.Read`
- `Mail.ReadWrite`
- `Mail.Send`
- `MailboxSettings.ReadWrite`
- `Calendars.ReadWrite`
- `Contacts.ReadWrite`
- `Files.ReadWrite.All`
- `Sites.Read.All`
- `Notes.ReadWrite.All`
- `People.Read.All`
- `Schedule.Read.All`

### Keep only if you want to avoid another consent pass later
These are not required for the first executable tranche, but they align with your longer-term Planner/Teams/group direction.

- `Group.ReadWrite.All`
- `GroupMember.ReadWrite.All`
- `GroupSettings.ReadWrite.All`
- `Presence.Read.All`
- `OrgContact.Read.All`

### Revoke now
These do not support the Artemis business-agent scope you described and add unnecessary blast radius.

- `DeviceManagementApps.Read.All`
- `DeviceManagementConfiguration.Read.All`
- `DeviceManagementManagedDevices.Read.All`
- `DeviceManagementRBAC.Read.All`
- `DeviceManagementScripts.Read.All`
- `DeviceManagementServiceConfig.Read.All`
- `ManagedTenants.Read.All`
- `NetworkAccess.Read.All`
- `NetworkAccessBranch.Read.All`
- `NetworkAccessPolicy.Read.All`
- `PrivilegedAccess.Read.AzureAD`
- `PrivilegedAccess.Read.AzureADGroup`
- `PrivilegedAccess.Read.AzureResources`
- `RoleManagement.Read.All`
- `RoleManagementPolicy.Read.AzureADGroup`
- `RoleManagementPolicy.Read.Directory`
- `Policy.Read.All`
- `ProgramControl.Read.All`
- `RealTimeActivityFeed.Read.All`
- `SecurityAnalyzedMessage.Read.All`
- `ServiceActivity-Exchange.Read.All`
- `ServiceActivity-Microsoft365Web.Read.All`
- `ServiceActivity-OneDrive.Read.All`
- `ServiceActivity-Teams.Read.All`
- `SharePointCrossTenantMigration.Read.All`
- `SharePointTenantSettings.Read.All`
- `TeamworkAppSettings.Read.All`
- `TeamsUserConfiguration.Read.All`
- `TeamMember.Read.All`
- `OrganizationalBranding.Read.All`
- `Organization.Read.All`
- `OrgSettings-AppsAndServices.Read.All`
- `OrgSettings-Forms.Read.All`
- `EventListener.Read.All`
- `FileStorageContainer.Manage.All`
- `FileStorageContainerType.Manage.All`
- `EWS.AccessAsUser.All`
- `email`

### Revoke for now unless you have a concrete endpoint in scope
These are borderline or specialized and should not be part of the first execution plan unless we explicitly add the matching feature.

- `Mail.ReadWrite.Shared`
- `Mail-Advanced.ReadWrite`
- `MailboxConfigItem.ReadWrite`
- `MailboxFolder.ReadWrite`
- `MailboxItem.ImportExport`
- `Tasks.Read`

### Add later when those features land
Your current registration is still missing some permissions for the larger agent you described.

- Planner write:
  - `Tasks.ReadWrite`
- Teams chat/message operations:
  - `Chat.ReadWrite`
  - `ChatMessage.Send`
- Teams-native online meeting operations if needed beyond calendar-event scheduling:
  - `OnlineMeetings.ReadWrite`
- SharePoint write/admin behavior if you later want real site or list mutation:
  - likely `Sites.ReadWrite.All`
  - possibly `Sites.Manage.All` depending on exact APIs

## Microsoft Setup

### Entra app configuration
Use the existing app registration, but clean it up.

- Keep it single-tenant.
- Keep delegated permissions only for now.
- Keep public client / mobile and desktop flow enabled.
- Do not introduce a client secret for the device-code flow.
- Re-run admin consent after revoking unused permissions and keeping the final retained set.

### Required environment variables
Add these exact Graph settings to the runtime configuration.

- `MICROSOFT_GRAPH_ENABLED=true`
- `MICROSOFT_GRAPH_TENANT_ID=<tenant-guid>`
- `MICROSOFT_GRAPH_CLIENT_ID=<app-guid>`
- `MICROSOFT_GRAPH_AUTHORITY_BASE_URL=https://login.microsoftonline.com`
- `MICROSOFT_GRAPH_BASE_URL=https://graph.microsoft.com/v1.0`
- `MICROSOFT_GRAPH_SCOPES=User.Read openid profile offline_access Mail.ReadWrite Mail.Send MailboxSettings.ReadWrite Calendars.ReadWrite Contacts.ReadWrite Files.ReadWrite.All Sites.Read.All Notes.ReadWrite.All People.Read.All Schedule.Read.All`
- `MICROSOFT_GRAPH_SHAREPOINT_HOSTS=<comma-separated host allowlist>`
- `MICROSOFT_GRAPH_DEFAULT_SITES=<comma-separated site paths if you want default site shortcuts>`
- `MICROSOFT_GRAPH_MAIL_POLL_INTERVAL_SECS=1800`
- `MICROSOFT_GRAPH_PAGE_SIZE=25`

### Secret storage
Tokens must not go into `.env`, markdown, or the browser.

- Primary store: macOS keychain
- Explicit dev-only fallback: `.smart-env/dev-secrets/graph-token.json`
- Fallback must require a named unsafe flag
- Persist:
  - access token
  - refresh token if returned
  - expiry
  - granted scope string
  - tenant ID
  - account identity

## Implementation Changes

### 1. Config and runtime surfaces
Add a dedicated Graph config profile separate from LLM config.

Create or modify:
- `agent-core/src/config/types.rs`
- `agent-core/src/config/loader.rs`
- `agent-core/src/runtime.rs`
- `agent-core/src/lib.rs`

New types:
- `MicrosoftGraphProfile`
- `GraphAuthState`
- `GraphConnectorStatus`
- `GraphSyncState`
- `GraphScopeSet`

Runtime rules:
- Artemis starts even if Graph is disabled.
- If Graph is enabled but partially configured, startup fails loudly.
- Artemis only advertises Graph capabilities in prompts when Graph auth is healthy.

### 2. Graph auth and client layer
Create:
- `agent-core/src/graph/mod.rs`
- `agent-core/src/graph/types.rs`
- `agent-core/src/graph/auth.rs`
- `agent-core/src/graph/client.rs`
- `agent-core/src/graph/error.rs`
- `agent-core/src/graph/state.rs`
- `agent-core/src/graph/status.rs`

Implement device code flow:
- start device authorization
- show user code and verification URL
- poll token endpoint
- cache tokens
- refresh before expiry when possible
- force re-login on refresh failure or scope drift

CLI additions:
- `graph login`
- `graph logout`
- `graph status`

HTTP additions:
- `GET /connectors/graph/status`
- `POST /connectors/graph/device-code/start`
- `POST /connectors/graph/device-code/poll`
- `POST /connectors/graph/logout`

### 3. Outlook mail operations
Create:
- `agent-core/src/graph/mail.rs`

Implement first-pass operations:
- list inbox messages
- fetch message details
- fetch thread by conversation context
- create reply draft
- send draft
- move/archive message
- categorize message

Primary Graph endpoints to build around:
- `/me/mailFolders/inbox/messages`
- `/me/messages/{id}`
- `/me/messages/{id}/createReply`
- `/me/messages/{id}/send`
- `/me/messages/{id}/move`
- `PATCH /me/messages/{id}` for categories

Tool exposure:
- `graph.mail.list`
- `graph.mail.read`
- `graph.mail.thread`
- `graph.mail.draft_reply`
- `graph.mail.send_draft`
- `graph.mail.move`
- `graph.mail.categorize`

Approval posture:
- reads are allowed when Graph is healthy
- draft creation is reviewable
- send, move, and categorize require explicit approval and audit logging

### 4. Outlook calendar operations
Create:
- `agent-core/src/graph/calendar.rs`

Implement first-pass operations:
- list upcoming events
- fetch event details
- create meeting/event
- update event
- availability lookup using schedule APIs
- optionally cancel/delete only after approval if included in the same tranche

Primary Graph endpoints:
- `/me/events`
- `/me/events/{id}`
- `/me/calendar/getSchedule`

Important implementation choice:
- Standard meeting scheduling will use calendar event creation first.
- If later we need Teams-native online-meeting APIs beyond event-based scheduling, that becomes a later permission and feature addition.

Tool exposure:
- `graph.calendar.list`
- `graph.calendar.read`
- `graph.calendar.schedule_lookup`
- `graph.calendar.create_event`
- `graph.calendar.update_event`

Approval posture:
- reads are allowed
- creates/updates require explicit approval unless initiated by a dedicated operator flow

### 5. SharePoint, OneDrive, and OneNote read-first layer
Create:
- `agent-core/src/graph/sites.rs`
- `agent-core/src/graph/files.rs`
- `agent-core/src/graph/onenote.rs`

Implement read-first operations:
- resolve configured SharePoint sites
- list drives and document libraries
- list folder contents
- fetch file metadata
- fetch file content for supported formats
- list OneNote notebooks
- list sections/pages
- fetch page content

Primary Graph endpoints:
- `/sites/{hostname}:/{site-path}`
- `/sites/{site-id}/drives`
- `/drives/{drive-id}/items/{item-id}/children`
- `/drives/{drive-id}/items/{item-id}/content`
- `/me/drive/root/children`
- `/me/onenote/notebooks`
- `/me/onenote/sections`
- `/me/onenote/pages`

Scope boundary:
- SharePoint / OneDrive / OneNote writes are not in the first executable tranche even though the retained permission set may allow some of them.
- This keeps the first implementation stable and auditable.

Tool exposure:
- `graph.sites.list`
- `graph.files.list`
- `graph.files.read`
- `graph.onenote.list`
- `graph.onenote.read`

### 6. Sync state and heartbeat
Persist operational state under `.smart-env/graph/`, not in vault markdown.

Store:
- connector health snapshot
- token metadata
- mail sync checkpoint
- mail delta link when adopted
- site/file discovery caches
- last successful sync timestamps

Heartbeat jobs to add after auth and mail/calendar/files commands are stable:
- `graph-token-check`
- `mail-sync`
- `calendar-refresh`
- `docs-refresh-index`

Rules:
- first heartbeat pass is dry-run and status-only
- no autonomous writes
- all external writes remain explicitly approved

### 7. Agent prompt and approval integration
Modify:
- `agent-core/src/interaction.rs`
- `agent-core/src/prompt.rs`
- `TOOLS.md`
- `HEARTBEAT.md`
- `CHANNELS.md`

Prompt builder must include:
- whether Graph is connected
- which Graph capability families are live
- which actions are read-only vs approval-gated
- the signed-in identity boundary
- explicit statement that Artemis acts only within the access of the signed-in user

### 8. PWA operator surface
Modify:
- `web/src/lib/api.ts`
- `web/src/App.tsx`

Add:
- Graph connector status card
- connect / logout controls
- device-code login display
- signed-in account display
- token health / expiry indicator
- mailbox and document connector health
- approval-required badges for future write actions

The browser must never hold Graph tokens.

## Test Plan

### Unit and contract tests
- Graph config parsing
- partial Graph config failure
- scope parsing and required-scope validation
- token storage behavior
- Graph error parsing
- approval gating
- SharePoint host allowlist enforcement

### Mocked integration tests
- device-code start and poll
- mail list/read/thread
- draft reply and send
- move and categorize
- calendar list and create/update
- schedule lookup
- site resolution
- drive/file listing and content fetch
- OneNote notebook/page fetch
- connector status endpoints

### Manual acceptance tests
1. Clean up the Entra app permissions and re-consent.
2. Start Artemis with Graph enabled and verify `graph status` reports disconnected but configured.
3. Run `graph login` and complete the device-code flow.
4. Confirm `graph status` shows tenant, account, granted scopes, and expiry.
5. Run `mail list`, `mail read`, and `mail thread`.
6. Draft and send a reply only after approval.
7. Create or update a calendar event after approval.
8. Read a SharePoint site, a OneDrive file, and a OneNote page.
9. Verify `.smart-env/graph/` contains sync state and no tokens appear in markdown or frontend storage.
10. Verify PWA status/connect flow works against the backend.

## Assumptions

- The first executable tranche is `mail + calendar + files`, not full Planner/Teams.
- Shared mailboxes are out of scope for the first tranche, so `Mail.ReadWrite.Shared` should be removed unless you want to keep it for later.
- Teams chat/messaging is deferred because the current retained permission plan does not yet include the correct chat send/read scopes.
- Planner is deferred because `Tasks.ReadWrite` is not yet granted.
- SharePoint, OneDrive, and OneNote mutation is deferred even if some retained permissions could eventually support it.
- Artemis will use direct Graph REST via `reqwest`, not a Graph SDK, to keep auth, retries, and approval logic explicit.

## Reference Sources

- [Microsoft Graph permissions overview](https://learn.microsoft.com/en-us/graph/permissions-overview)
- [Microsoft Graph permission best practices](https://learn.microsoft.com/en-us/graph/best-practices-graph-permission)
- [Microsoft Graph permissions reference](https://learn.microsoft.com/en-us/graph/permissions-reference)
- [Device authorization grant](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-device-code)
- [Register your app with Microsoft identity platform](https://learn.microsoft.com/en-us/graph/auth-register-app-v2)
- [List messages](https://learn.microsoft.com/en-us/graph/api/user-list-messages?view=graph-rest-1.0)
- [Create reply](https://learn.microsoft.com/en-us/graph/api/message-createreply?view=graph-rest-1.0)
- [Move message](https://learn.microsoft.com/en-us/graph/api/message-move?view=graph-rest-1.0)
- [Create event](https://learn.microsoft.com/en-us/graph/api/user-post-events?view=graph-rest-1.0)
- [Get schedule](https://learn.microsoft.com/en-us/graph/api/calendar-getschedule?view=graph-rest-1.0)
- [Get site](https://learn.microsoft.com/en-us/graph/api/site-get?view=graph-rest-1.0)
- [List DriveItem children](https://learn.microsoft.com/en-us/graph/api/driveitem-list-children?view=graph-rest-1.0)
- [Download DriveItem content](https://learn.microsoft.com/en-us/graph/api/driveitem-get-content?view=graph-rest-1.0)
- [OneNote API overview](https://learn.microsoft.com/en-us/graph/onenote-concept-overview)
