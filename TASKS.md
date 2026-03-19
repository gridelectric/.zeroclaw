# OpenClaw Capability Integration into Artemis: Master Task Breakdown

## Purpose

This file is the single execution document for integrating the selected OpenClaw capabilities into Artemis.

Target capabilities:
- Embedded Agent Capabilities
- Agent Integration and Session Management
- Multi-Agent Routing
- Pi agent integration as an autonomous high-capability sub-agent
- Built-in Tools parity
- Web Control UI and Apps

Locked implementation decisions:
- Behavior parity, not literal OpenClaw cloning
- AG-UI is the required agent/UI protocol
- Agent profiles are the primary isolation boundary
- Pi is a first-class external agent backend, not a one-off tool wrapper
- Pi integration uses RPC as the primary Rust-facing boundary; SDK remains a reference path for future Node-side adapters and tests
- Web-first delivery; desktop/mobile/node apps come later
- SQLite is the durable source of truth for sessions and runs
- UI stays typed and dataset-driven; no arbitrary model-authored markup

## Primary Goal

Build a single Artemis runtime that:
- handles all entrypoints through one durable session orchestration layer
- supports agent profile isolation and multi-agent handoffs
- can delegate bounded autonomous work to Pi-backed sub-agent profiles
- exposes a typed, inspectable, secure tool surface
- powers a web-first AG-UI control plane
- leaves a clean path for later node/app surfaces

## Final Deliverables

- Unified `SessionRuntime`
- Durable session/run persistence layer
- First-class agent profile system
- Pi-backed autonomous sub-agent adapter and profile type
- Two-layer routing and delegated sub-agent lineage
- OpenClaw-parity tool expansion
- Unified gateway and control-plane APIs
- Typed UI-intent/event system for AG-UI
- Web control UI
- Migration, hardening, diagnostics, and rollout documentation

## Execution Rules

- Complete each phase in order unless an explicit dependency map allows safe parallel work.
- Do not start frontend work until the runtime, session, and control-plane contracts are stable enough to avoid churn.
- Do not add parity aliases until the typed canonical tools exist and their contracts are settled.
- Treat any change to session identity, route state, approval state, or UI intent schema as a cross-cutting change that requires regression tests.

## High-Level Phase Order

1. Foundation and runtime unification
2. Agent profiles and session isolation
3. Routing and multi-agent orchestration
4. Tool surface rationalization and parity fill
5. Gateway unification and control plane
6. AG-UI event model and typed rendering contracts
7. Web control UI
8. Hardening, migration, and rollout

---

## Phase 0: Pre-Implementation Alignment and Repo Preparation

### 0.1 Confirm execution target
- [ ] Confirm the implementation target is the Rust codebase under `worktrees/ms-graph-auth-redesign`
- [ ] Record the current runtime entrypoints that must converge:
  - [ ] CLI `agent`
  - [ ] channels runtime
  - [ ] gateway `/webhook`
  - [ ] future web UI
- [ ] Record the current runtime divergence points:
  - [ ] channel path uses tool loop
  - [ ] gateway uses `simple_chat`
  - [ ] agent module has its own conversation history
  - [ ] channel runtime has separate in-memory history

### 0.2 Capture baseline architecture before refactor
- [ ] List all current modules that participate in runtime execution
- [ ] List all current persistence layers used by runtime and memory
- [ ] List all current session-like concepts already present:
  - [ ] sender-scoped route overrides
  - [ ] `conversation_histories`
  - [ ] memory `session_id`
  - [ ] scheduler session targeting
  - [ ] approval session allowlist
- [ ] Produce a baseline dependency map of:
  - [ ] providers
  - [ ] tools
  - [ ] channels
  - [ ] gateway
  - [ ] memory
  - [ ] security
  - [ ] observability

### 0.3 Add implementation guardrails
- [ ] Define the initial branch strategy for this integration effort
- [ ] Define the testing command set that must stay green after each milestone
- [ ] Define the minimum documentation update rule for each completed phase
- [ ] Define a “stop and re-evaluate” trigger list:
  - [ ] session schema churn
  - [ ] runtime latency regression
  - [ ] channel behavior regression
  - [ ] security policy mismatch

---

## Phase 1: Build the Unified Session Runtime

## Goal

Replace split execution paths with one durable, shared runtime entrypoint.

### Phase 1 Execution Status (2026-03-18)
- [x] Added a dedicated `src/session/` subsystem with `models.rs`, `store.rs`, `runtime.rs`, `archive.rs`, `events.rs`, and `mod.rs`
- [x] Implemented durable SQLite persistence for sessions, turns, runs, route bindings, and delegation links; approvals/artifacts/ui-intents/tool executions now have lifecycle helpers too
- [x] Implemented `SessionRuntime::run(...)` with persisted session/run lifecycle around tool-capable LLM execution
- [x] Integrated channel message execution with `SessionRuntime` while keeping in-memory history as cache
- [x] Integrated gateway `/webhook` and WhatsApp message handling with `SessionRuntime` (with safe provider fallback)
- [x] Added/updated tests covering session store lifecycle and sessionized channel/webhook execution paths
- [ ] CLI single-message and interactive agent paths are not yet migrated to `SessionRuntime`
- [ ] Session schema versioning remains open; archival/summarization/reopen workflows are implemented and verified

### 1.1 Create the new session module structure
- [x] Create a dedicated session module namespace
- [x] Add separate files for:
  - [x] data models
  - [x] persistence store
  - [ ] repository queries
  - [x] runtime orchestration
  - [x] serialization/event output
  - [x] archival/summarization support
- [ ] Define the boundary between session storage and memory storage
- [x] Define the boundary between runtime orchestration and gateway/channel adapters

### 1.2 Define persistent session models
- [x] Define `SessionRecord`
- [x] Define `SessionTurn`
- [x] Define `RunRecord`
- [x] Define `ToolExecutionRecord`
- [x] Define `ApprovalRecord`
- [x] Define `UiIntent`
- [x] Define `DatasetArtifact`
- [x] Define `RouteBinding`
- [x] Define `DelegationLink` or equivalent parent-child run relation
- [ ] Add fields for each model:
  - [x] primary IDs
  - [x] agent/profile IDs
  - [x] surface/channel metadata
  - [x] sender metadata
  - [x] timestamps
  - [x] lifecycle state
  - [x] summary/snapshot hooks where needed

### 1.3 Design session identity rules
- [x] Define canonical `session_id` generation rules
- [x] Define canonical `run_id` generation rules
- [x] Define when an existing session is resumed vs a new session is created
- [ ] Define which inputs participate in identity:
  - [x] agent profile
  - [x] channel
  - [ ] sender/account
  - [x] explicit UI-selected session
  - [ ] webhook token or integration-specific key if needed
- [ ] Define how shared vs isolated session policies are represented

### 1.4 Implement the session store
- [x] Create SQLite schema for sessions
- [x] Create SQLite schema for turns
- [x] Create SQLite schema for runs
- [x] Create SQLite schema for tool executions
- [x] Create SQLite schema for approvals
- [x] Create SQLite schema for UI intents
- [x] Create SQLite schema for artifacts
- [x] Create SQLite schema for delegation lineage
- [x] Add indexes for:
  - [x] session lookup by agent/channel/sender
  - [x] run lookup by session
  - [ ] recent active sessions
  - [x] pending approvals
  - [x] parent-child run lookups
- [x] Add migration support for first-time schema creation
- [ ] Add schema versioning support

### 1.5 Implement session lifecycle operations
- [x] Implement create session
- [x] Implement load session
- [x] Implement resume most recent session
- [x] Implement append user turn
- [x] Implement append assistant turn
- [x] Implement append tool call
- [x] Implement append tool result
- [x] Implement append approval request
- [x] Implement append approval resolution
- [x] Implement append UI intent
- [x] Implement archive session
- [x] Implement summarize session
- [x] Implement reopen archived session

### 1.6 Build the `SessionRuntime` orchestration entrypoint
- [x] Define the runtime input contract
- [x] Define the runtime output contract
- [ ] Define the runtime streaming/event contract
- [x] Implement runtime stages:
  - [x] resolve agent profile
  - [x] resolve or create session
  - [x] load recent turns
  - [ ] build system prompt
  - [ ] build memory context
  - [x] resolve model/provider route
  - [x] execute model/tool loop
  - [ ] persist all runtime events
  - [ ] emit structured events to observers/UI
- [x] Add error handling for partial failures
- [ ] Add timeout handling for long-running runs
- [ ] Add cancellation support

### 1.7 Replace in-memory conversation state as source of truth
- [ ] Inventory all current uses of `conversation_histories`
- [ ] Replace runtime reads with store-backed session history loading
- [ ] Replace runtime writes with persistent turn storage
- [ ] Keep in-memory cache only for hot-session acceleration
- [ ] Add cache invalidation rules on:
  - [ ] session switch
  - [ ] route switch
  - [ ] profile switch
  - [ ] process restart
  - [ ] manual archive/delete actions

### 1.8 Converge all entrypoints on `SessionRuntime`

#### CLI
- [ ] Move `agent` single-message path to `SessionRuntime`
- [ ] Move interactive CLI path to `SessionRuntime`
- [ ] Preserve current CLI UX where possible

#### Channels
- [x] Adapt channel message handling to use `SessionRuntime`
- [x] Preserve streaming draft updates
- [x] Preserve typing indicators
- [x] Preserve per-channel delivery rules

#### Gateway
- [ ] Replace gateway `simple_chat` call path
- [x] Make webhook execution session-aware
- [ ] Ensure tool-capable runtime is used for webhook requests

### 1.9 Session runtime tests
- [ ] Add unit tests for model definitions
- [x] Add unit tests for store CRUD
- [x] Add unit tests for session resume rules
- [x] Add unit tests for archive/reopen rules
- [ ] Add integration tests for CLI session continuity
- [x] Add integration tests for channel session continuity
- [ ] Add integration tests for webhook session continuity
- [ ] Add restart/recovery tests

---

## Phase 2: Promote Agents to First-Class Profiles

## Goal

Turn the existing `agents` config from delegate-only helpers into the primary identity and isolation layer.

### Phase 2 Execution Status (2026-03-18)
- [x] Added first-class `agent_profiles` schema with backward-compatible fallback to legacy `agents`
- [x] Added profile policy/config primitives: backend kind (`native`/`pi`), `session_policy`, `ui_policy`, `route_bindings`, `workspace_root`, `tool_profile`, `auth_profile`
- [x] Added migration helpers: `resolved_agent_profiles()` and `delegate_agents()` to map legacy config into profile-aware runtime usage
- [x] Updated runtime/tool bootstrap paths to consume resolved delegate agents from profile-aware config
- [x] Extended doctor diagnostics to validate resolved profiles and warn when `pi` backend is configured without `pi` executable availability
- [ ] Full profile policy enforcement (tool-profile allow/deny semantics, auth-profile resolution, route-binding evaluation) is not fully implemented
- [ ] Operator/control-plane profile UX and complete Pi autonomous RPC adapter work are not yet implemented

### 2.1 Expand the agent profile schema
- [x] Review current `DelegateAgentConfig`
- [x] Create or rename to a first-class profile config type if needed
- [x] Add `workspace_root`
- [x] Add `tool_profile`
- [x] Add `auth_profile`
- [x] Add `route_bindings`
- [x] Add `session_policy`
- [x] Add `ui_policy`
- [ ] Keep and validate:
  - [ ] provider
  - [ ] model
  - [ ] system prompt
  - [ ] API key override
  - [ ] temperature
  - [ ] max depth

### 2.2 Define session policy per profile
- [x] Define isolated-session mode
- [x] Define shared-session mode
- [x] Define explicit session namespace roots
- [x] Define archival defaults
- [ ] Define session retention settings if profile-specific behavior is needed

### 2.3 Define tool profile model
- [ ] Define how tools are grouped into named profiles
- [ ] Define allow list semantics
- [ ] Define deny list semantics
- [ ] Define inherited/default tool profiles
- [ ] Define profile-specific aliases if needed

### 2.4 Define auth profile model
- [ ] Define which credentials belong to the runtime globally
- [ ] Define which credentials are per-agent-profile
- [ ] Define how profile-specific auth is resolved at runtime
- [ ] Define how fallbacks work when profile auth is missing
- [ ] Define startup validation for missing required auth

### 2.5 Define UI policy model
- [ ] Define whether a profile can emit UI intents
- [ ] Define component allowlists per profile if needed
- [ ] Define dataset/artifact visibility controls
- [ ] Define profiles that are API-only or headless

### 2.6 Add profile loading and validation
- [ ] Validate profile names
- [ ] Validate provider/model references
- [ ] Validate route-binding format
- [ ] Validate session-policy values
- [ ] Validate tool-profile references
- [ ] Validate auth-profile references
- [ ] Fail fast on invalid config

### 2.7 Add backward compatibility and migration
- [x] Detect legacy delegate-only configs
- [x] Map them into equivalent first-class profiles when possible
- [ ] Document any incompatible cases
- [ ] Add migration tests for old config layouts

### 2.8 Surface profiles to operators
- [ ] Update status output to list profiles
- [x] Update doctor diagnostics to validate profiles
- [ ] Surface backend kind per profile:
  - [ ] native Artemis runtime
  - [ ] Pi-backed runtime
- [ ] Surface Pi profile health details where applicable:
  - [x] Pi executable detection
  - [ ] Pi version compatibility
  - [ ] Pi session directory status
- [ ] Add integration registry or control-plane visibility for profiles
- [ ] Add tests for profile visibility and diagnostics

### 2.9 Integrate Pi as an autonomous sub-agent backend
- [ ] Capture Pi integration constraints from primary docs
- [ ] Record the Pi capabilities Artemis depends on:
  - [ ] headless RPC mode over JSONL stdin/stdout
  - [ ] persistent session IDs and session files
  - [ ] streaming assistant and tool events
  - [ ] model switching and thinking-level controls
  - [ ] AGENTS.md, skills, prompts, and extension loading
- [ ] Record the Pi limitations Artemis must design around:
  - [ ] Pi does not ship sub-agents as a built-in default
  - [ ] Pi does not ship plan mode as a built-in default
  - [ ] Pi packages/extensions execute with broad system access
- [ ] Define the Artemis-owned contract for using Pi autonomously
- [ ] Define what makes a Pi-backed child run different from a native Artemis child run
- [ ] Define when Artemis should delegate to Pi:
  - [ ] explicit profile targeting
  - [ ] task-class-based routing
  - [ ] manual operator selection
  - [ ] future automatic policy selection if enabled
- [x] Add a profile backend discriminator:
  - [x] `native`
  - [x] `pi`
- [ ] Add Pi-specific profile fields:
  - [ ] Pi executable path or command prefix
  - [ ] Pi working-directory strategy
  - [ ] Pi session-directory strategy
  - [ ] Pi provider/model defaults
  - [ ] Pi thinking-level default
  - [ ] Pi auth/profile linkage
  - [ ] Pi timeout policy
  - [ ] Pi retry policy
  - [ ] Pi autonomy limits:
    - [ ] max turns
    - [ ] max tool calls
    - [ ] max wall-clock runtime
  - [ ] Pi package/extension allow policy
  - [ ] Pi environment-variable allowlist
- [ ] Define Artemis-to-Pi identity mapping
- [ ] Map Artemis `session_id` to Pi session state:
  - [ ] Pi `sessionId`
  - [ ] Pi `sessionFile`
  - [ ] Pi display/session name if used
- [ ] Map Artemis `run_id` to Pi command/request correlation IDs
- [ ] Define how Pi child-run lineage is persisted in Artemis
- [ ] Define how Pi resumes prior work:
  - [ ] continue latest mapped Pi session
  - [ ] start fresh child session
  - [ ] fork prior Pi session if needed later
- [ ] Define the prompt contract Artemis sends to Pi
- [ ] Break the prompt contract into explicit sections:
  - [ ] task objective
  - [ ] repository/workspace scope
  - [ ] allowed actions
  - [ ] disallowed actions
  - [ ] completion conditions
  - [ ] expected artifact/summary format
  - [ ] escalation rules back to Artemis
- [ ] Define how Artemis injects project instructions into Pi:
  - [ ] inherited `AGENTS.md`
  - [ ] delegated task wrapper instructions
  - [ ] profile-specific system additions
- [ ] Create a dedicated Pi adapter module
- [ ] Add Pi process lifecycle management:
  - [ ] spawn `pi --mode rpc`
  - [ ] validate startup success
  - [ ] manage stdin writes
  - [ ] manage stdout JSONL reads
  - [ ] manage stderr capture for diagnostics
  - [ ] handle graceful shutdown
  - [ ] handle forced termination
- [ ] Implement strict JSONL framing for Pi RPC
- [ ] Implement Pi RPC command helpers:
  - [ ] `prompt`
  - [ ] `steer`
  - [ ] `follow_up`
  - [ ] `abort`
  - [ ] `get_state`
  - [ ] `get_messages`
  - [ ] `new_session`
  - [ ] `set_model` if Artemis needs runtime overrides
  - [ ] `set_thinking_level` if Artemis needs runtime overrides
- [ ] Implement Pi event decoding
- [ ] Map Pi events into Artemis runtime events:
  - [ ] text deltas
  - [ ] message start/end
  - [ ] tool execution start/update/end
  - [ ] agent start/end
  - [ ] turn start/end
  - [ ] auto-compaction notices
  - [ ] retry notices
  - [ ] error/failure notifications
- [ ] Define how Pi tool events are stored in `ToolExecutionRecord`
- [ ] Define how Pi assistant messages are stored in `SessionTurn`
- [ ] Define how Pi-only metadata is stored without polluting native runs
- [ ] Add Pi result normalization:
  - [ ] final assistant summary extraction
  - [ ] modified-file/artifact references where derivable
  - [ ] raw Pi session identifiers for debugging
- [ ] Add Pi security controls
- [ ] Scope Pi execution to the selected Artemis workspace root
- [ ] Filter environment variables passed to Pi
- [ ] Reuse Artemis approval policy before launching Pi when required
- [ ] Define whether Pi tool calls can trigger additional Artemis approvals
- [ ] Define Pi timeout and cancellation behavior
- [ ] Define path-escape handling and failure mode
- [ ] Define third-party Pi package and extension policy:
  - [ ] built-ins only for initial rollout
  - [ ] explicit allowlist for approved custom packages later
  - [ ] version pinning policy for Pi CLI/package
- [x] Add Pi profile validation
- [x] Validate Pi executable availability
- [ ] Validate Pi version compatibility
- [ ] Validate Pi session directory permissions
- [ ] Validate Pi working directory mapping
- [ ] Validate Pi provider/model settings
- [ ] Validate Pi extension/package policy settings
- [ ] Add Pi-focused tests
- [ ] Test Pi profile parsing
- [ ] Test Pi process startup and shutdown
- [ ] Test JSONL framing compliance
- [ ] Test Pi session creation and resume mapping
- [ ] Test Pi event-to-Artemis event translation
- [ ] Test Pi abort propagation
- [ ] Test Pi timeout handling
- [ ] Test missing Pi executable behavior
- [ ] Test invalid Pi RPC payload handling
- [ ] Test unsupported-model behavior

---

## Phase 3: Formalize Routing and Multi-Agent Handoffs

## Goal

Separate “which agent should handle this” from “which provider/model should this agent use,” then make sub-agent delegation part of the same runtime lineage.

### 3.1 Build profile-selection routing
- [x] Define route input fields:
  - [x] channel
  - [x] account/bot identity
  - [x] sender
  - [x] workspace
  - [x] explicit override from web UI
- [x] Define route precedence
- [x] Implement deterministic matching
- [x] Implement default-profile fallback
- [x] Add conflict-resolution behavior for overlapping rules

### 3.2 Reuse provider/model routing within profiles
- [x] Keep model-route hints as layer 2 routing
- [x] Resolve provider/model only after the profile is selected
- [x] Ensure auto-classification remains compatible with profile-local routes
- [x] Add tests for profile route plus model route composition

### 3.3 Migrate current runtime model-switching commands
- [x] Inventory existing `/models` and `/model` behavior
- [x] Define their durable-session equivalents
- [x] Update route-switch persistence so it writes to session state
- [x] Update cache invalidation when route changes
- [x] Add tests for switching provider/model without cross-session leakage

### 3.4 Refactor the `delegate` tool around profile-aware runtime
- [x] Keep the existing tool name for compatibility
- [x] Make delegation resolve through the first-class profile registry
- [x] Ensure delegated runs use the same session store/event model
- [x] Allow delegation to Pi-backed profiles
- [x] Define how native Artemis parent runs launch Pi child runs
- [x] Persist parent run ID on child runs
- [x] Persist child run IDs on parent runs or lineage relation table
- [x] Persist Pi-specific child metadata:
  - [x] Pi session ID
  - [x] Pi session file
  - [x] Pi backend kind
- [x] Record delegated prompt/context boundaries
- [x] Record delegated workspace boundaries
- [x] Record delegated approval boundaries
- [x] Stream Pi child progress back into parent-observable run events
- [x] Surface Pi child status while it runs autonomously
- [x] Support parent-requested abort propagation into Pi `abort`
- [x] Define how Pi child completion is summarized back into the parent conversation
- [x] Prevent recursive delegation loops involving Pi-backed profiles unless explicitly allowed
- [x] Preserve max-depth enforcement

### 3.5 Add handoff observability
- [x] Emit events for delegation start
- [x] Emit events for delegation completion
- [x] Emit events for delegation failure
- [x] Emit backend-kind metadata on delegation events
- [x] Emit Pi child-session identifiers on debug/trace events where safe
- [x] Expose lineage in control-plane queries
- [x] Expose lineage in UI trace view

### 3.6 Add routing and delegation tests
- [x] Tests for deterministic route resolution
- [x] Tests for route fallback
- [x] Tests for conflicting binding resolution
- [x] Tests for delegated run lineage
- [x] Tests for delegation into Pi-backed profiles
- [x] Tests for Pi child abort propagation
- [x] Tests for Pi child summary handoff
- [x] Tests for max-depth failure behavior
- [x] Tests for security-policy application during delegation

---

## Phase 4: Rationalize the Tool Surface and Close OpenClaw Parity Gaps

## Goal

Keep existing useful tools, classify them cleanly, and add the missing typed tools needed for parity.

### 4.1 Inventory the current tool surface
- [ ] List every current tool
- [ ] Group each tool into a capability family:
  - [ ] filesystem
  - [ ] process execution
  - [ ] web/browser
  - [ ] scheduling/automation
  - [ ] memory/context
  - [ ] communications/notifications
  - [ ] hardware/device
  - [ ] multi-agent orchestration
- [ ] Identify which tools already satisfy OpenClaw parity
- [ ] Identify which tools need aliases only
- [ ] Identify which tools require new typed implementations

### 4.2 Formalize tool metadata
- [ ] Add capability-group metadata
- [ ] Add “read-only vs side-effecting” metadata
- [ ] Add “approval required” hints where appropriate
- [ ] Add “UI-safe representation” metadata for control-plane rendering
- [ ] Expose metadata through control-plane endpoints

### 4.3 Preserve and standardize existing tools
- [ ] Keep `shell`
- [ ] Keep `file_read`
- [ ] Keep `file_write`
- [ ] Keep `browser`
- [ ] Keep `web_search`
- [ ] Keep `http_request`
- [ ] Keep `screenshot`
- [ ] Keep `image_info`
- [ ] Keep memory tools
- [ ] Keep cron/schedule tools
- [ ] Keep `delegate`
- [ ] Keep git operations
- [ ] Keep hardware/peripheral tools
- [ ] Document canonical usage and approval semantics for each family

### 4.4 Add `apply_patch`
- [ ] Define the structured patch format
- [ ] Define validation for allowed patch shape
- [ ] Define workspace-path restrictions
- [ ] Implement dry parse
- [ ] Implement apply
- [ ] Implement failure messages for malformed patches
- [ ] Add tests for:
  - [ ] add file
  - [ ] modify file
  - [ ] delete file
  - [ ] move/rename if supported
  - [ ] path escape rejection
  - [ ] read-only rejection

### 4.5 Add typed `process` or `exec`
- [ ] Decide canonical name
- [ ] Define input schema for:
  - [ ] command/program
  - [ ] args
  - [ ] cwd
  - [ ] env allowlist
  - [ ] timeout
  - [ ] output capture
  - [ ] streaming or polling mode if supported
- [ ] Implement process start
- [ ] Implement process completion capture
- [ ] Implement timeout/kill
- [ ] Implement cancellation
- [ ] Implement approval/security integration
- [ ] Add tests for allowed, denied, timed out, and canceled runs

### 4.6 Add `web_fetch`
- [ ] Define fetch-specific schema
- [ ] Reuse safe HTTP client internals where possible
- [ ] Add response truncation rules
- [ ] Add content-type handling
- [ ] Add domain restrictions
- [ ] Add tests for fetch success, size limit, timeout, and denial cases

### 4.7 Add `pdf`
- [ ] Define PDF metadata action
- [ ] Define PDF text extraction action
- [ ] Define page-inspection action
- [ ] Add safe size limits
- [ ] Add artifact output rules
- [ ] Add tests with representative PDFs

### 4.8 Add `canvas`
- [ ] Define what canvas means in Artemis:
  - [ ] render artifact
  - [ ] export image/PDF
  - [ ] structured drawing payload
- [ ] Implement minimum viable render/export path
- [ ] Add artifact persistence
- [ ] Add UI integration hook
- [ ] Add tests for rendering and export

### 4.9 Add `nodes`
- [ ] Define the logical contract for future node capabilities
- [ ] Reuse concepts from:
  - [ ] `browser.computer_use`
  - [ ] peripheral capability abstractions
- [ ] Define node discovery model
- [ ] Define node capability listing
- [ ] Define node action dispatch structure
- [ ] Keep implementation initially minimal if actual clients are deferred
- [ ] Add tests for schema validation and no-client failure handling

### 4.10 Add OpenClaw-compatibility aliases
- [ ] Map parity names to canonical tools
- [ ] Avoid alias sprawl by documenting one canonical tool per function
- [ ] Ensure aliases preserve approval behavior
- [ ] Add tests that alias invocations resolve correctly

### 4.11 Tool parity regression suite
- [ ] Add tool-registry snapshot tests
- [ ] Add capability-metadata tests
- [ ] Add approval/read-only behavior tests
- [ ] Add regression tests for alias compatibility

---

## Phase 5: Unify the Gateway and Introduce the Control Plane

## Goal

Make the gateway a first-class runtime surface and add operator APIs needed for the web UI.

### 5.1 Replace the current webhook execution path
- [ ] Remove direct `simple_chat` path from webhook handling
- [ ] Add session resolution in `/webhook`
- [ ] Add session creation when no matching session exists
- [ ] Route webhook input through `SessionRuntime`
- [ ] Persist all resulting turns and tool events

### 5.2 Preserve gateway security invariants
- [ ] Keep pairing behavior
- [ ] Keep bearer-token auth behavior
- [ ] Keep webhook secret validation
- [ ] Keep rate limiting
- [ ] Keep idempotency behavior
- [ ] Keep metrics and health endpoints
- [ ] Add regression tests for all preserved behavior

### 5.3 Define control-plane endpoints
- [ ] Add list-agents endpoint
- [ ] Add list-sessions endpoint
- [ ] Add session-detail endpoint
- [ ] Add list-runs endpoint
- [ ] Add run-detail endpoint
- [ ] Add tool-metadata endpoint
- [ ] Add pending-approvals endpoint
- [ ] Add approval mutation endpoint
- [ ] Add artifacts/datasets endpoint if separated

### 5.4 Define control-plane response contracts
- [ ] Session summary contract
- [ ] Session detail contract
- [ ] Run summary contract
- [ ] Run event contract
- [ ] Approval request contract
- [ ] Approval resolution contract
- [ ] Tool metadata contract
- [ ] Artifact summary contract

### 5.5 Add runtime event streaming
- [ ] Choose transport for event stream
- [ ] Define connect/resume semantics
- [ ] Define event ordering rules
- [ ] Define backfill or cursor behavior
- [ ] Emit events for:
  - [ ] run started
  - [ ] turn appended
  - [ ] tool call started
  - [ ] tool call completed
  - [ ] approval requested
  - [ ] approval resolved
  - [ ] delegation started
  - [ ] delegation completed
  - [ ] UI intent emitted
  - [ ] run completed
  - [ ] run failed

### 5.6 Gateway and control-plane tests
- [ ] Webhook tool-capable path tests
- [ ] Session lookup tests
- [ ] Control-plane endpoint contract tests
- [ ] Event stream tests
- [ ] Approval mutation tests
- [ ] Resume/reconnect tests

---

## Phase 6: Add Typed UI Intents and AG-UI Event Contracts

## Goal

Let the agent choose what to render using safe, typed structures instead of emitting arbitrary UI code.

### 6.1 Define the `UiIntent` schema
- [ ] Define a top-level component key
- [ ] Define dataset/artifact references
- [ ] Define optional title/subtitle fields if needed
- [ ] Define optional filters/sort/view state
- [ ] Define optional action affordances
- [ ] Define validation rules

### 6.2 Define the initial trusted component registry
- [ ] `table`
- [ ] `detail`
- [ ] `timeline`
- [ ] `chart`
- [ ] `approval`
- [ ] `diff`
- [ ] Add schema per component type
- [ ] Add renderer mapping per component type

### 6.3 Define dataset/artifact model for rendering
- [ ] Define how datasets are produced by tools or runtime
- [ ] Define how datasets are stored
- [ ] Define how datasets are referenced by UI intents
- [ ] Define TTL/retention rules if needed
- [ ] Define access restrictions by session/profile

### 6.4 Add runtime support for UI-intent emission
- [ ] Add helper APIs for runtime/tool layers to emit intent events
- [ ] Persist emitted intents
- [ ] Attach intents to runs and sessions
- [ ] Add observer events for intents
- [ ] Add control-plane serialization for intents

### 6.5 Add AG-UI transport contract
- [ ] Define event types the UI subscribes to
- [ ] Define UI-specific payload normalization
- [ ] Define how incremental updates are represented
- [ ] Define how user interactions return to the runtime

### 6.6 Enforce safe rendering boundaries
- [ ] Reject raw HTML payloads
- [ ] Reject arbitrary JSX/code payloads
- [ ] Reject unknown component types
- [ ] Reject invalid dataset references
- [ ] Add fail-closed behavior in runtime and frontend

### 6.7 UI-intent and AG-UI tests
- [ ] Schema validation tests
- [ ] Dataset reference validation tests
- [ ] Unknown component rejection tests
- [ ] Event emission tests
- [ ] Incremental UI update tests

---

## Phase 7: Build the Web Control UI

## Goal

Ship a web-first operator surface for sessions, runs, approvals, and agent-directed data rendering.

### 7.1 Scaffold the frontend
- [ ] Create frontend package/app structure
- [ ] Configure bundling/build pipeline
- [ ] Wire frontend serving through the Rust gateway
- [ ] Add environment/config handling for local development
- [ ] Add route structure for the control UI

### 7.2 Build the top-level application shell
- [ ] Add global layout
- [ ] Add app navigation
- [ ] Add connection state indicator
- [ ] Add session/profile context provider
- [ ] Add event-stream connection provider

### 7.3 Add agent profile views
- [ ] Agent profile list
- [ ] Agent profile details
- [ ] Current active profile indicator
- [ ] Profile switching flow

### 7.4 Add session list and session selection
- [ ] Session list view
- [ ] Filtering by:
  - [ ] agent profile
  - [ ] channel
  - [ ] sender
  - [ ] active/archived
- [ ] Session summary cards
- [ ] Session detail route
- [ ] Resume/open existing session action
- [ ] Start new session action

### 7.5 Add operator chat surface
- [ ] Chat transcript view
- [ ] User input composer
- [ ] Session-aware message send
- [ ] Loading/running indicator
- [ ] Error presentation
- [ ] Streamed response rendering

### 7.6 Add run trace inspection
- [ ] Run list for current session
- [ ] Run event timeline
- [ ] Tool call display
- [ ] Tool result display
- [ ] Delegation lineage display
- [ ] Approval event display
- [ ] UI intent event display
- [ ] Failure/retry indicators

### 7.7 Add approvals workflow
- [ ] Pending approvals list
- [ ] Approval detail panel
- [ ] Approve action
- [ ] Reject action
- [ ] Approval result feedback
- [ ] Refresh/stream synchronization

### 7.8 Add typed AG-UI rendering surface
- [ ] Table renderer
- [ ] Detail renderer
- [ ] Timeline renderer
- [ ] Chart renderer
- [ ] Approval renderer
- [ ] Diff renderer
- [ ] Dataset/artifact lookup layer
- [ ] Fail-closed rendering for invalid intents

### 7.9 Add resilience and continuity features
- [ ] Event stream reconnect
- [ ] Resume with cursor
- [ ] Session-state refresh after reconnect
- [ ] Handling for completed runs after disconnect
- [ ] Handling for daemon restart

### 7.10 Frontend tests
- [ ] Route tests
- [ ] Session selection tests
- [ ] Chat flow tests
- [ ] Approval flow tests
- [ ] Event stream reconnect tests
- [ ] Typed component rendering tests

---

## Phase 8: Hardening, Migration, and Rollout

## Goal

Make the integrated system safe to operate and practical to adopt.

### 8.1 Extend diagnostics and startup checks
- [ ] Add session-store health checks
- [ ] Add agent-profile validation in doctor/startup
- [ ] Add control-plane readiness checks
- [ ] Add event-stream readiness checks
- [ ] Add frontend asset/serving readiness checks if needed

### 8.2 Add performance instrumentation
- [ ] Measure session load latency
- [ ] Measure run execution overhead vs baseline
- [ ] Measure event stream latency
- [ ] Measure gateway latency after unification
- [ ] Measure channel latency after unification
- [ ] Measure UI render/update latency for live runs

### 8.3 Add migration path for existing users
- [ ] Document config migration for `agents`
- [ ] Document runtime behavior changes for `/webhook`
- [ ] Document session storage changes
- [ ] Document compatibility status for existing channel flows
- [ ] Document compatibility status for existing delegate-agent usage

### 8.4 Update documentation
- [ ] Runtime architecture docs
- [ ] Session model docs
- [ ] Agent profile docs
- [ ] Tool surface docs
- [ ] Control-plane API docs
- [ ] Web UI operator docs
- [ ] Migration notes

### 8.5 Define rollout gates
- [ ] Session persistence verified across restart
- [ ] Channel regression suite green
- [ ] Webhook parity suite green
- [ ] Tool parity suite green
- [ ] Approval/security suite green
- [ ] Web control UI operational
- [ ] Migration docs complete

### 8.6 Define deferred follow-on roadmap
- [ ] Desktop node host design
- [ ] Mobile node client design
- [ ] Node capability protocol expansion
- [ ] Computer-use sidecar convergence plan
- [ ] Peripheral/node capability unification plan

---

## Cross-Cutting Workstreams

These tasks should be revisited in every phase.

### A. Security
- [ ] Preserve workspace scoping rules
- [ ] Preserve approval enforcement
- [ ] Preserve secret redaction in logs and tool output
- [ ] Review Pi executable, package, and extension trust policy
- [ ] Prevent arbitrary frontend code execution
- [ ] Review new endpoints for auth exposure

### B. Observability
- [ ] Emit events for new runtime stages
- [ ] Add metrics for session/runs/approvals/UI intents
- [ ] Preserve existing health/metrics behavior
- [ ] Add failure diagnostics for new persistence and event layers

### C. Documentation
- [ ] Update docs after every completed phase
- [ ] Record any material contract changes immediately
- [ ] Keep operator docs aligned with actual runtime behavior

### D. Regression Safety
- [ ] Run existing test suites after every major milestone
- [ ] Add new targeted tests before removing old runtime behavior
- [ ] Keep behavioral parity visible through end-to-end tests

---

## Suggested Milestone Cuts

### Milestone 1
- [ ] Phase 1 complete
- [ ] SessionRuntime exists
- [ ] CLI and one non-web surface use it

### Milestone 2
- [ ] Phase 2 complete
- [ ] Phase 3 complete
- [ ] Agent profiles, Pi-backed delegation, and lineage are stable

### Milestone 3
- [ ] Phase 4 complete
- [ ] Typed parity tools and aliases are stable

### Milestone 4
- [ ] Phase 5 complete
- [ ] Gateway and control plane are stable

### Milestone 5
- [ ] Phase 6 complete
- [ ] AG-UI contracts are stable

### Milestone 6
- [ ] Phase 7 complete
- [ ] Web control UI is operational

### Milestone 7
- [ ] Phase 8 complete
- [ ] System is hardened and ready for broader use

---

## Completion Definition

This effort is done only when all of the following are true:
- [ ] All runtime entrypoints use the shared session runtime
- [ ] Sessions, runs, approvals, tools, and UI intents persist durably
- [ ] Agent profiles are the canonical isolation and routing layer
- [ ] Pi operates as a first-class autonomous sub-agent backend through profile-based delegation
- [ ] OpenClaw parity set is mapped or implemented with typed tools
- [ ] Gateway `/webhook` uses the same tool-capable execution path as other surfaces
- [ ] AG-UI control plane and typed web UI are operational
- [ ] Regression, security, and migration coverage are in place
