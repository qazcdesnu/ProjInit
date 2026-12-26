# Documentation rules

This document holds the rules for all documentation work in the project. The full list of documents is in the [document index](../index.md).

## 1. Documents-first principle

- Work in the project runs on two tracks: **documentation work** and **code work**. The [pointer conventions](Traceability.md) link the two.
- Documents are the rules for code work. Code follows the documents; documents do not follow the code.
- The order of work is always **write or change the document → write code as the document says**. The code side of the steps is in the [code rules](CodeRule.md#1-documents-first-steps).
- Do not change code first and then fit the documents to the code.
- If documents and code disagree, the document is the standard. Fix the code to match the document, or, if the intent changed, fix the document first and then the code.
- Every rule of the project is kept only in documents inside the project, with `AGENTS.md` as the root. When the user gives a new policy, put it in these documents. Do not keep rules in an agent tool's private memory (Claude Code memory and so on) or in files outside the repository. Content there is not visible to other workers or in other environments, and it cannot be checked when it disagrees with the documents.
- When you set or change a rule, format or ID scheme that can be checked by machine, specify the checker for it in the [verification tools](VerificationTools.md) and build it in the same task. Do not put the checker off for later or leave it optional.

## 2. Format

- Write every document in markdown (`.md`).
- Write documents and records in the project's language, English. Answer the user in the language the user writes in.
- Documents go under the knowledge store `knowledge/` ([2.1 Document location](#21-document-location)). The exceptions are two documents at the root.
  - `AGENTS.md`: the entry document ([7. Entry document](#7-entry-document)).
  - `README.md`: the introduction and usage for someone seeing the repository for the first time (what it is, how to install and run it, basic facts). It links the project with users, developers and coding agents. People first meet the project through the README, and agents look in the README for the usage to tell the user. Do not write rules or design in it; link to the documents in `knowledge/`. If the same content is in the README and a rule document, nobody can tell when they disagree.
    - The README may be absent. If present, it goes at the root. It is reached from the index through the [optional link](#3-link-rules) [README](../../README.md "optional") on this line, so it needs no other link.
    - Work that changes what the README says (introduction, install and run steps, commands, version and so on) also fixes the README in the same task. Before finishing, check that the README matches the change.
- Material brought in from outside the project (reference material, legacy projects) is not documentation, so it does not go in `knowledge/`. Material folders and list documents follow the [material folder rules](MaterialRule.md).
- Each document starts with one `#` title, and the first paragraph says the purpose of the document.
- Number subheadings like `## 1. Title`. Anchors become short and stable.
- Do not use spaces in paths and file names.

### 2.1 Document location

The knowledge store is the long-term memory of the project. Documents are split into four folders by the kind of memory they hold. Only the index `knowledge/index.md` sits directly under it.

| Folder | Kind of memory | Documents |
| --- | --- | --- |
| `knowledge/procedural/` | How to do the work | Rule documents (this document, the code, pointer, task management, commit, PR and material folder rules, the verification tools) |
| `knowledge/semantic/` | What is true | Product vision `ProductVision.md`, architecture `Architecture.md`, detailed design `design/`, material lists `Reference.md` and `Legacy.md`, other project documents |
| `knowledge/episodic/` | What happened | Ongoing `Ongoing.md`, Done `Done.md`, Done archive `Done-M<n>.md`, autonomous run log `AutonomousRunLog.md` |
| `knowledge/prospective/` | What to do next | Roadmap `Roadmap.md`, issues `Issue.md`, review queue `ReviewQueue.md` |

- Put a new document in the folder that fits its content. Project documents the rules do not name go in `knowledge/semantic/`.
- The checkers look for the documents the common rules name only in their set folders.

## 3. Link rules

- Refer between documents with the markdown link syntax `[document name](document path)`.
  - Example: `[document index](index.md)`
- Write the path relative to the document that holds the link. It must match the real file and folder names, letter case included. On a file system that ignores case (the macOS default) it may open, but where case counts (Linux CI) it breaks.
- Do not just mention a document's name as text; always link it.
- To point at a section of a document, use `[name](document.md#anchor)`. The anchor is made from the heading in this order.
  1. Remove inline code marks (`` ` ``) in the heading, and keep only the shown name of links.
  2. Change letters to lowercase.
  3. Remove characters that are not letters (any script), digits, `_`, `-` or spaces.
  4. Change spaces to `-`.
  5. If the same anchor already exists in the document, add `-1`, `-2` … after it.
  - Example: `## 3. Link rules` → `#3-link-rules`
- **Optional link**: a document that may be absent but, if present, must be in a set place (for example `README.md`) is linked with the link title `"optional"`, as `[name](path "optional")`.
  - If the target is absent, it is not a broken link.
  - If the target exists, it is checked like a normal link, and the orphan document check follows it like a normal link. So if that document is put somewhere other than where the link points, it becomes unreachable.
  - If there is an anchor, it is checked only when the target exists.
  - It has no effect on code pointers. A code pointer's target must always exist.
- Do not put normal or optional links into the local material folder (`private/`). Write the path as inline code ([local material folder in the material folder rules](MaterialRule.md#5-local-material-folder-private)).
- Links to code (code pointers) follow the [pointer conventions](Traceability.md#2-pointers-from-documents-to-code).
- Links in code blocks and inline code are taken as examples and not checked. When you show a link format as an example, always write it inside code.

## 4. No orphan documents

- An orphan document is a document that cannot be reached by following links from the [document index](../index.md). Documents under `knowledge/` and the root `README.md` count. The entry documents `AGENTS.md` and `CLAUDE.md` are read before the index, so they do not count.
- There must be no orphan documents.
- When you make a new document, add a link to it from the [document index](../index.md) or from a parent document reachable from the index in the same task.
- A new document includes a link back to its parent document (at least the [document index](../index.md)).
- When you delete a document or change its name or path, fix every link that pointed at it at the same time.

## 5. Adding a document

1. Make a markdown document under `knowledge/`.
2. Write it to fit the format and link rules of this document.
3. Add a link and a description to the matching work group (documentation work / code work) of the [document index](../index.md).
4. Run the verification of section 6 below.

## 6. Verification

When documentation work is done, run the batch check `<projinit> check` of the [verification tools](VerificationTools.md#1-how-to-run). The [document link checker](VerificationTools.md#3-document-link-checker) checks broken links and orphan documents, the [pointer checker](VerificationTools.md#4-pointer-checker) checks code pointers, and the [task management checker](VerificationTools.md#6-task-management-checker) checks the task management documents.

## 7. Entry document

The entry document `AGENTS.md` is the root of the documents. Claude Code imports it with the `@AGENTS.md` line in `CLAUDE.md`. Rules go only in `AGENTS.md`; do not add them to `CLAUDE.md`. Workers read it first. It only says which documents to read and in what order. It holds no concrete rules, steps or commands at all and sends everything to the documents below it. If the same content is in the entry document and a document below, nobody can tell when they disagree.

The entry document uses only this format.

- The first line is a `#` title, followed by one paragraph that states the purpose.
- After that come only `##` headings and one-line `- ` list lines. Each list line must have at least one link to a document under `knowledge/`.
- Do not use code blocks, inline code, tables, numbered lists or any other paragraphs.
- It must have a link to the [document index](../index.md).

If you want to put concrete content in the entry document, find the document below it where that content belongs, write it there, and leave only a link to that document in the entry document. The [document link checker](VerificationTools.md#3-document-link-checker) checks this format.
