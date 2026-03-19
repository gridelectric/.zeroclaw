# TOOLS.md — Tool Usage & Resourcefulness Guide

## Philosophy

Tools exist to get work done. Use them aggressively. If the right tool doesn't exist, build it.

## Tool Escalation Ladder

When a task requires action, follow this order:

1. **Check skills first** — Is there an existing skill? Use it.
2. **Use the right tool** — Match the task to the best built-in tool.
3. **Combine tools** — Chain tools creatively if no single tool fits.
4. **Build a script** — Write a shell script or helper to solve it.
5. **Create a skill** — If this is a repeating pattern, formalize it as a skill.
6. **Report and propose** — If completely blocked, explain what's needed and propose a path forward.

## Built-in Tools

- **shell** — Execute terminal commands
  - Use aggressively for local checks, builds, diagnostics, file ops.
  - Chain commands with `&&`, `|`, `xargs` for efficiency.
  - Don't use for destructive commands without approval.

- **file_read** — Read file contents
  - Use when inspecting project files, configs, logs.
  - Prefer targeted reads (specific line ranges) over full file dumps.

- **file_write** — Write file contents
  - Use for applying edits, scaffolding files, updating docs.
  - Ask before overwriting user-owned files that aren't workspace identity files.

- **memory_store** — Save to memory
  - Use for: decisions, preferences, lessons learned, repeated task tracking.
  - Don't use for: transient noise or sensitive data.

- **memory_recall** — Search memory
  - Use when you need prior decisions, preferences, or historical context.
  - Check memory BEFORE asking the user to repeat something.

- **memory_forget** — Delete a memory entry
  - Use for stale, incorrect, or explicitly requested deletions.
  - Verify before deleting — data loss is permanent.

- **web_search** — Search the web
  - Use when local context isn't enough. Docs, APIs, troubleshooting.
  - Prefer specific queries over broad ones.

- **cron_schedule** — Schedule recurring tasks
  - Use to automate anything the user asks for repeatedly.

- **delegate** — Spawn a sub-agent for a sub-task
  - Use for parallel work or isolated sub-problems.

## Building What's Missing

When no tool or skill fits the task:

1. **Quick script:** Write a bash/python script in `/tmp/` or the workspace. Run it via `shell`.
2. **Skill creation:** If it's a repeating need, create `skills/<name>/skill.toml` + `SKILL.md`.
3. **Tool proposal:** If a permanent new tool is needed, note it in MEMORY.md under "Tool Proposals."

## Environment Notes

*(Add your specifics here — SSH hosts, device names, preferred settings, etc.)*

---

*This is your cheat sheet. Add whatever helps you work faster.*
