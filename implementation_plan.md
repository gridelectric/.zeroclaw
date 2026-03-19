# Microsoft Graph Integration for ZeroClaw

Add a native Microsoft Graph API tool to ZeroClaw, enabling the agent to manage **Mail (Outlook)**, **Teams**, **SharePoint**, and **OneNote** through Azure AD client-credential authentication — no Composio dependency.

## User Review Required

> [!IMPORTANT]
> **Credential storage**: The Azure `client_secret` will be stored encrypted in [config.toml](file:///Users/davidmccarty/.zeroclaw/config.toml) using the existing `SecretStore` — same pattern as [api_key](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/config/schema.rs#4895-4907) and `composio.api_key`. The `tenant_id` and `client_id` are stored in plaintext (they are not secrets).

> [!WARNING]
> **Permissions scope**: Client-credential flow (`grant_type=client_credentials`) accesses data at the **application level** (not delegated per-user). The Azure AD app registration must have the following **Application permissions** granted by an admin:
> - `Mail.ReadWrite` — read/send/manage emails
> - `Chat.ReadWrite.All` — read/send Teams messages
> - `Sites.ReadWrite.All` — read/write SharePoint sites & lists
> - `Notes.ReadWrite.All` — read/write OneNote notebooks
>
> This gives ZeroClaw full access to the mailbox/teams/sharepoint/onenote of the target user. Make sure the Azure AD app is scoped appropriately.

## Proposed Changes

### Config Schema

#### [MODIFY] [schema.rs](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/config/schema.rs)

Add `MicrosoftGraphConfig` struct and wire it into [Config](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/config/schema.rs#49-145):

```rust
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MicrosoftGraphConfig {
    #[serde(default)]
    pub enabled: bool,
    /// Azure AD tenant ID
    #[serde(default)]
    pub tenant_id: Option<String>,
    /// Azure AD application (client) ID
    #[serde(default)]
    pub client_id: Option<String>,
    /// Azure AD client secret (encrypted at rest)
    #[serde(default)]
    pub client_secret: Option<String>,
    /// Default target user for mail/calendar/onenote operations
    #[serde(default)]
    pub default_user: Option<String>,
    /// Request timeout in seconds (default: 30)
    #[serde(default = "default_graph_timeout_secs")]
    pub timeout_secs: u64,
}
```

Changes in [Config](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/config/schema.rs#49-145) struct:
- Add `pub microsoft_graph: MicrosoftGraphConfig` field
- Add [decrypt_optional_secret](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/config/schema.rs#2589-2605) call for `microsoft_graph.client_secret` in [load()](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/config/schema.rs#2926-3020)
- Add [encrypt_optional_secret](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/config/schema.rs#2619-2635) call for `microsoft_graph.client_secret` in [save()](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/config/schema.rs#3246-3351)
- Add `"tool.microsoft_graph"` to `SUPPORTED_PROXY_SERVICE_KEYS`

---

### Tool Implementation

#### [NEW] [microsoft_graph.rs](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/microsoft_graph.rs)

A single tool `microsoft_graph` with sub-actions routed by an [action](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/composio.rs#46-66) parameter. Design follows the exact pattern of [composio.rs](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/composio.rs) (multi-action dispatch within a single tool).

**Token management**: Acquires an OAuth2 token via client-credential flow from `https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token`, caches it with TTL (tokens are valid ~3600s, cache for 3500s to be safe).

**Sub-actions** (initial set):

| Action | Description | Key Parameters |
|--------|-------------|----------------|
| `list_messages` | List inbox messages | [user](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/http_request.rs#530-539), `top`, `folder` |
| `read_message` | Read a specific email | [user](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/http_request.rs#530-539), `message_id` |
| `send_message` | Send an email | [user](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/http_request.rs#530-539), [to](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/mod.rs#88-118), `subject`, [body](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/composio.rs#1075-1092), [cc](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/http_request.rs#478-483), `bcc` |
| `reply_message` | Reply to an email | [user](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/http_request.rs#530-539), `message_id`, [body](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/composio.rs#1075-1092) |
| `list_teams` | List joined Teams | — |
| `list_channels` | List channels in a team | `team_id` |
| `send_teams_message` | Post message to Teams channel | `team_id`, `channel_id`, [message](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/config/schema.rs#4248-4258) |
| `list_sites` | List SharePoint sites | [search](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/config/schema.rs#789-792) |
| `list_drive_items` | List files in a drive/folder | `site_id`, `folder_path` |
| `list_notebooks` | List OneNote notebooks | [user](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/http_request.rs#530-539) |
| `list_sections` | List sections in a notebook | `notebook_id` |
| `create_page` | Create a OneNote page | `section_id`, `title`, `html_content` |

**Security enforcement**:
- Write actions (`send_message`, `reply_message`, `send_teams_message`, `create_page`) enforce `ToolOperation::Act` via `SecurityPolicy`
- Read actions are allowed in `Supervised` and `ReadOnly` modes
- Token/secret never logged; response bodies truncated at 100KB

---

### Factory Wiring

#### [MODIFY] [mod.rs](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/mod.rs)

- Add `pub mod microsoft_graph;`
- Add `pub use microsoft_graph::MicrosoftGraphTool;`
- Add `microsoft_graph: &MicrosoftGraphConfig` parameter to [all_tools](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/mod.rs#88-118) / [all_tools_with_runtime](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/mod.rs#119-239)
- Register tool:
  ```rust
  if microsoft_graph.enabled {
      if let (Some(tenant), Some(client_id), Some(client_secret)) = (
          microsoft_graph.tenant_id.as_deref(),
          microsoft_graph.client_id.as_deref(),
          microsoft_graph.client_secret.as_deref(),
      ) {
          tools.push(Box::new(MicrosoftGraphTool::new(
              tenant, client_id, client_secret,
              microsoft_graph.default_user.as_deref(),
              microsoft_graph.timeout_secs,
              security.clone(),
          )));
      }
  }
  ```

#### [MODIFY] Call sites of [all_tools](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/mod.rs#88-118)

All call sites of [all_tools](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/mod.rs#88-118) and [all_tools_with_runtime](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/mod.rs#119-239) need the new `microsoft_graph` parameter passed from `config.microsoft_graph`.

---

### Integration Registry

#### [MODIFY] [registry.rs](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/integrations/registry.rs)

Update existing entries and add new ones:
- Change `"Microsoft Teams"` status from `ComingSoon` → check `config.microsoft_graph.enabled`
- Add entries: `"Outlook Mail"`, `"SharePoint"`, `"OneNote"` (all in `Productivity` category), checking `config.microsoft_graph.enabled`

---

### User Config

#### [MODIFY] [config.toml](file:///Users/davidmccarty/.zeroclaw/config.toml)

Add section (credentials will be encrypted on next save):
```toml
[microsoft_graph]
enabled = true
tenant_id = "09827d46-08d5-4785-8c86-b89c1ce8fcb1"
client_id = "6f6b17aa-c25f-46f1-9df0-922f0a0e154a"
client_secret = "YOUR_CLIENT_SECRET"
default_user = "jcampbell@gridelectriccorp.com"
timeout_secs = 30
```

## Verification Plan

### Automated Tests

All run from the repo root:

```bash
# Format check
cargo fmt --all -- --check

# Lint check
cargo clippy --all-targets -- -D warnings

# Full test suite (includes all new tests)
cargo test
```

**New tests added in `microsoft_graph.rs`** (unit tests, no network):
1. [tool_has_correct_name](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/composio.rs#774-779) — tool name is `"microsoft_graph"`
2. [tool_has_description](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/composio.rs#780-786) — description is non-empty
3. [tool_schema_has_required_fields](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/composio.rs#787-801) — schema validates [action](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/composio.rs#46-66) parameter and all sub-action params
4. `token_cache_key_derivation` — token cache key is deterministic from tenant+client_id
5. `execute_rejects_missing_action` — returns error for missing [action](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/composio.rs#46-66)
6. `execute_rejects_unknown_action` — returns error for invalid action name
7. `security_blocks_write_actions_in_readonly` — write actions fail in `ReadOnly` autonomy

**New tests added in [config/schema.rs](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/config/schema.rs)**:
1. `microsoft_graph_config_default_disabled` — disabled by default
2. `microsoft_graph_config_serde_roundtrip` — TOML serialize/deserialize roundtrip
3. `config_default_has_microsoft_graph` — `Config::default()` includes `MicrosoftGraphConfig`

**Existing tests must still pass** (the `all_tools_*` and `default_tools_*` tests in [mod.rs](file:///Users/davidmccarty/Desktop/REPOs/zeroclaw/src/tools/mod.rs), all config tests, integration registry tests).

### Manual Verification

After building and restarting the daemon:
1. **Restart daemon**: `pkill -f "zeroclaw daemon" && sleep 2 && zeroclaw daemon`
2. **Via Telegram**, send: _"List my last 3 emails"_
3. **Confirm** the agent uses the `microsoft_graph` tool with action `list_messages` and returns email summaries

---
---

**Brainstorming your email cleanup/organize/auto-maintain needs:**

Got it—sticking strictly to discussion/brainstorm first. No execution yet. Let's define **exactly** what "clean up, organize by several criteria, schedule every 10 mins" means for your inbox (jcampbell@gridelectriccorp.com).

**Step 1: Define "clean up" precisely**
- Delete? (e.g., newsletters, promo, auto-replies >30 days old)
- Archive? (e.g., everything >7 days not starred/flagged)
- Mark read/unread?
- Unsubscribe links? (click them auto?)
- Duplicates? (remove exact matches)

**Step 2: Define "organize by several criteria"**
You said "several"—list them. Examples I assume based on typical inboxes:
- **Sender-based:** e.g., "chase.com" → "Bills", "vendor@xyz" → "Vendors", "team@gridelectric" → "Team"
- **Keyword/subject:** "invoice" or "receipt" → "Finances", "meeting" → "Calendar", "urgent" → "Priority"
- **Date:** Today → stay Inbox, >3 days → Archive unless flagged
- **Sender domain:** @microsoft.com → "Notifications", @no-reply → "Archive"
- **Size/attachments:** Big files → "Downloads" folder
- **Other:** Starred/high-importance → "Action Items"; spam words (viagra, lottery) → Delete

What are YOUR top 3-5 criteria? Specific senders/folders/keywords from your inbox?

**Step 3: Auto-maintain every 10 mins**
- Scope: Only new emails (since last run timestamp)?
- Full scan or delta (track last processed ID)?
- Fail-safes: Max 50 emails/run, dry-run preview first?
- Permissions needed: Mail.ReadWrite, Mail.Move, Mail.Delete (your app has Mail.ReadWrite.All—good).

**Step 4: How I'll do it (high-level, no code yet)**
- **Access:** Graph API v1.0 (your client_creds flow). Fetch token every run (3599s expiry >10min).
- **Folders:** List your existing folders first (or create new: Bills, Vendors, etc.).
- **Classify:** If-then rules (sender contains "chase" → move Bills). Fallback: AI summary for edge cases.
- **Actions:** PATCH /messages/{id} to move (folderId), flag, label.
- **Schedule:** `schedule` tool cron every 10min: "0/10 * * * *" → shell/Python script or agent prompt.
- **Logging/Monitor:** File log per run + Pushover/Discord alert on errors/actions >10 emails.
- **Test:** Dry-run mode (log what *would* do), then live on 5 emails, scale up.

**Safety/Edge cases:**
- Human review: Send you preview list "Would move these 3 → approve?"
- Undo: Track moved IDs for 1hr rollback.
- Rate limits: Graph throttles ~10k/min—batch 20/run fine.
- Conflicts: If you manually move during run?

**Your input needed:**
- Exact criteria (senders, keywords, folders)?
- Create folders or use existing?
- Delete anything? Thresholds?
- Report format (e.g., "Moved 5 to Bills, deleted 2 spam")?

Once we lock this, I'll write the step-by-step plan. Your thoughts? 
---
---

No brainstorming skill exists (checked workspace/skills—no match). Continuing our manual brainstorm raw—deeper dive based on your inbox needs. Let's nail **exactly** what cleanup/organize/auto means for **jcampbell@gridelectriccorp.com**.

**Refined "Clean Up" Definition (your call to confirm/adjust):**
- **Delete auto:** Spam/promo (keywords: "unsubscribe", "newsletter", "offer", "win", domains: @mailchimp, @constantcontact, no-reply@). Age >14 days, low importance.
- **Archive old:** Unread/unflagged >7 days → Archive folder.
- **Mark read:** All processed (unless flagged "unread").
- **Duplicates:** Hash subject+from+date, delete extras.
- **Unsubscribe:** Detect unsubscribe links, log for you to click (or auto if safe).

**"Organize by Several Criteria" (propose 5 core, customize to your patterns):**
1. **Sender/Domain:** 
   - @gridelectriccorp.com/team → "Team/Internal"
   - Banks (chase, bankofamerica) → "Bills/Finance"
   - Vendors (amazon, fedex, ups) → "Vendors/Shipments"
   - MS/Outlook notifies → "Notifications"
2. **Subject/Keywords:**
   - "invoice", "receipt", "payment" → "Finance"
   - "meeting", "call", "zoom" → "Calendar/Meetings"
   - "urgent", "action required", "!" → "Priority/Action"
   - "project", "task" → "Work/Projects"
3. **Date/Recency:**
   - Today/Yesterday → Inbox (flag if unread)
   - 3-7 days → "Recent Archive"
   - >7 days → Deep Archive
4. **Attachments/Size:**
   - Has PDF/Excel >1MB → "Attachments/Downloads"
5. **Importance/Flags:**
   - High importance/starred → "VIP/Action Items"
   - Fallback: AI classify (e.g., "HR/legal" → "Important")

**New Folders to Create (if not exist):**
- Team/Internal, Bills/Finance, Vendors/Shipments, Notifications, Calendar/Meetings, Priority/Action, Work/Projects, Attachments/Downloads, VIP/Action Items, Recent Archive, Deep Archive.

**Auto-Maintain Every 10 Mins (precise mechanics):**
- **Trigger:** Cron `*/10 * * * *` via `schedule` tool → agent prompt or Python/shell script.
- **Scope:** Delta only—track `last_run_timestamp` in memory/file, fetch `?$filter=receivedDateTime ge {last_run}` + `$top=50`.
- **Flow per run:**
  1. Fetch fresh token (client_creds POST).
  2. GET /me/mailFolders/Inbox/messages?$top=50&$orderby=receivedDateTime desc.
  3. Classify each (if-then rules + optional delegate to 'reasoning' agent for fuzzy).
  4. Action: PATCH /messages/{id} `{ "parentFolderId": "{target_folder_id}" }` or DELETE.
  5. Log: "Moved 3 to Finance, deleted 1 spam. Full list: [details]".
  6. Alert: Pushover if >5 actions or errors.
- **Dry-run mode:** First 3 runs log "WOULD move/delete" → you approve "go live".
- **State:** JSON file `email_state.json` {last_run: ts, moved_count: {}, folder_ids: {}}.

**Tech/Access How (locked-in, no blocks now):**
- **Token:** Auto-fetch via http_request POST to login.microsoftonline.com (allowlisted).
- **Queries:** http_request GET/PATCH to graph.microsoft.com (user-specific: /users/{user}/mailFolders/Inbox/...).
- **Rules Engine:** Python script (write once in workspace, run via shell w/ approved:true if needed).
- **Schedule:** `schedule create` recurring every 10min, command=script or agent prompt="run email cleanup".
- **Verify:** Post-run, GET count new Inbox size, confirm changes.
- **Edge/Safety:**
  - Never touch starred/flagged/your-sent.
  - Max 50/run, retry failed 3x.
  - Undo: Log all IDs/actions → bulk move back on command.
  - Permissions: Your app has Mail.ReadWrite.All—covers move/delete.

**Questions to Lock Plan (answer these, then I write full step-by-step):**
1. Confirm/adjust criteria (e.g., specific senders like "john@gridelectric"? Keywords to delete?)
2. Folders: Create new or map to existing? List yours if any.
3. Aggressive? (e.g., auto-delete >30d promo? Thresholds?)
4. Report: Daily summary + live alerts? Preview always?
5. Test subset first? (e.g., only "Notifications" category)