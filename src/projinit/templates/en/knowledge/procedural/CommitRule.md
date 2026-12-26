# Commit rules

This document sets the unit, timing and message format of git commits. Every commit is tied to a task ID of the [task management rules](TaskRule.md). The [commit message checker](VerificationTools.md#10-commit-message-checker) checks the message format (section 3), and workers keep to the commit unit and timing (section 2). The full list of documents is in the [document index](../index.md).

## 1. Purpose

From the commit history alone, you can tell which work (roadmap task, issue, hotfix) each change came from. With the task ID of a commit you can find the work in the [roadmap](../prospective/Roadmap.md) or the [issues](../prospective/Issue.md) and the detailed record in [Done](../episodic/Done.md).

## 2. Commit unit and timing

- One commit holds the changes of only one task (or a few tasks handled together). Do not mix changes of unrelated tasks in one commit.
- When a task ends, commit after you have also [finished it](TaskRule.md#43-finishing). So the finishing commit holds the code and document changes together with the `[x]` in the roadmap or issues and the done record.
- If a task is long, make intermediate commits while it is in progress (`[~]`) too ([keeping records](TaskRule.md#45-keeping-records)). Even then, commit only when the [verification tools](VerificationTools.md) pass. For code work, make the [stubs](CodeRule.md#1-documents-first-steps) so the checks pass, then commit.
- Do not commit with the ID of a task not started yet (`[ ]`).
- Commit on a task branch, and push to the remote right after each commit. Do not commit to `main` directly; changes reach `main` when the user merges a PR ([PR rules](PullRequestRule.md)).

## 3. Message format

```text
<task ID>[, <task ID>…][(in progress)]: <summary>

<body (optional)>

<trailers (optional)>
```

**Subject line**

- It starts with the task ID. For several tasks, write them all separated by `, `. Do not write ranges like `I1-I5` or a milestone alone like `M0`. A milestone ID is used only in branch names and PR titles when the [PR unit](PullRequestRule.md#6-pr-unit) is the milestone. Do not write the same ID twice.
- An intermediate commit of an unfinished task (ongoing record, stubs) adds `(in progress)` right after the IDs.
- Then write `: ` (a colon and one space) and the summary.
- The summary says in one English sentence what this commit did, with no period at the end.
- The subject line is 72 characters or fewer.
- The task IDs must be in the [roadmap](../prospective/Roadmap.md) or the [issues](../prospective/Issue.md).

**Body**

- Write it after one blank line below the subject.
- Sum up what changed and why. The details are in the done record, so do not repeat them.

**Trailers**

- Git trailers such as `Co-Authored-By:` go after the body, after a blank line.

Example:

```text
M1-T2: Add the login screen and session storage

Added the login form and session token storage. When the token
expires, the app goes back to the login screen.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
```

## 4. Exceptions

- Merge commits are not checked. Subjects git makes (starting with `Merge `, `Revert `, `fixup! `, `squash! `) need not follow the format either.
- A repository with commits from before this rule writes a base commit in `check.commit_baseline` of the [settings](VerificationTools.md#11-settings). The base commit and those before it are not checked, and the old history is not rewritten. A repository that started with this rule leaves it empty.

## 5. Enforcement

- The `.githooks/commit-msg` hook checks the message with the [commit message checker](VerificationTools.md#10-commit-message-checker) on every commit and blocks the commit if it breaks the rule. Installing it and setting `core.hooksPath` are in [automatic runs](VerificationTools.md#9-batch-and-automatic-runs).
- Do not use `git commit --no-verify`, which skips the hook. A commit that skipped it still shows up in the history check ([6. Verification](#6-verification)).

## 6. Verification

Every commit message after the base commit is checked. This history check is part of the batch check of the [verification tools](VerificationTools.md#1-how-to-run), so it runs when work ends, on commit and in CI.
