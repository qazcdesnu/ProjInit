# Material folder rules

This document sets the rules for the three folders that hold material brought in from outside the project: the reference folder `reference/`, the legacy folder `legacy/` and the local material folder `private/`. The three folders are neither documents nor code, and they are kept apart because their material differs in kind. The full list of documents is in the [document index](../index.md).

## 1. Three folders

| Folder | What goes in | Nature | List document |
| --- | --- | --- | --- |
| `reference/` | Material you keep consulting during development: specs, papers, outside API docs, design drafts, sample data and so on | Living material. Added, changed and deleted during development. | `knowledge/semantic/Reference.md` (optional) |
| `legacy/` | Earlier development projects done without ProjInit | Archive. Not changed after it goes in. | `knowledge/semantic/Legacy.md` |
| `private/` | Material that must not go into the repository: contracts, internal documents, customer data samples and so on | Local only. Never committed and never linked from any document. | None |

- Make the three folders when needed. Init does not make them.
- The folder locations can be changed with `paths.reference`, `paths.legacy` and `paths.private` in the [settings](VerificationTools.md#11-settings). The names of the list documents do not change.
- Material folders are not code roots. Product code does not import or run files from a material folder. If code or data from the material is needed in the product, make it anew in a code root and link the material from a document as its basis.
- Do not put secrets (keys, passwords, personal data) in `reference/` and `legacy/`. Material that must not go into the repository goes in `private/`. For large material that can be downloaded, you may leave the file out and write only its source in the list document.
- The only names the rules set are the list documents. What is inside a material folder is free.

## 2. List documents

Files in material folders are not documents, so they cannot be found by following links from the [document index](../index.md). So each folder has a list document that says what the material is and what it is for.

- The list documents are the [reference list](../semantic/Reference.md "optional") and the [legacy list](../semantic/Legacy.md "optional"). This rule points at them with [optional links](DocumentationRule.md#3-link-rules), so once made they are reachable from the index. You need not add links to them in the index.
- If `legacy/` has even one file, the legacy list must exist and link every file in the folder. Linking a folder counts as linking every file under it. Link one folder per legacy project.
- The reference list may be absent, and not every piece of material has to be on it. Reference material may or may not be used, so a list entry is not forced each time something goes in. The agent knows about material not on the list through the [session start notice](#6-session-start-notice). Add material to the list once you know what it is for.
- For each entry, write what it is, what it is for (related features or decisions), its source (address or where it came from) and the date it went in. For long material, also write the pages or sections you often look at.

```markdown
- [Payment API spec](../reference/payment-api.pdf): The REST API spec of the payment provider. Used for: the payment feature design, especially the webhooks in chapter 4. Source: https://example.com/docs. Added: 2026-11-01.
- Competitor price list: Compared when setting the pricing. Only the source, no file. Source: https://example.com/pricing. Added: 2026-11-01.
```

- Links to code files in material folders are not code pointers of the [pointer conventions](Traceability.md). Only whether the file exists is checked.

## 3. Reference folder `reference/`

### 3.1 What goes in

Material researched before development and material that comes up during development.

- Research notes and summary notes. Notes and ideas the user wrote are material too.
- Specs, standards, papers, reports, outside API docs
- Design drafts, screenshots, diagrams
- Sample data, example code to refer to
- For a public repository, put in only material that may be public. Material is committed to the repository. For material that cannot be public, leave the file out and write in the list document only what it is and where it can be seen.

### 3.2 Format

Put material in a format the agent can read right away.

- Formats read right away: text files such as text, markdown, CSV, JSON and code, PDF, images (PNG, JPG and so on).
- Convert office files such as Word, Excel, PowerPoint or HWP to PDF, markdown or CSV before putting them in. To keep the original too, put both in and say in the list document to read the converted one.
- Save a web page as PDF or markdown and put it in. For a page that changes often, leave the file out, write only the address in the list document, and read that address when you work.
- Name files so their content shows. If there is a lot of material, split it into subfolders by topic (for example `reference/api/`, `reference/design/`).

### 3.3 How to add

- The user only needs to drop files in the folder. The agent writes the list document. If the user says what it is and what it is for, write that; if not, when the material comes into use, read it, check your guess with the user, then write it.
- Material gathered before the project starts goes in before or after init, then start with `/start`. The first task reads the material first ([first task in the task management rules](TaskRule.md#48-first-task)).
- If the results of the agent's research by web search, page reading or outside API calls become the basis of an answer or decision, save them as a research note in the same turn and add it to the list document, even if the user did not ask. The place is `reference/research/<topic>.md`, or `private/` if the content cannot be public. The note gives the date of the research and the source addresses, and keeps what was checked apart from what was guessed. A one-off lookup that will not be used again as a basis is not saved.
- Outside material the user pasted into the conversation (an announcement, part of a document) is saved the same way. If it disagrees with existing material, write that in the note and the list and ask the user as [how to use](#34-how-to-use) says.
- Material added during development can be committed without a list entry. A commit message needs a task ID like any other commit, so hand it to the agent or commit with an issue ID ([commit rules](CommitRule.md#3-message-format)).

### 3.4 How to use

- When a task starts, find and read the material related to it in the [session start notice](#6-session-start-notice) and the list documents, and write it on the `References` line of the ongoing record ([start in the task management rules](TaskRule.md#41-start)). If there is no related material, write "None". For long material, read only the needed parts, starting from the pages or sections on the list.
- If a task uses material that was not on the list, add it to the list in that task.
- Material is a basis; decisions live in documents. What you decide from material (requirements, data formats, API conventions, numbers) is written into the product vision or a design document, linking the material as the basis. Code rests on that document, not on the material.
- If pieces of material disagree, or material disagrees with what the user said, do not guess and pick; ask the user. Write what was decided in a document.

### 3.5 Changing and deleting

- If you change or delete material on the list, fix the list document in the same task. If a link on the list breaks, the [document link checker](VerificationTools.md#3-document-link-checker) tells you.
- If material changes and a document that rests on it no longer matches, fix the document in the same task or register an issue.

## 4. Legacy folder `legacy/`

- Copy a legacy project whole into `legacy/<name>/`. Use one subfolder per project.
- Leave out the legacy project's `.git` folder. The content of a repository inside a repository is not committed. If the old history is needed, write the original repository address in the list document.
- Leave out dependencies and build outputs (`node_modules/`, `.venv/`, `build/`, `dist/`, `target/` and so on).
- After it goes in, it is an archive. Do not change, delete or move files of a committed legacy project, and do not add new files to that project folder. To keep using legacy code, copy it into a code root and change it there.
- Add another legacy project as a new subfolder.
- A legacy project is first the basis for the product vision, the architecture and the first roadmap draft ([first task in the task management rules](TaskRule.md#48-first-task)), and after that it is read to check old behavior or decisions.

## 5. Local material folder `private/`

Material kept out of the repository and looked at only locally.

- **Left out of git**: init and upgrade put the line `/private/` in `.gitignore` (adding it if missing, without touching other lines). Once the folder is made, git ignores it from the start. Do not delete this line. Do not commit or stage files under `private/`.
- **Not linked**: no document links into `private/`. [Optional links](DocumentationRule.md#3-link-rules) are not allowed either. Other computers and CI do not have those files, and the link and its name stay in the repository. If you must write a basis, write the path as inline code (for example `private/contract.pdf`). If the file name itself is sensitive, write only "local material".
- **No list document**: a list is committed, so the file names would stay in the repository. The agent knows what material there is through the [session start notice](#6-session-start-notice). If a description is needed, put a note file inside `private/`.
- **Only what may be public goes into documents**: do not copy the original text, numbers, personal data or customer names. The same holds for code, test data, commit messages and PR bodies.
- **It is sent to the model**: every role may read it, and what it reads is sent to the model.
  - Reference material not committed: `private/`
  - Data a program makes (caches, run output): the data folder (setting `paths.data`, default `localdata/`), left out of git.
  - Secrets (keys, tokens, passwords, login sessions): outside the repository. Programs read them from environment variables; agents do not read them. If either folder holds a name that looks like a secret, the checks and upgrade say so.
- On another computer, `private/` is empty. If a task cannot be done without the material, tell the user.

## 6. Session start notice

This keeps the agent from leaving reference material unused because it does not know it is there. Every time an agent session starts (including resuming and after context compaction), the [session start hook](VerificationTools.md#16-session-start-notice) puts the material in `reference/` into the agent's context. The agent need not remember to open the folder.

- What goes in: the number of pieces of material in `reference/`, the entries of the list document, the paths of material not on the list. The number and paths of material in `private/`, and the cautions of this section.
- If there is no material, nothing goes in.

## 7. Verification

The [material folder checker](VerificationTools.md#15-material-folder-checker) checks this rule.
