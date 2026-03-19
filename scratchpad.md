# SCRATCHPAD

## PURPOSE

This is a scratchpad for AI coding agents to use for temporary notes, ideas, and other information that is not relevant to the current task. It is not a source of truth and should not be used for any other purpose.  

### RULES


## IDEAS

* ** so my idea behind this project repo is that I want to create a custom personal AI assistant very similar to open claw, zero claw, and nano claw. What I wanna do is cherry pick the core features and functionality of these agents, and create my own unique version of it. I want to use the latest and greatest technologies available, and I want to create a system that is both powerful and easy to use. I want to be able to use this assistant for a variety of tasks, such as coding, writing, research, managing email read write send pretty much anything and everything with outlook exchange email create rules, sort, categorize, summarize, etc. this agent will also be fully integrated into the suite of Microsoft apps using the graph API and open AISLLM's. I wanna start with the agents core functionality, which is using markdown files that exist in an obsidian vault as the project files. The agent should be able to read, write, and edit these markdown files, and should be able to create new markdown files, and organize them in a way that makes sense to the user. These marked down files will set and establish the agents system. Prompts instructions, roles and responsibilities behaviors crown jobs. Memories, tools function, calling everything. The agent will have full access to read and write and delete these files as well as various other full access permissions that is just the beginning the way that I will communicate with the agent will be through either telegram or WhatsApp messaging app this way I can communicate via my mobile device or an emulator if I'm on the desktop as the last resort, if I'm on the desktop then I will interact with this agent, using a custom gooey powered by a GUR copilot kit. This is a means for the agent to receive natural language input processed to users query, and then the agent itself will generate a UI based on the data or information that will be presented to the user in a way that the agent decides. So if I'm on the desktop at the office, then I will most likely start an electron app that houses this agent and that's how we communicate no beefs several Advanced features for file and document uploading or attachments. There will be the capabilities to generate images and charts and spreadsheets and graphs and document some PDFs and whatever the agent decides would be the best way to communicate with the user that's just a start. The agent will be 100% autonomous and have control and access of its own device its own MacBook Pro once I start the server then I'm going to disable the device from being able to sleep or hibernate and it will just stay plugged in and running indefinitely so that the agent can work around the clock. So this is just a brief explanation of the reason or purpose for this project just to get us started and give you an idea of where we're going so that you can generate a detailed and comprehensive and accurate technical roadmap now let's move onto more specific tasks and goals.**

### UI-UX

- the URUX will be or will consist of the core featuring functionality will be the AG – U copilot kit from this github repo `https://github.com/CopilotKit/CopilotKit.git`

### USER-AGENT COMMUNICATIONS

- *References* 

**nanoclaw**
    - Repo: `https://github.com/qwibitai/nanoclaw.git`
    - Docs: `https://nanoclaw.dev/`   
    - 

**zeroclaw**
    - Repo: `https://github.com/zeroclaw-labs/zeroclaw.git`
    - Docs: `https://www.zeroclawlabs.ai/docs`

**openclaw**
    - Repo: `https://github.com/openclaw/openclaw.git`
    - Docs: `https://docs.openclaw.ai/` 

### PROJECT FILES STRUCTURE

- files in this project will be in written and obsidian markdown format meaning that all of the files need to have a proper and comprehensive properties section for each note table of content, internal linking wiki links, back links, callouts code blocks Esca draw drawings, charts, base canvas everything that obsidian has to offer. The reason being is that obsidian has an extremely powerful knowledge graph and data relationship, identification feature that is too powerful to ignore.

### AGENT TOOLS AND CAPABILITIES

- the agents, tools and capabilities will derive primarily and mostly from the identification and extraction from call, nanoclaw, zeroclaw, and openclaw, other similar autonomous AI agents. This refers to web hooks, commands custom/command commands, API calls,…

- the agent will also have the ability to invoke sub agents, and or teams of agents, running in parallel overseen by an orchestration agent or layer of abstraction. May implement openAI's agent swarm concept featuring handoffs. I may also include open AR's real time API for real-time voice integration. The agent will also have the browser, use function and capabilities, computer use function and capabilities. The agent will utilize Crawford AI functions and capabilities if requested or prompted to crawl and scrape any websites in order to extract data.

### AGENT MEMORY AND KNOWLEDGE BASE

- the agents, memory and knowledge base is going to be a semi hybrid approach, meaning that most of the agents memory and knowledge base will come from the markdown files within the code base however, there may be a small integration of a vector database that Cannon will be used for large data set indexing, chunking and storage, but primarily marked down format for persistent and short term, knowledge or memory

### AGENT AUTONOMY AND DECISION MAKING

- so I also want the agent to decide it's on prompting dependent on the user query or situation or problem to solve or task to accomplish. Meaning that I am going to provide the agent with a substantially and very comprehensive collection of AI agent prompts ranging from all industrial domains and domain specific situations or scenarios so based on the task, I sign or the query that is given or the goal the agent wants to accomplish. It will then initiate a basic book fundamental workflow or standard operating procedure. (this will happen at the very beginning of every single agent interaction.) where the agent is going to recite back to the user the users, query or input in order to verify and clarify users, intent, and that the AI assistant understands the user. After this initial interaction, the agent will then decide which tools or functions or capabilities it needs to use in order to accomplish the task or goal. It will then initiate a workflow based on the task or goal that it needs to accomplish.

- the exact same concept, purpose, and workflow will apply and kick off immediately following the assistance choice of prompts to use in regards to skills. I will provide a comprehensive directory of skills that the agent can choose from to help increase its accuracy and output quality.

### AGENT SECURITY AND PRIVACY

- 

### AGENT DEPLOYMENT AND MAINTENANCE

- 

### AGENT MONITORING AND LOGGING

- 

### AGENT ERROR HANDLING AND RECOVERY

- 

### AGENT PERFORMANCE OPTIMIZATION

- 

### AGENT DOCUMENTATION AND TRAINING

**Agent Lightning**

- Repo: `https://github.com/microsoft/agent-lightning.git`
- Docs: `https://microsoft.github.io/agent-lightning/stable/`

- so this agent will be a combination or built from the combination of the best of the best for performance and optimization. Most likely I will integrate the lemon agent get a repo into this agent, which is a self improving self teaching agent. I will also integrate the nano agent get a repo into this agent, which is a lightweight and fast agent. I will also integrate the zero agent get a repo into this agent, which is a powerful and feature-rich agent. I will also integrate the open agent get a repo into this agent, which is a comprehensive and customizable agent.

### AGENT TESTING AND QUALITY ASSURANCE

- 

### AGENT VERSION CONTROL AND RELEASE MANAGEMENT

- 

### AGENT COMPLIANCE AND REGULATORY REQUIREMENTS

- ***NONE***

### AGENT ETHICAL CONSIDERATIONS

- ***NONE***

## 2026-03-11 - NANOCLAW DISSECTION NOTES

### REPO STATUS

- cloned upstream repo into `.tmp/nanoclaw`
- completed first-pass feature dissection across 10 feature buckets
- populated repo-level NanoClaw analysis hub notes and 50 per-feature markdown notes under `analysis/nanoclaw/`

### CORE ARCHITECTURE TAKEAWAYS

- NanoClaw core is a single Node.js host process with SQLite persistence, a per-group queue, file-based IPC, and containerized Claude execution
- the host process is the control plane and the container is the execution plane
- the strongest reusable design idea is the credential proxy pattern that keeps real Anthropic credentials out of the container
- state is split between SQLite for operational data and filesystem/markdown folders for group memory and working context

### IMPORTANT DESIGN REALITIES

- the core repo does not actually ship working channel implementations in this branch; `src/channels/index.ts` is only placeholder comments until skills/forks are merged
- customization is code-first and branch-first, not config-first
- the current branch has local `.claude/skills/*`, but `docs/skills-as-branches.md` still describes older marketplace configuration patterns
- setup and docs still talk about Apple Container, but runtime code currently hardcodes Docker in `src/container-runtime.ts`

### FEATURES BUCKETED FOR ANALYSIS

- bootstrap and setup
- runtime orchestrator
- channels and routing
- memory state and groups
- container security and credentials
- scheduler and background jobs
- agent runtime and MCP tools
- skills and extensibility
- deployment and service ops
- testing and verification

### REUSE / ADAPT SIGNALS FOR CUSTOM AGENT

- reuse the host/container split, per-group isolation model, credential proxy idea, and scheduler authorization boundary
- adapt the channel model so Outlook/Exchange/Teams can be added cleanly without pretending they already fit the current minimal interface
- adapt the state model so provider object IDs, sync cursors, attachments, and Graph-specific metadata can be persisted cleanly
- reject any future design that passes raw provider credentials directly into agent runtimes

### QUALITY / RISK NOTES

- `npm ci` succeeded in the NanoClaw checkout
- `npm run typecheck` succeeded
- `npm test` streamed passing suites across the observed modules, but did not end with a clean final summary before the session drained; possible open-handle or shutdown-timer issue remains to verify
- there is no direct Microsoft Graph support in core NanoClaw, but the clean insertion points are now obvious: channels, host-side credential brokering, scheduler jobs, and MCP tools

## 2026-03-11 - ZEROCLAW DISSECTION NOTES

### REPO STATUS

- cloned upstream repo into `.tmp/zeroclaw`
- completed first-pass feature dissection across 12 feature buckets
- populated repo-level Zeroclaw analysis hub notes and 60 per-feature markdown notes under `analysis/zeroclaw/`

### CORE ARCHITECTURE TAKEAWAYS

- ZeroClaw is a Rust-first agent operating system, not just a chat loop
- the central control plane is the combination of `src/main.rs`, `src/agent/*`, and `src/config/schema.rs`
- the strongest reusable patterns are the typed config contract, Axum gateway, daemon supervision/backoff model, broad tool registry, and explicit security/approval layers
- the repo also ships a real operator surface through the React dashboard and an auxiliary Python companion package

### IMPORTANT DESIGN REALITIES

- this repo is materially broader than NanoClaw and already includes built-in channels, daemon/service management, cost tracking, skills, tunnels, and hardware surfaces
- some status surfaces lag source reality: the integrations registry still marks some connectors as coming soon even though source modules exist
- `runtime.kind = "cloudflare"` is documented and represented in config, but `src/runtime/mod.rs` currently only implements `native` and `docker`
- remote branch churn is high: 572 remote branches were visible during analysis, which is a real maintenance signal

### FEATURES BUCKETED FOR ANALYSIS

- bootstrap, config, and install
- cli and agent orchestrator
- gateway and channel routing
- memory, storage, and rag
- security, approval, and sandboxing
- providers, auth, and model routing
- tools, automation, and sop
- daemon, cron, service, and health
- observability, cost, and ops
- skills, integrations, and tunnels
- hardware, peripherals, firmware, and robot kit
- web dashboard and python companion

### REUSE / ADAPT SIGNALS FOR CUSTOM AGENT

- reuse the typed config schema, gateway/channel model, memory abstraction, daemon scheduler, tool registry, and explicit security policy layers
- adapt these surfaces so Outlook, Exchange, Teams, and Microsoft Graph become first-class connector families with typed config, approvals, background jobs, and health reporting
- adapt the memory model to persist Graph object IDs, delta links, sync cursors, attachment references, and tenant scoping cleanly
- reject any design that treats Graph as just another model provider or hides enterprise actions inside generic shell/http tools

### QUALITY / RISK NOTES

- `cargo test --locked --test component -- --list` compiled successfully in the Zeroclaw checkout and enumerated 174 component tests
- the dashboard build is part of release packaging, so the web surface is operationally real and not just experimental
- the security and SOP surfaces are richer in code than in top-level docs, so source inspection matters more than README summaries
- there is no native Microsoft Graph implementation yet, but the best insertion points are now clear: config schema, auth profiles, gateway/channel adapters, tool families, daemon jobs, memory backends, and operator observability

## 2026-03-13 - PROPOSED AGENT ARCHITECTURE

- I have a directory for prompts in a directory for skills. These directories are very large with hundreds of files or hundreds of prompts and hundreds of skills in the directories I would like to implement a feature or a process to where with every user query before the agent begins working they immediately summarize or try to infer or whatever anyways they they come to the conclusion or come to the analysis of the users query the core you know idea behind it, and then search both the prompts and the skills to that would help them or increase the the better output and efficiency and consistency of the agent. Maybe even create a skill that searches for the skill or addresses what I have just provided so this way every time that I query the agent, it will equip itself with the best skills as well as a prompt scratch that so the agent will equip itself with the skills or decide what skills to use which it will be mandatory to use at least two skills per query, but if the agent invokes any other agents or any sub agents, then part of that process is that that agent is going to search through the prompts directory to find the best prompt to use according to the task and the purpose of invoking the agent

## 2026-03-13 - AGENT LIGHTNING DISSECTION NOTES