# Feedback

Writes up problems of ProjInit itself and sends them to the ProjInit repository. Sent only when you approve.

## When to use

- It is the way to tell ProjInit to fix itself when the same problem repeats in the common checks, rules or upgrades.
- Send only problems of ProjInit, not problems of your project.

| Mode | Meaning |
| --- | --- |
| `off` | Does nothing. |
| `batch` | When a repeated problem appears, only a draft is made; drafts are shown together when the PR unit ends and asked about one at a time. |
| `now` | When a draft is made, a hook tells the agent at once. |

## Default

- `off`.

## How to change

- Command: `<projinit> feedback --mode batch`
- Command: to init with it on, `<projinit> init --feedback batch`
- Say: "Turn feedback on"
- Say: `/feedback` (`$feedback` in Codex)

## More

### Drafts

- Drafts live only inside the git folder. They are not committed and stay on this computer.
- `<projinit> feedback list` shows draft candidates and drafts. `draft --signal <key>` makes a skeleton, `edit` changes it, `show` shows the whole text to send, and `discard` throws it away.
- The agent uses these commands through the `feedback` skill.

### Filtering

- `<projinit> feedback check` looks for emails, text that looks like keys, absolute paths and the project name. If any is found, nothing is sent.
- Do not put in project code, content of `private/` or people's names.

### Sending

- The agent shows the whole text to send, and only when the user approves does it send with `<projinit> feedback send`.
- With the GitHub CLI `gh`, it makes an issue in the ProjInit repository. Without it, it gives an issue link with the content filled in.
- What was sent and what was not are kept in the event record.

The rules are in section 4.17 of the task management rules (`knowledge/procedural/TaskRule.md`).
