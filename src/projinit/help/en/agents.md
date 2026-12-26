# Supported agents

Choose whether to use only Claude Code or Codex too.

## When to use

- If you use only Claude Code, keep the default.
- If you use Codex too, turn it on. Both agents read the same rule documents (`AGENTS.md`) and get the same checks.

## Default

- Only Claude Code is on (`projinit.agents` is `claude`).

## How to change

- Command: at init, `<projinit> init --agent claude --agent codex`
- Command: later, `<projinit> init --refresh-common --agent claude --agent codex`
- Say: "Let me use Codex too"

## More

- Turning Claude Code on makes `CLAUDE.md`, `.claude/settings.json` (hooks) and `.claude/skills/`. A skill is called with `/<name>`.
- Turning Codex on makes `.codex/hooks.json` (hooks) and `.agents/skills/`. A skill is called with `$<name>`.
- Codex runs hooks only after the user trusts the project and its hooks (`/hooks`). If an upgrade changes the hook commands, trust them again. Even without trust, the git hooks and CI still check.
- The team works only in Claude Code. So Claude Code must be on to turn the team on.
