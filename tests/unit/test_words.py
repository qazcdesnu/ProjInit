"""Tests for the word tables and for the checkers and record commands reading English words.

@doc: knowledge/semantic/design/Language.md#97-낱말-표
"""

import dataclasses
import io
import re
import string
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from projinit import lang
from projinit.board import check_board, parse_board
from projinit.check_commits import check_message, parse_subject
from projinit.check_hooks import agent_hooks
from projinit.check_pointers import _confirmed
from projinit.check_rules import approved_candidates, candidate_re, protected_sections
from projinit.check_tasks import collect_problems, parse_issues, parse_roadmap, parse_run_log
from projinit.config import CONFIG_FILE, load_project
from projinit.doclib import extract_links, heading_anchors
from projinit.feedback import Draft, feedback_candidates, issue_body, read_draft, write_draft
from projinit.feedback import main as feedback_main
from projinit.fragments import Fragment, parse_fragment, render_fragment
from projinit.help import help_dir
from projinit.lang import en, ko
from projinit.lang.table import WORD_GROUPS, Words
from projinit.managed import QUESTIONS_DOC, Question, add_questions, merge_texts, read_questions
from projinit.orca import orca_yaml, worktree_include
from projinit.records import command_main, main
from projinit.report import check_evaluation, check_worker_report
from projinit.rules import add_candidates, rule_candidates
from projinit.rules import main as rules_main
from projinit.run_checks import run_progress
from projinit.template import template_dir
from tests.support import RepoTestCase

_TABLES = {"ko": ko.WORDS, "en": en.WORDS}
_HANGUL_RE = re.compile(r"[\u3131-\u318e\uac00-\ud7a3]")
_ANCHOR_RE = re.compile(r"(?:TaskRule\.md|\{rule\})#([^)\s]+)")
# The evaluation is read by whole field names, so the Korean worker field may start with the task field.
_KNOWN_OVERLAPS = {("ko", "field_task", "field_worker")}


def _places(text: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


class TableTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Language.md#97-낱말-표"""

    def test_both_tables_hold_the_same_names(self) -> None:
        names = {field.name for field in dataclasses.fields(Words)}
        for table in _TABLES.values():
            self.assertEqual(set(dataclasses.asdict(table)), names)

    def test_counts_in_the_english_words_are_singular_for_one(self) -> None:
        for count, times in ((1, "1 time"), (2, "2 times")):
            with self.subTest(count=count):
                self.assertEqual(lang.fill(en.WORDS.rules_times_text, key="K", times=count), f"K {times}")
                self.assertEqual(lang.fill(en.WORDS.rules_times_events_text, key="K", times=count, events="E1"), f"K {times}, E1")
                evidence = lang.fill(en.WORDS.feedback_evidence_text, kind="Rule", key="K", count=count, detail="d")
                self.assertEqual(evidence, f"Signal: Rule 'K' {times}\nFirst problem sentence: d")
        self.assertEqual(lang.fill(ko.WORDS.rules_times_events_text, key="K", times=1, events="E1"), "K 1번, E1")

    def test_no_word_is_empty(self) -> None:
        for language, table in _TABLES.items():
            empty = [name for name, value in dataclasses.asdict(table).items() if not isinstance(value, str) or not value.strip()]
            self.assertEqual(empty, [], language)

    def test_english_table_has_no_korean(self) -> None:
        korean = [name for name, value in dataclasses.asdict(en.WORDS).items() if _HANGUL_RE.search(value)]
        self.assertEqual(korean, [])

    def test_texts_take_the_same_values_in_both_languages(self) -> None:
        for name, value in dataclasses.asdict(ko.WORDS).items():
            self.assertEqual(_places(value), _places(getattr(en.WORDS, name)), name)

    def test_groups_name_words_of_the_table(self) -> None:
        names = {field.name for field in dataclasses.fields(Words)}
        for group, members in WORD_GROUPS.items():
            self.assertLessEqual(set(members), names, group)

    def test_words_used_together_do_not_start_with_one_another(self) -> None:
        for language, table in _TABLES.items():
            for group, members in WORD_GROUPS.items():
                for first in members:
                    for second in members:
                        if first == second or (language, first, second) in _KNOWN_OVERLAPS:
                            continue
                        one, other = getattr(table, first), getattr(table, second)
                        self.assertFalse(other.startswith(one), f"{language} {group}: {one!r} starts {other!r}")
                        # What the checkers match is the name with its colon; that must never overlap.
                        self.assertFalse(f"{other}:".startswith(f"{one}:"), f"{language} {group}: {one!r} equals {other!r}")

    def test_korean_words_are_the_ones_the_records_already_use(self) -> None:
        table = ko.WORDS
        self.assertEqual(table.record_sections, ("계획", "진행 기록", "결정 사항", "변경 파일", "결과", "검증"))
        self.assertEqual(table.placeholder_lines, ("- 아직 없음", "- 없음"))
        self.assertEqual(table.event_kinds, ("사용자 요청", "사용자 결정", "맡김", "보고", "수락", "반려", "사용자에게 올림", "사용자에게 알림"))
        self.assertEqual(table.reject_criteria, ("완료 조건 미달", "결함", "요청 밖", "결정 충돌", "근거 없음"))
        self.assertEqual(table.legacy_reject_criteria, ("보고 충돌", "지나치게 구체적", "지나치게 넓음"))
        self.assertEqual(table.fact_kinds, ("결정", "사실", "선호"))
        self.assertEqual(table.run_states, ("진행", "멈춤"))
        self.assertEqual(table.fragment_states, ("진행", "완료"))
        self.assertEqual(list(table.feedback_fields.values()), ["ProjInit 버전", "증상", "재현", "기대 동작", "제안", "근거"])
        self.assertEqual((table.in_progress_mark, table.rule_candidate), ("(진행 중)", "규칙 후보"))
        self.assertEqual((table.protect_mark, table.pointer_check, table.optional_title), ("<!-- projinit: 보호 -->", "- 포인터 확인: ", "선택"))

    def test_english_words_are_those_of_the_design(self) -> None:
        table = en.WORDS
        self.assertEqual(table.record_sections, ("Plan", "Progress", "Decisions", "Changed files", "Result", "Verification"))
        self.assertEqual(table.placeholder_lines, ("- Not yet", "- None"))
        self.assertEqual(table.event_kinds, ("User request", "User decision", "Assigned", "Report", "Accepted", "Rejected", "Raised to user", "Told user"))
        self.assertEqual(table.reject_criteria, ("Done-when unmet", "Defect", "Out of scope", "Decision conflict", "No basis"))
        self.assertEqual(table.legacy_reject_criteria, ("Report conflict", "Too specific", "Too broad"))
        self.assertEqual(table.fact_kinds, ("Decision", "Fact", "Preference"))
        self.assertEqual((table.in_progress_mark, table.rule_candidate), ("(in progress)", "Rule candidate"))
        self.assertEqual((table.protect_mark, table.pointer_check, table.optional_title), ("<!-- projinit: protected -->", "- Pointer check: ", "optional"))
        self.assertEqual((table.no_issues, table.cancelled, table.review_light), ("No issues registered.", "Cancelled", "light"))

    def test_match_word_ignores_letter_case_and_gives_the_table_form(self) -> None:
        self.assertEqual(lang.match_word(" user DECISION ", en.WORDS.event_kinds), "User decision")
        self.assertEqual(lang.match_word("사용자 결정", ko.WORDS.event_kinds), "사용자 결정")
        self.assertIsNone(lang.match_word("Decision", en.WORDS.event_kinds))


class TemplateWordsTest(RepoTestCase):
    """The words that must match the templates of their language, for every language that has templates.

    @doc: knowledge/semantic/design/Language.md#97-낱말-표
    """

    def languages(self) -> list[str]:
        return [language for language in lang.LANGUAGES if template_dir(language).is_dir()]

    def read(self, language: str, relative: str) -> str:
        return (template_dir(language) / relative).read_text(encoding="utf-8")

    def test_korean_has_templates(self) -> None:
        self.assertIn("ko", self.languages())

    def test_anchors_of_the_table_are_in_the_rule_document(self) -> None:
        for language in self.languages():
            anchors = heading_anchors(self.read(language, "knowledge/procedural/TaskRule.md"))
            used = {anchor for value in dataclasses.asdict(_TABLES[language]).values() for anchor in _ANCHOR_RE.findall(value)}
            self.assertEqual(len(used), 6, language)
            self.assertEqual(used - anchors, set(), language)

    def test_lines_the_commands_look_for_are_in_the_templates(self) -> None:
        for language in self.languages():
            table = _TABLES[language]
            self.assertIn(f"\n{table.no_issues}\n", self.read(language, "knowledge/prospective/Issue.md"), language)
            self.assertIn(f"\n{table.none}\n", self.read(language, "knowledge/episodic/Ongoing.md"), language)
            done = self.read(language, "knowledge/episodic/Done.md")
            intro = next(line for line in done.splitlines() if line.startswith(table.doc_intro_start))
            self.assertIn(table.doc_list_start, intro, language)
            self.assertIn(f"\n{table.events_index_start}", self.read(language, "knowledge/index.md"), language)
            self.assertIn(f'"{table.optional_title}")', self.read(language, "knowledge/index.md"), language)
            self.assertTrue(self.read(language, "team/worker.md").startswith(table.agent_mark), language)
            self.assertTrue(self.read(language, "team/evaluator.md").startswith(table.agent_mark), language)
            self.assertIn(f"\n## {table.section_report}\n", self.read(language, "team/worker.md"), language)
            self.assertIn(f"\n## {table.evaluation}\n", self.read(language, "team/evaluator.md"), language)

    def test_help_source_has_the_settings_heading(self) -> None:
        for language in lang.LANGUAGES:
            with lang.using(language):
                folder = help_dir()
                if folder.name == language:
                    self.assertIn(f"\n{_TABLES[language].help_settings_heading}\n", (folder / "setup.md").read_text(encoding="utf-8"))


class AppleLocaleTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Language.md#22-초기화할-때-고르기"""

    def test_macos_setting_is_read_when_no_variable_is_set(self) -> None:
        self.assertEqual(lang.detect({}, lambda: "en_US", lambda: "ko_KR"), "ko")
        self.assertEqual(lang.detect({"LANG": "C.UTF-8"}, lambda: "", lambda: "ko_Kore_KR\n"), "ko")
        self.assertEqual(lang.detect({}, lambda: "ko_KR", lambda: "en_KR"), "en")

    def test_variables_come_before_the_macos_setting(self) -> None:
        self.assertEqual(lang.detect({"LANG": "en_US.UTF-8"}, lambda: "", lambda: "ko_KR"), "en")
        self.assertEqual(lang.detect({"PROJINIT_LANGUAGE": "en"}, lambda: "", lambda: "ko_KR"), "en")

    def test_unreadable_setting_goes_on_to_the_operating_system(self) -> None:
        self.assertEqual(lang.detect({}, lambda: "Korean_Korea", lambda: ""), "ko")
        self.assertEqual(lang.detect({}, lambda: "", lambda: ""), "en")

    def test_a_given_environment_does_not_read_this_computer(self) -> None:
        self.assertEqual(lang.detect({}, lambda: ""), "en")


_SETTINGS = '[projinit]\nlanguage = "en"\nagents = ["claude"]\n\n[team]\nenabled = true\n\n[team.roles.api]\npaths = ["src/api/**"]\n'
_ROADMAP = """# Roadmap

## M0 Base

- [x] M0-T1 First task
- [~] M0-T2 Second task

## M1 Next

- [ ] M1-T1 To do
- [ ] M1-T2 Other
  - Depends on: M1-T1
  - Write scope: `src/**`
  - Done when: `true`
"""
_ISSUE = """# Issues

## List

No issues registered.
"""
_ONGOING = """# Ongoing

This document records the work in progress.

## M0-T2 Second task

- Started: 2026-10-31

### Plan
- Do the second thing.

### Progress
- 2026-10-31: Started the task.

### Decisions
- Not yet
"""
_DONE = """# Done

This document is the detailed record of finished work. The full list of documents is in the [document index](../index.md).


## M0-T1 First task

- Started: 2026-10-30
- Finished: 2026-10-30

### Plan
- Do the first thing.

### Progress
- 2026-10-30: Did it.

### Decisions
- None

### Changed files
- `a.py`

### Result
- Works.

### Verification
- Passed
"""
_EVENTS = """# Event record M0 Base

This document records events.

- E1 User decision: Use plan A
  - Date: 2026-10-31
  - Task: M0-T2
  - Parties: User → Lead
"""
_INDEX = """# Index

| Document | What |
| --- | --- |
| Event record (`episodic/Events-M<n>.md`) | The events of each milestone. |
"""
_BOARD = "# blackboard\n\n## Assignments\n\n### M1-T1 → api\n- Goal: a\n- Scope: b\n- Done when: c\n- Notes: d\n- Evaluation: light\n\n## Shared summary\n\nNone\n"
_REPORT = "Done.\n\n## Report\n- Task: M1-T1\n- Result: Done\n- Changed files: `src/api/a.py`\n- Checks: `python -m unittest` passed\n- Basis: design 2\n- Blockers: None\n"
_EVALUATION = "## Evaluation\n- Task: M1-T1\n- Worker: api\n- Verdict: Reject\n- Reject reason: No basis\n- To fix: Add a test\n- Checked: ran it again\n"
_REVIEWS = """# Review queue

- [ ] R1 Rule candidate: fix a rule
  - Task: M0-T2
  - Registered: 2026-10-31
  - Provisional decision: Keep the rule as it is
  - Alternatives: Fix the related rule
  - Why deferred: A person must approve a rule change
  - Basis: M0-T2
- [x] R2 Which way to go
  - Task: M1-T2
  - Registered: 2026-10-31
  - Stopped: two ways are possible
  - Review: 2026-11-01 Decision
  - Decision: the first way
- [x] R3 Rule candidate: change a rule
  - Task: M0-T2
  - Registered: 2026-10-31
  - Provisional decision: Keep the rule as it is
  - Review: 2026-11-01 Changed, M1-T1
"""


class _EnglishProject(RepoTestCase):

    def setUp(self) -> None:
        super().setUp()
        self.write(CONFIG_FILE, _SETTINGS)
        self.write("knowledge/prospective/Roadmap.md", _ROADMAP)
        self.write("knowledge/prospective/Issue.md", _ISSUE)
        self.write("knowledge/episodic/Ongoing.md", _ONGOING)
        self.write("knowledge/episodic/Done.md", _DONE)
        self.write("knowledge/episodic/Events-M0.md", _EVENTS)
        self.project = load_project(self.root)

    def run_task(self, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main([*args, "--root", str(self.root), "--date", "2026-11-01"])
        return code, output.getvalue()

    def run_command(self, group: str, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = command_main(group, [*args, "--root", str(self.root), "--date", "2026-11-01"])
        return code, output.getvalue()

    def read(self, relative: str) -> str:
        return (self.root / relative).read_text(encoding="utf-8")

    def problems(self) -> list[str]:
        return [problem.message for problem in collect_problems(load_project(self.root))]


class EnglishRecordsTest(_EnglishProject):
    """@doc: knowledge/semantic/design/Language.md#4-낱말-표"""

    def test_the_settings_make_english_current(self) -> None:
        self.assertEqual(lang.current(), "en")
        self.assertEqual(self.problems(), [])

    def test_task_start_log_and_done(self) -> None:
        code, output = self.run_task("start", "M1-T1", "--plan", "Do one thing.")
        self.assertEqual(code, 0, output)
        ongoing = self.read("knowledge/episodic/Ongoing.md")
        self.assertIn("## M1-T1 To do\n\n- Started: 2026-11-01\n- Basis documents: None\n- References: None\n- Related issues: None\n", ongoing)
        self.assertIn("### Plan\n- Do one thing.\n\n### Progress\n- 2026-11-01: Started the task.\n", ongoing)
        self.assertEqual(self.run_task("log", "M1-T1", "Halfway.")[0], 0)
        self.assertEqual(self.run_task("decide", "M1-T1", "Use plan A", "--event", "E1")[0], 0)
        self.assertEqual(self.run_task("files", "M1-T1", "src/a.py")[0], 0)
        ongoing = self.read("knowledge/episodic/Ongoing.md")
        self.assertIn("### Decisions\n- Use plan A (User decision, E1)\n", ongoing)
        self.assertIn("### Changed files\n- `src/a.py`\n", ongoing)
        code, output = self.run_task("done", "M1-T1", "--result", "It works.", "--facts", "Nothing to add.", "--canon", "Nothing to merge.", "--verify", "Passed")
        self.assertEqual(code, 0, output)
        done = self.read("knowledge/episodic/Done.md")
        self.assertIn("## M1-T1 To do\n\n- Started: 2026-11-01\n- Finished: 2026-11-01\n", done)
        self.assertIn("- 2026-11-01: Finishing step, `facts`: Nothing to add.\n- 2026-11-01: Finishing step, merge into the source documents: Nothing to merge.\n", done)
        self.assertIn("### Result\n- It works.\n\n### Verification\n- Passed\n", done)
        self.assertNotRegex(done, _HANGUL_RE)
        self.assertIn("- [x] M1-T1 To do", self.read("knowledge/prospective/Roadmap.md"))
        self.assertEqual(self.problems(), [])

    def test_a_decision_must_name_an_event_that_exists(self) -> None:
        self.assertEqual(self.run_task("decide", "M0-T2", "Use plan B", "--event", "E9")[0], 1)
        self.write("knowledge/episodic/Ongoing.md", _ONGOING.replace("- Not yet", "- Use plan B (User decision)"))
        self.assertEqual(len(self.problems()), 1)

    def test_closing_a_milestone_archives_its_records(self) -> None:
        code, output = self.run_task("done", "M0-T2", "--result", "It works.", "--facts", "Nothing to add.", "--canon", "Nothing to merge.", "--verify", "Passed")
        self.assertEqual(code, 0, output)
        archive = self.read("knowledge/episodic/Done-M0.md")
        self.assertTrue(archive.startswith("# Done archive M0 Base\n\nThis document keeps the done records of the closed milestone M0."))
        self.assertIn("### Decisions\n- None\n\n### Changed files\n- None\n", archive)
        self.assertIn("finished work. Archives: [M0 Base](Done-M0.md). The full list of documents", self.read("knowledge/episodic/Done.md"))
        self.assertEqual(self.problems(), [])

    def test_cancel_marks_the_line_and_the_result(self) -> None:
        code, output = self.run_task("cancel", "M1-T2", "--reason", "Not needed.")
        self.assertEqual(code, 0, output)
        self.assertIn("- [x] M1-T2 Other (Cancelled)", self.read("knowledge/prospective/Roadmap.md"))
        done = self.read("knowledge/episodic/Done.md")
        self.assertIn("### Result\n- Cancelled: Not needed.\n\n### Verification\n- Cancelled, so not verified.\n", done)
        self.assertEqual(self.problems(), [])

    def test_issue_add_and_done(self) -> None:
        code, output = self.run_command("issue", "add", "A small fix", "--light", "Fixed a typo.")
        self.assertEqual(code, 0, output)
        self.assertEqual(self.run_command("issue", "add", "Belongs to a task", "--link", "M0-T2")[0], 0)
        issues = self.read("knowledge/prospective/Issue.md")
        self.assertNotIn("No issues registered.", issues)
        self.assertIn("- [ ] I1 A small fix\n  - Registered: 2026-11-01\n  - Light: Fixed a typo.\n", issues)
        self.assertIn("- [~] I2 Belongs to a task\n  - Registered: 2026-11-01\n  - Linked task: M0-T2\n", issues)
        self.assertEqual(self.run_command("issue", "done", "I1")[0], 0)
        self.assertIn("- [x] I1 A small fix\n  - Registered: 2026-11-01\n  - Light: Fixed a typo.\n  - Finished: 2026-11-01\n", self.read("knowledge/prospective/Issue.md"))
        items = parse_issues(self.root / "knowledge/prospective/Issue.md")[0]
        self.assertEqual([(item.id, item.light, item.link, item.finished) for item in items], [("I1", "Fixed a typo.", None, "2026-11-01"), ("I2", None, "M0-T2", None)])
        self.assertEqual(self.problems(), [])

    def test_event_add_takes_kinds_in_any_letter_case(self) -> None:
        code, output = self.run_command("event", "add", "user REQUEST", "Add a login page", "--task", "M0-T2")
        self.assertEqual(code, 0, output)
        code, output = self.run_command("event", "add", "rejected", "The report lacks a basis", "--task", "M0-T2", "--by", "Lead", "--to", "api", "--criterion", "no basis", "--fix", "Add a test")
        self.assertEqual(code, 0, output)
        events = self.read("knowledge/episodic/Events-M0.md")
        self.assertIn("- E2 User request: Add a login page\n  - Date: 2026-11-01\n  - Task: M0-T2\n  - Parties: User → Lead\n", events)
        self.assertIn("- E3 Rejected: The report lacks a basis\n  - Date: 2026-11-01\n  - Task: M0-T2\n  - Parties: Lead → api\n  - Reject reason: No basis\n  - To fix: Add a test\n", events)
        self.assertEqual(self.problems(), [])
        self.assertEqual(self.run_command("event", "add", "사용자 결정", "Korean kind", "--task", "M0-T2")[0], 1)
        self.assertEqual(self.run_command("event", "add", "Rejected", "No reason", "--task", "M0-T2", "--by", "Lead", "--to", "api", "--criterion", "Bad", "--fix", "x")[0], 1)

    def test_first_event_of_a_milestone_makes_the_record_and_its_index_row(self) -> None:
        (self.root / "knowledge/episodic/Events-M0.md").unlink()
        self.write("knowledge/index.md", _INDEX)
        code, output = self.run_command("event", "add", "Report", "The work is done", "--task", "M0-T2", "--by", "api", "--to", "Lead")
        self.assertEqual(code, 0, output)
        events = self.read("knowledge/episodic/Events-M0.md")
        self.assertTrue(events.startswith("# Event record M0 Base\n\nThis document records the events between the user and the agents while milestone M0 is in progress."))
        self.assertIn("[document index](../index.md)", events)
        self.assertNotRegex(events, _HANGUL_RE)
        self.assertTrue(self.read("knowledge/index.md").endswith("| [Event record M0](episodic/Events-M0.md) | Events while M0 Base was in progress |\n"))

    def test_wrong_events_are_reported(self) -> None:
        self.write("knowledge/episodic/Events-M0.md", _EVENTS + "- E2 Rejected: No fields\n  - Date: 2026-11-01\n  - Task: M0-T2\n  - Parties: Lead → api\n- E3 Refused: Unknown kind\n  - 날짜: 2026-11-01\n  - Task: M0-T2\n  - Parties: Lead → api\n")
        found = self.problems()
        self.assertEqual([problem.split(":")[0] for problem in found], ["E2", "E2", "E3", "E3"])
        self.assertIn("Refused (one of User request, User decision, Assigned, Report, Accepted, Rejected, Raised to user, Told user)", found[2])
        self.assertIn("'Date'", found[3])

    def test_fact_add_and_replace(self) -> None:
        code, output = self.run_command("fact", "add", "decision", "Use plan A", "--basis", "E1")
        self.assertEqual(code, 0, output)
        facts = self.read("knowledge/semantic/Facts.md")
        self.assertTrue(facts.startswith("# Facts list\n\nThis document collects"))
        self.assertIn("(../procedural/TaskRule.md#415-facts-list)", facts)
        self.assertIn("- S1 Decision: Use plan A\n  - Registered: 2026-11-01\n  - Basis: E1\n  - State: Valid\n", facts)
        code, output = self.run_command("fact", "replace", "S1", "Preference", "Use plan B", "--basis", "E1")
        self.assertEqual(code, 0, output)
        facts = self.read("knowledge/semantic/Facts.md")
        self.assertIn("  - State: Replaced, S2\n- S2 Preference: Use plan B\n", facts)
        self.assertNotRegex(facts, _HANGUL_RE)
        self.assertEqual(self.problems(), [])
        self.assertEqual(self.run_command("fact", "replace", "S1", "Fact", "Again", "--basis", "E1")[0], 1)
        self.assertEqual(self.run_command("fact", "add", "Preference", "No event", "--basis", "M0-T2")[0], 1)
        self.write("knowledge/semantic/Facts.md", facts.replace("State: Replaced, S2", "State: Gone"))
        self.assertEqual(len(self.problems()), 1)

    def test_review_queue_items(self) -> None:
        self.write("knowledge/prospective/ReviewQueue.md", _REVIEWS)
        self.assertEqual(self.problems(), [])
        self.assertEqual(approved_candidates(self.project, "M1-T1: change a rule\n\nRule candidate: R3, R1\n"), (["R3"], [approved_candidates(self.project, "x\n\nRule candidate: R1\n")[1][0]]))
        self.assertIsNone(candidate_re().search("규칙 후보: R3"))
        self.write("knowledge/prospective/ReviewQueue.md", _REVIEWS.replace("Review: 2026-11-01 Decision", "Review: 2026-11-01 Approved").replace("  - Registered: 2026-10-31\n  - Provisional", "  - Provisional", 1))
        self.assertEqual(len(self.problems()), 2)
        self.write("knowledge/prospective/ReviewQueue.md", _REVIEWS.replace("- [x] R2", "- [ ] R2").replace("  - Review: 2026-11-01 Decision\n  - Decision: the first way\n", "").replace("- [ ] M1-T2", "- [~] M1-T2"))
        self.assertEqual(self.problems(), [])
        self.write("knowledge/prospective/Roadmap.md", _ROADMAP.replace("- [ ] M1-T2", "- [~] M1-T2"))
        self.assertTrue(any("R2" in problem for problem in self.problems()))

    def test_rule_candidates_go_to_the_review_queue_once(self) -> None:
        rejected = "- E{n} Rejected: No basis again\n  - Date: 2026-11-01\n  - Task: M0-T2\n  - Parties: Lead → api\n  - Reject reason: No basis\n  - To fix: Add a test\n"
        self.write("knowledge/episodic/Events-M0.md", _EVENTS + rejected.format(n=2) + rejected.format(n=3))
        for expected in ("R1: knowledge/prospective/ReviewQueue.md", ""):
            output = io.StringIO()
            with redirect_stdout(output):
                code = rules_main(["candidates", "--add", "--root", str(self.root), "--date", "2026-11-01"])
            self.assertEqual(code, 0, output.getvalue())
            self.assertIn(expected, output.getvalue())
        queue = self.read("knowledge/prospective/ReviewQueue.md")
        self.assertTrue(queue.startswith("# Review queue\n\nThis document records the decisions whose review by the user was deferred."))
        self.assertIn(
            "- [ ] R1 Rule candidate: Same reject reason again: No basis\n  - Task: M0-T2\n  - Registered: 2026-11-01\n"
            "  - Provisional decision: Keep the rule as it is\n  - Alternatives: Fix the related rule\n"
            "  - Why deferred: A person must approve a rule change\n  - Basis: Rejected M0-T2 No basis 2 times, E2, E3\n",
            queue,
        )
        self.assertEqual(queue.count("- [ ] R"), 1)
        self.assertNotRegex(queue, _HANGUL_RE)
        self.assertEqual(self.problems(), [])

    def test_a_rule_bypassed_once_is_one_time_and_is_added_once(self) -> None:
        self.write("knowledge/procedural/CommitRule.md", "# Commit rules\n\n## 3. Message format\n\nThe format.\n")
        self.write("knowledge/episodic/Events-M0.md", _EVENTS + "  - Rule: CommitRule#3\n")
        self.assertEqual(
            [(item.kind, item.key, item.count) for item in feedback_candidates(self.project)], [("Rule", "CommitRule#3", 1)]
        )
        output = io.StringIO()
        # The fixture is not a git repository, so it has no place for drafts.
        with redirect_stdout(output), mock.patch("projinit.feedback.list_drafts", return_value=[]):
            self.assertEqual(feedback_main(["--root", str(self.root), "list"]), 0)
        self.assertIn("Draft candidate: Rule 'CommitRule#3' 1 time\n", output.getvalue())
        for _ in range(2):
            with redirect_stdout(io.StringIO()):
                self.assertEqual(rules_main(["candidates", "--add", "--root", str(self.root), "--date", "2026-11-01"]), 0)
            queue = self.read("knowledge/prospective/ReviewQueue.md")
            self.assertIn("  - Basis: Bypassed CommitRule#3 1 time, E1\n", queue)
            self.assertEqual(queue.count("- [ ] R"), 1)
        # An item an older version wrote with "1 times" still counts as the same candidate.
        self.write("knowledge/prospective/ReviewQueue.md", queue.replace("1 time,", "1 times,"))
        self.assertEqual(add_candidates(self.project, rule_candidates(self.project), "2026-11-02").files, {})

    def test_autonomous_run_log(self) -> None:
        code, output = self.run_command("run", "start", "M1-T1", "M1")
        self.assertEqual(code, 0, output)
        path = "knowledge/episodic/AutonomousRunLog.md"
        log = self.read(path)
        self.assertTrue(log.startswith("# Autonomous run log\n\nThis document records the scope and state of a run"))
        self.assertIn("## Current run\n\n- Scope: M1-T1 ~ M1\n- Started: 2026-11-01\n- State: Running\n\n## Past runs\n", log)
        self.assertEqual(run_progress(self.project).left, ("M1-T1", "M1-T2"))
        self.assertEqual(self.run_command("run", "stop", "--reason", "Need a decision")[0], 0)
        self.assertIn("- State: Stopped\n- Stop reason: Need a decision\n", self.read(path))
        self.assertIsNone(run_progress(self.project))
        self.assertEqual(self.problems(), [])
        self.assertEqual(self.run_command("run", "stop", "--reason", "Again")[0], 1)
        self.assertEqual(self.run_command("run", "resume")[0], 0)
        self.assertEqual(parse_run_log(self.root / path)[0].fields, {"Scope": "M1-T1 ~ M1", "Started": "2026-11-01", "State": "Running"})
        self.assertEqual(self.run_command("run", "end", "--note", "All done.")[0], 0)
        log = self.read(path)
        self.assertIn("## Current run\n\nNone\n\n## Past runs\n\n- 2026-11-01 ~ 2026-11-01, M1-T1 ~ M1: Finished. All done.\n", log)
        self.assertNotRegex(log, _HANGUL_RE)
        self.assertEqual(self.problems(), [])
        self.write(path, log.replace("None\n", "- Scope: M1-T1 ~ M1\n- Started: 2026-11-01\n- State: Paused\n"))
        self.assertEqual(len(self.problems()), 1)

    def test_roadmap_fields(self) -> None:
        task = parse_roadmap(self.root / "knowledge/prospective/Roadmap.md")[0][-1]
        self.assertEqual((task.depends_on, task.write_scope, task.done_criteria), (("M1-T1",), ("src/**",), ("true",)))
        self.assertEqual(self.run_task("start", "M1-T2")[0], 1)

    def test_wrong_records_are_reported(self) -> None:
        self.write("knowledge/episodic/Ongoing.md", _ONGOING.replace("- Started:", "- 시작일:").replace("### Plan", "### 계획"))
        found = self.problems()
        self.assertEqual(len(found), 2)
        self.assertIn("'Started'", found[0])
        self.assertIn("'Plan'", found[1])
        self.write("knowledge/episodic/Ongoing.md", "# Ongoing\n\n없음\n")
        self.assertGreaterEqual(len(self.problems()), 2)
        self.write("knowledge/episodic/Ongoing.md", _ONGOING)
        self.write("knowledge/episodic/Done.md", _DONE.replace("### Verification\n- Passed\n", ""))
        self.assertEqual(len(self.problems()), 1)


class EnglishMarksTest(_EnglishProject):
    """@doc: knowledge/semantic/design/Language.md#4-낱말-표"""

    def test_commit_subject(self) -> None:
        statuses = {"M1-T1": "~", "M0-T1": "x"}
        self.assertEqual(parse_subject("M1-T1(in progress): Add the page"), (["M1-T1"], True, "Add the page"))
        self.assertEqual(check_message("M1-T1(in progress): Add the page", statuses, True), [])
        self.assertEqual(check_message("M0-T1: Add the page", statuses, True), [])
        self.assertIsNone(parse_subject("M1-T1(진행 중): Add the page"))
        self.assertEqual(len(check_message("M1-T1(진행 중): Add the page", statuses, True)), 1)
        self.assertEqual(len(check_message("M1-T1(in progress): Add the page", statuses, True, is_pr_title=True)), 1)

    def test_protect_mark_and_optional_link(self) -> None:
        text = "# Rule\n\n## 1. Kept\n\n<!-- projinit: protected -->\n\nKeep this.\n\n## 2. Free\n\n<!-- projinit: 보호 -->\n\nChange this.\n"
        self.assertEqual(list(protected_sections(text)), ["## 1. Kept"])
        links = extract_links(Path("a.md"), '[Queue](ReviewQueue.md "optional") and [Facts](Facts.md "선택")')
        self.assertEqual([link.optional for link in links], [True, False])

    def test_pointer_check_line(self) -> None:
        self.assertTrue(_confirmed(["- Pointer check: D.md → a.py#run: still right"], "D.md → a.py#run:"))
        self.assertFalse(_confirmed(["- 포인터 확인: D.md → a.py#run: still right"], "D.md → a.py#run:"))

    def test_blackboard_report_and_evaluation(self) -> None:
        board = self.write("knowledge/episodic/Board.md", _BOARD)
        assignments, problems = parse_board(board)
        self.assertEqual(problems, [])
        self.assertEqual(assignments[0].fields, {"Goal": "a", "Scope": "b", "Done when": "c", "Notes": "d", "Evaluation": "light"})
        self.assertEqual(check_board(board, assignments, {"M1-T1"}, {"api"}), [])
        self.assertEqual(self.problems(), [])
        self.write("src/api/a.py", "x = 1\n")
        role = self.project.config.team.roles[0]
        self.assertEqual(check_worker_report(self.project, role, _REPORT), [])
        self.assertEqual(len(check_worker_report(self.project, role, _REPORT.replace("Result: Done", "Result: 완료").replace("- Basis: design 2\n", ""))), 2)
        self.assertEqual(len(check_worker_report(self.project, role, _REPORT.replace("## Report", "## 보고"))), 1)
        self.assertEqual(len(check_worker_report(self.project, role, _REPORT.replace("`python -m unittest` passed", "None"))), 1)
        self.assertEqual(check_evaluation(self.project, _EVALUATION), [])
        self.assertEqual(check_evaluation(self.project, _EVALUATION.replace("Reject\n", "Accept\n").replace("- Reject reason: No basis\n- To fix: Add a test\n", "- Reject reason: None\n- To fix: None\n")), [])
        self.assertEqual(len(check_evaluation(self.project, _EVALUATION.replace("No basis", "근거 없음").replace("Add a test", "None"))), 2)
        self.write("knowledge/episodic/Board.md", _BOARD.replace("## Assignments", "## 맡긴 일").replace("- Goal: a\n", ""))
        self.assertEqual(len(parse_board(board)[1]), 1)
        self.write("knowledge/episodic/Board.md", _BOARD.replace("- Goal: a\n", "").replace("light", "간단"))
        self.assertEqual(len(parse_board(board)[1]), 2)

    def test_fragment_and_feedback_draft(self) -> None:
        fragment = Fragment("M1-T1", "Running", ("## M1-T1 To do", "", "- Started: 2026-11-01", "", "### Plan", "- Not yet"))
        text = render_fragment(fragment)
        self.assertTrue(text.startswith("# M1-T1 task record fragment\n\nThis document is the record of one task done in a worktree."))
        self.assertIn("## M1-T1 To do\n\n- State: Running\n- Started: 2026-11-01\n", text)
        path = self.root / "knowledge/episodic/tasks/M1-T1.md"
        self.assertEqual(parse_fragment(path, text), (fragment, []))
        self.assertIsNone(parse_fragment(path, text.replace("State: Running", "상태: 진행"))[0])
        draft = Draft("F1", self.root / "F1.md", "Draft", "check-fail", "check_docs: broken link", 3, {"title": "Broken link", "symptom": "It fails."})
        write_draft(draft)
        written = self.read("F1.md")
        self.assertTrue(written.startswith("# F1 feedback draft\n\nChange this file only with the projinit feedback command."))
        self.assertIn("- State: Draft\n- Kind: check-fail\n- Key: check_docs: broken link\n- Count: 3\n", written)
        read = read_draft(self.root / "F1.md")
        self.assertEqual((read.state, read.kind, read.key, read.count, read.open, read.title), ("Draft", "check-fail", "check_docs: broken link", 3, True, "[Feedback] Broken link"))
        self.assertTrue(issue_body(read).startswith("### ProjInit version\n\n_No response_\n\n### Symptom\n\nIt fails.\n\n### Reproduction\n"))

    def test_upgrade_questions_and_orca_files(self) -> None:
        table = lang.words()
        question = Question("knowledge/procedural/TaskRule.md", table.question_conflict, table.question_conflict_text)
        add_questions(self.root, [question, Question(".githooks/pre-commit", table.question_fixed_changed, table.question_fixed_changed_text)])
        text = self.read(QUESTIONS_DOC)
        self.assertTrue(text.startswith("# Upgrade questions\n\nA ProjInit upgrade asks these"))
        self.assertIn("- `knowledge/procedural/TaskRule.md`: Conflict. The user's change and the new template collide.", text)
        self.assertNotRegex(text, _HANGUL_RE)
        self.assertEqual([found for _, found in read_questions(self.root)][0], question)
        merged, conflict = merge_texts("one\n", "base\n", "two\n", "a.md")
        self.assertTrue(conflict)
        self.assertIn("<<<<<<< project\n", merged)
        self.assertIn(">>>>>>> new template\n", merged)
        self.assertNotRegex(orca_yaml("projinit") + worktree_include(), _HANGUL_RE)
        self.assertTrue(worktree_include().endswith("# Example: .env\n"))

    def test_hook_status_message(self) -> None:
        stop = agent_hooks("claude", "projinit")["Stop"][0]["hooks"][0]
        self.assertEqual(stop["statusMessage"], "Running verification checks")
        with lang.using("ko"):
            self.assertEqual(agent_hooks("claude", "projinit")["Stop"][0]["hooks"][0]["statusMessage"], "검증 검사 실행 중")
