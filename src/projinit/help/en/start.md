# Start

Initialize a folder and start the first task.

## When to use

- Do it once when you start a new project.
- Init makes rule documents and automatic checks in the folder. After that, an agent (Claude Code or Codex) works by those rules.
- After init, type `/start` in Claude Code (`$start` in Codex) and the first task starts. The agent asks only one thing: what you want to make. Then it talks with you, writes the product vision and the first roadmap, and makes the first commit.
- If you put material in `reference/`, `legacy/` or `private/` beforehand, the agent reads it first in the first task (`<projinit> help materials`).

## Default

- Only Claude Code is used. The team and feedback are off.
- The workflow is one PR per task, and the agent asks as soon as something needs deciding.
- If even one file to be made already exists, init writes nothing.

## How to change

- Command: `<projinit> init --root <folder>`
- Command: add `--agent claude --agent codex` to use Codex too (`--agent antigravity` for Antigravity), `--team` to start with the team on, and `--repository <address>` if you have a remote repository.
- Command: to remake the common files after changing the settings, `<projinit> init --refresh-common`
- Say: "Initialize this folder with ProjInit"
- Say: after init, `/start`

## More

### Start in a terminal

Run ProjInit directly with `uvx`, without installing it. You need uv and git.

```sh
uvx --from git+https://github.com/qazcdesnu/ProjInit@v<version> projinit init --root ~/my-project
cd ~/my-project
claude
```

### Start on the web

If you have no terminal, open the repository in Claude Code on the web and paste this sentence.

> Initialize this repository with ProjInit. Run `uvx --from git+https://github.com/qazcdesnu/ProjInit@v<version> projinit init`, then read AGENTS.md and start the first task (/start).

### What init makes

| Kind | Files |
| --- | --- |
| Entry document | `AGENTS.md`, and `CLAUDE.md` through which Claude Code reads it |
| Rule documents | `knowledge/procedural/` |
| Task management documents | `knowledge/index.md`, the roadmap, issues, the ongoing record, the done record |
| Settings | `projinit.toml` |
| Automatic checks | the hooks in `.claude/settings.json`, `.githooks/`, `.github/workflows/verify.yml` |
| skill | `start`, `guide`, `workflow`, `review`, `facts`, `events`, `recall`, `feedback`, `team-setup` in `.claude/skills/` (`.agents/skills/` for Codex) |

Init does not make documents of the project itself, such as the product vision or the design. The agent writes them with you in the first task.

### What to see next

- See the current settings and what to do with `<projinit> status`. In words, say "show the current settings".
- To ask the help in words, use `/guide` (`$guide` in Codex).
- Before the first milestone, the agent walks you through the settings: `<projinit> help setup`
- For unfamiliar words, `<projinit> help terms`
