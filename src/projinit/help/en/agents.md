# Supported agents

Choose which of Claude Code, Codex and Antigravity to use. You can add or remove one later.

## When to use

- If you use only Claude Code, keep the default.
- If you use Codex or Antigravity too, turn it on. Every agent that is on reads the same rule documents (`AGENTS.md`) and gets the same checks.

## Default

- Only Claude Code is on (`projinit.agents` is `claude`).

## How to change

- Command: at init, `<projinit> init --agent claude --agent codex`
- Command: later, `<projinit> init --refresh-common --agent claude --agent codex`
- Command: for Antigravity, add `--agent antigravity`.
- Say: "Let me use Codex too"

## More

- Turning Claude Code on makes `CLAUDE.md`, `.claude/settings.json` (hooks) and `.claude/skills/`. A skill is called with `/<name>`.
- Turning Codex on makes `.codex/hooks.json` (hooks) and `.agents/skills/`. A skill is called with `$<name>`.
- Codex runs only the hooks you have trusted. After you trust the folder, the 'Hooks need review' screen appears: choose 'Trust all and continue' (ProjInit has 3 hooks, or 8 with the team on; if someone else made the repository or the number differs, look at the commands under 'Review hooks' first). If you skipped the screen, type `/hooks` and press `t`. Hooks that are not trusted are skipped. If the hook commands change, trust them again. On macOS and Linux the commands read the version from `projinit.toml`, so an upgrade does not change them; on Windows every upgrade changes them. Even without trust, the git hooks and CI still check.
- Turning Antigravity on makes `.agents/hooks.json` (hooks) and `.agents/skills/`. The skill folder is the same as Codex's, so with both on there is one set. A skill is called with `/<name>` (with Codex on too, the skill descriptions say `$<name>`).
- Antigravity runs hooks only after you trust the folder when you first open it. Even without trust, the git hooks and CI still check.
- Working in an agent that is not on the list means it has no hooks or skills, so the checks and guidance do not run on their own. So `check`, the git hooks and the `task`, `event` and `issue` commands print a one-line warning with the command that adds it, and the `Current agent` line of `<projinit> status` shows it too. The agent is told by its environment variable (Claude Code `CLAUDECODE`, Codex `CODEX_THREAD_ID`, Antigravity `ANTIGRAVITY_AGENT`).
- With the team on, every agent in use gets the worker role definitions and the team hooks.
