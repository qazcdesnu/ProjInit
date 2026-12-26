# Material folders

The three folders where you put material for the agent: `reference/`, `legacy/`, `private/`.

## When to use

| Folder | What goes in | Committed |
| --- | --- | --- |
| `reference/` | Material you keep consulting during development (research notes, specs, papers, outside API docs, saved web pages) | Yes |
| `legacy/<name>/` | An earlier project done without ProjInit. The agent reads it and starts from that understanding. Not changed after it goes in | Yes |
| `private/` | Material that must not go into the repository (contracts, internal documents, customer data samples) | No |

- If you put material in before the first task, the agent reads it first and tells you what it learned.
- Add more at any time during development. Every time a session starts, a hook tells the agent what material there is.

## Default

- All three folders are empty. If a folder does not exist, make it and put the material in.
- `.gitignore` already has `/private/`.

## How to change

- Command: none in particular. Put files in the folder (`mkdir -p reference && cp <file> reference/`).
- Say: "I put the payment API spec in reference. Use it for the payment feature design"
- Say: "Save the content of this web page in reference"

## More

- The agent reads text, markdown, CSV, JSON, PDF and images directly. Convert Word, Excel, PowerPoint and HWP files to PDF, markdown or CSV before putting them in.
- The agent keeps what each piece of reference material is and what it is for in the reference list (`knowledge/semantic/Reference.md`).
- When research the agent did with web search or page reading becomes the basis of a decision, it saves a research note in `reference/research/` without being asked.
- Put in a legacy project without `.git` and dependency folders (`node_modules/`, `.venv/`).
- `reference/` and `legacy/` are committed. Do not put secrets in them.
- When the agent reads material in `private/`, its content is sent to the model too. Do not put API keys or passwords in it. Other computers and cloud sessions do not have this folder.
- Documents do not link into `private/`. A check blocks forcing a commit of files in `private/`.
- The folder names are in `[paths]` of `projinit.toml`. Usually you do not change them.

The rules are in the material folder rules (`knowledge/procedural/MaterialRule.md`).
