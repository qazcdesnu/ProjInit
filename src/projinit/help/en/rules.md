# Changing rules

Pick rule candidates from repeated problems, and put into the rules only what the user decides.

## When to use

- Use it to fit the rules to your project when the same check failure or the same stop repeats.
- Work blocked by checks, stops of autonomous runs, and files changed again after an upgrade pile up as signals. Signals are inside the git folder (`.git/projinit/signals.jsonl`) and are not committed.
- A rule candidate is a proposal picked from the signals: "this rule should change". It goes into the review queue and the user decides.

## Default

- You may change the rule documents (`knowledge/procedural/`) to fit the project.
- The rule change gate looks at commits that change rule documents.
- The agent adds rule candidates when the PR unit ends.

## How to change

- Command: `<projinit> rules usage` counts, for each rule section, the work it helped, the work it blocked and the bypasses.
- Command: `<projinit> rules candidates` shows the rule candidates. Add `--add` to put them in the review queue.
- Say: "Let's review the rule candidates" (`/review`)
- Say: "Change the commit rules like this"

## More

### Review

- See the items of the review queue one at a time with `/review` (`$review` in Codex). Rule candidates are decided here too.
- A rule chosen to change is registered as an issue and fixed. Write `Rule candidate: R<n>` in the message of that commit.

### Rule change gate

The check that looks at changes to rule documents when you commit (`check_rules`).

- It blocks growing a rule document further once it is past 1.5 times its base copy.
- It blocks one commit growing the rule documents by more than 4KB.
- It blocks changing rule documents and check settings in the same commit. `[rules] check_paths` in `projinit.toml` sets which files count as check settings.
- Deleting commands, paths, links or section numbers, or changing a `<!-- projinit: protected -->` section, passes only when it points at a rule candidate the user decided.

The rules are in section 20 of the verification tools (`knowledge/procedural/VerificationTools.md`).
