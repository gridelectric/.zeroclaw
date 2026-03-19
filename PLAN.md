# ExecPlan: OpenClaw Capability Integration into Artemis

**Summary**
- Build one first-class `SessionRuntime` that becomes the only execution path for CLI, channels, webhook gateway, and the new web control UI. Replace the current split across [channels](/Users/davidmccarty/.zeroclaw/worktrees/ms-graph-auth-redesign/src/channels/mod.rs), [gateway](/Users/davidmccarty/.zeroclaw/worktrees/ms-graph-auth-redesign/src/gateway/mod.rs), and [agent](/Users/davidmccarty/.zeroclaw/worktrees/ms-graph-auth-redesign/src/agent/agent.rs) with a shared runtime.
- Use AG-UI as the agent-user protocol and treat CopilotKit as optional frontend ergonomics only, based on the [AG-UI overview](https://docs.ag-ui.com/) and [CopilotKit stack overview](https://www.copilotkit.ai/).
- Optimize for behavior parity, not literal OpenClaw porting: preserve Artemis’ Rust-native architecture, but match the operator-facing capabilities and workflows.
- Make agent profiles the primary unit of isolation: each profile owns provider/model, workspace scope, auth/tool policy, route bindings, and a durable session namespace.
- Deliver web control UI first. Design companion node/mobile/macOS apps behind the same session and capability protocol, but keep them out of the first delivery wave.

**Implementation Changes**
- Introduce a dedicated session subsystem backed by a workspace-local SQLite store. Persist `agent_id`, `session_id`, channel identity, route state, message turns, tool calls/results, approvals, UI intents, and summary snapshots. Keep `conversation_histories` only as a cache, not the source of truth.
- Expand `Config.agents` from delegate-only definitions into first-class agent profiles. Add fields for `workspace_root`, `tool_profile`, `auth_profile`, `route_bindings`, `session_policy`, and `ui_policy`; keep existing provider/model/system prompt/api-key override/temperature/max-depth fields.
- Create a single runtime service that loads a session, assembles the system prompt, resolves the target agent profile, runs the tool loop, persists events, and emits AG-UI events. CLI `agent`, chat channels, and `/webhook` must all call this service.
- Replace the current gateway `simple_chat` path with the shared runtime. Keep `/webhook` as a compatibility adapter, but make it session-aware and tool-capable. Add a control-plane namespace for listing agents, sessions, runs, approvals, and tool metadata, plus an AG-UI-compatible event stream endpoint.
- Formalize routing in two layers. Layer 1 selects the agent profile by explicit binding or rule match on channel/account/sender/workspace. Layer 2 selects provider/model inside that agent profile, reusing the existing model-route hint system.
- Rebuild multi-agent support around the same agent profiles. The `delegate` tool becomes a first-class handoff mechanism that creates child runs tied to the parent session/run tree, records lineage, and exposes handoff state in the UI.
- Keep the existing tool registry as the base capability surface, but split it into named capability groups and publish tool metadata to the control plane. Reuse current tools for `shell`, `file_read`, `file_write`, `browser`, `web_search`, `http_request`, `screenshot`, `image_info`, `schedule/cron`, `delegate`, `git`, memory, and hardware/peripheral actions.
- Add the missing OpenClaw-parity tool surface as typed Artemis-native tools: `apply_patch` for structured edits, `process`/`exec` as a structured subprocess tool, `web_fetch` as a fetch-focused wrapper, `pdf` for extraction/inspection, `canvas` for render/export jobs, and `nodes` as the future companion-app/device capability bridge. Keep legacy tool names as aliases where helpful, but prefer typed tool APIs over shell emulation.
- Do not let the model emit arbitrary frontend markup. Add a typed UI-intent contract where the agent chooses registered components such as `table`, `detail`, `timeline`, `chart`, `approval`, and `diff`, always referencing dataset IDs or run artifacts. The frontend resolves these intents into trusted components.
- Build a new web control UI as a standalone React SPA served by the Rust gateway. Its responsibilities are operator chat, agent/session switching, live run inspection, approvals, tool/result trace, dataset browser, and AG-UI-driven component rendering.
- Treat “apps/nodes” as the next phase behind the same capability protocol. Reuse the existing `browser.computer_use` sidecar pattern and peripheral capability abstractions as the starting point for later desktop/mobile node hosts, rather than inventing a separate execution model later.
- Preserve current security policy semantics everywhere. Tool allow/deny, approval, workspace scoping, public-bind restrictions, and secret redaction must apply identically whether the run starts from CLI, channel, webhook, or web UI.

**Public APIs / Interfaces**
- `agents` config becomes the canonical agent-profile map, not only delegate settings.
- New persistent models: `SessionRecord`, `SessionTurn`, `RunRecord`, `ToolExecutionRecord`, `ApprovalRecord`, `UiIntent`, `DatasetArtifact`, and `RouteBinding`.
- New runtime interface: `SessionRuntime::run(input, agent_id, session_id, surface, reply_target)` returning streamed events and a persisted run ID.
- New gateway/control surfaces: AG-UI event stream endpoint, session/agent listing endpoints, run detail endpoints, approval mutation endpoints, and a compatibility adapter from existing `/webhook` requests into `SessionRuntime`.
- New UI-intent schema: typed component key, dataset/artifact reference, optional state snapshot/delta, and user-action callbacks routed back as tool/action events.
- New tool taxonomy: capability group metadata, aliases for parity names, and explicit “safe render” vs “side-effecting” annotations for UI presentation and approvals.

**Test Plan**
- Session lifecycle: create, resume, restart, and archive sessions; verify no loss of turns, route state, or tool trace across daemon restarts.
- Cross-surface continuity: start a conversation in Telegram/Discord/webhook, continue it in the web UI, and confirm the same session history, agent profile, approvals, and tool state are visible and reusable.
- Gateway unification: verify `/webhook` can execute the full tool loop and produces the same behavior as CLI/channel runs.
- Routing correctness: verify agent-profile bindings by channel/account/sender, verify in-chat model/provider changes stay scoped to the targeted session, and verify fallback routing behaves deterministically.
- Multi-agent handoff: verify delegate calls create child runs, preserve parent context, respect depth limits, and surface lineage in the control UI.
- Tool parity: verify every required OpenClaw capability is either mapped to an existing tool or implemented as a new typed tool; verify aliases do not break existing prompts or tests.
- Security: verify approval gates, workspace scoping, secret scrubbing, public-bind protection, and read-only mode remain enforced through UI and API entrypoints.
- UI rendering: verify dataset-bound UI intents render correct trusted components, unknown component types fail closed, and no arbitrary HTML/JSX from the model is executed.
- Performance/regression: verify AG-UI streaming works under long tool runs, and the durable session store does not materially regress channel latency or daemon stability.

**Assumptions / Defaults**
- AG-UI is the required interaction protocol. CopilotKit is not the backend contract; it can be layered in later as a UI convenience library if desired.
- Behavior parity is the target, not a literal OpenClaw file/endpoint clone.
- Agent profiles are the primary isolation boundary.
- Web control UI ships in the first complete program; desktop/mobile/node apps are designed but follow later.
- SQLite is the primary durable store for sessions and run traces. File-based `workspace/sessions/` artifacts are optional export/archive outputs, not the live source of truth.
- The agent decides what to render through typed UI intents tied to datasets/artifacts, never by emitting arbitrary UI code.
