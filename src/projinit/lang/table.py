"""The shape of a word table, which every language fills with the same names.

@doc: knowledge/semantic/design/Language.md#97-낱말-표
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Words:
    """The words the checkers and record commands read and write, by name.

    A name ending in _text, _title, _intro, _row or _key holds a text with {name} places for str.format.

    @doc: knowledge/semantic/design/Language.md#97-낱말-표
    """

    # Sections of a task record.
    section_plan: str
    section_progress: str
    section_decisions: str
    section_files: str
    section_result: str
    section_verification: str
    # Fields of task records, roadmap tasks and issues.
    field_started: str
    field_finished: str
    field_basis_docs: str
    field_references: str
    field_related_issues: str
    field_depends: str
    field_write_scope: str
    field_done_when: str
    field_registered: str
    field_light: str
    field_linked_task: str
    cancelled: str
    # Placeholders.
    none: str
    not_yet: str
    no_issues: str
    # Commit messages and marks.
    in_progress_mark: str
    rule_candidate: str
    protect_mark: str
    pointer_check: str
    optional_title: str
    # Events.
    kind_user_request: str
    kind_user_decision: str
    kind_assigned: str
    kind_report: str
    kind_accepted: str
    kind_rejected: str
    kind_raised: str
    kind_told: str
    field_date: str
    field_task: str
    field_parties: str
    field_basis: str
    field_rule: str
    field_reject_reason: str
    field_to_fix: str
    actor_user: str
    actor_lead: str
    reject_unmet: str
    reject_defect: str
    reject_out_of_scope: str
    reject_decision_conflict: str
    reject_no_basis: str
    reject_report_conflict: str
    reject_too_specific: str
    reject_too_broad: str
    # The facts list.
    decision: str
    kind_fact: str
    kind_preference: str
    field_state: str
    valid: str
    replaced: str
    # The review queue.
    field_provisional: str
    field_alternatives: str
    field_why_deferred: str
    stopped: str
    field_review: str
    review_approved: str
    review_changed: str
    # The autonomous run log.
    section_current_run: str
    section_past_runs: str
    field_scope: str
    running: str
    field_stop_reason: str
    run_finished: str
    # The blackboard.
    section_assignments: str
    section_shared: str
    field_goal: str
    field_notes: str
    evaluation: str
    review_light: str
    # Worker reports and evaluations.
    section_report: str
    field_result: str
    field_changed: str
    field_checks: str
    field_blockers: str
    done: str
    blocked: str
    field_worker: str
    field_verdict: str
    field_checked: str
    field_raise: str
    verdict_accept: str
    verdict_reject: str
    field_auto_reject: str
    # What the record commands write into a task record.
    log_started: str
    log_facts_start: str
    log_facts_text: str
    log_canon_text: str
    log_cancelled_text: str
    result_review_text: str
    more_text: str
    verify_check: str
    verify_criterion_text: str
    verify_cancelled: str
    # Rule candidates in the review queue; a _key is what the basis field of a candidate starts with.
    rules_reject_key: str
    rules_bypass_key: str
    rules_unused_key: str
    rules_times_text: str
    rules_times_events_text: str
    rules_recent_text: str
    rules_kept: str
    rules_why: str
    rules_delete_text: str
    rules_add: str
    rules_fix_text: str
    rules_fix_any: str
    rules_upgrade_fix_text: str
    rules_stop_limit: str
    rules_auto_reject_text: str
    rules_repeat_text: str
    # Improvement reports.
    kind_rule: str
    feedback_title_prefix: str
    feedback_version: str
    feedback_symptom: str
    feedback_reproduce: str
    feedback_expected: str
    feedback_proposal: str
    feedback_draft: str
    feedback_sent: str
    feedback_link: str
    feedback_discarded: str
    field_kind: str
    field_key: str
    field_count: str
    feedback_draft_title: str
    feedback_draft_intro: str
    feedback_evidence_text: str
    # Upgrade questions.
    question_conflict: str
    question_fixed_changed: str
    question_retired_changed: str
    question_unknown: str
    question_conflict_text: str
    question_fixed_changed_text: str
    question_retired_changed_text: str
    question_unknown_text: str
    questions_title: str
    questions_intro: str
    merge_label_project: str
    merge_label_base: str
    merge_label_new: str
    # Help sources, hook settings and role definition files.
    help_values_heading: str
    help_settings_heading: str
    help_section_when: str
    help_section_default: str
    help_section_change: str
    help_section_usage: str
    help_section_more: str
    help_section_checkers: str
    help_command_line: str
    help_say_line: str
    hook_stop_status: str
    skill_shared_call: str
    agent_mark: str
    agent_evaluator_text: str
    agent_worker_text: str
    orca_include_text: str
    orca_yaml_text: str
    # Documents the code writes without a template, and the template lines it looks for.
    doc_intro_start: str
    doc_list_start: str
    archive_links_text: str
    archive_title: str
    archive_intro: str
    events_title: str
    events_intro: str
    events_index_row: str
    events_index_start: str
    facts_title: str
    facts_intro: str
    run_log_title: str
    run_log_intro: str
    review_title: str
    review_intro: str
    fragment_title: str
    fragment_intro: str

    @property
    def record_sections(self) -> tuple[str, ...]:
        """The sections of a task record in record order."""
        return (
            self.section_plan,
            self.section_progress,
            self.section_decisions,
            self.section_files,
            self.section_result,
            self.section_verification,
        )

    @property
    def placeholder_lines(self) -> tuple[str, ...]:
        """The list lines that stand for an empty section of a task record."""
        return (f"- {self.not_yet}", f"- {self.none}")

    @property
    def event_kinds(self) -> tuple[str, ...]:
        """The kinds an event may have."""
        return (
            self.kind_user_request,
            self.kind_user_decision,
            self.kind_assigned,
            self.kind_report,
            self.kind_accepted,
            self.kind_rejected,
            self.kind_raised,
            self.kind_told,
        )

    @property
    def reject_criteria(self) -> tuple[str, ...]:
        """The five active reasons a report may be rejected for."""
        return (
            self.reject_unmet,
            self.reject_defect,
            self.reject_out_of_scope,
            self.reject_decision_conflict,
            self.reject_no_basis,
        )

    @property
    def legacy_reject_criteria(self) -> tuple[str, ...]:
        """Retired reject reasons still accepted when checking past event records."""
        return (
            self.reject_report_conflict,
            self.reject_too_specific,
            self.reject_too_broad,
        )

    @property
    def fact_kinds(self) -> tuple[str, ...]:
        """The kinds an item of the facts list may have."""
        return (self.decision, self.kind_fact, self.kind_preference)

    @property
    def run_states(self) -> tuple[str, ...]:
        """The states the current autonomous run may be in."""
        return (self.running, self.stopped)

    @property
    def fragment_states(self) -> tuple[str, ...]:
        """The states a record fragment may be in."""
        return (self.running, self.done)

    @property
    def feedback_fields(self) -> dict[str, str]:
        """The fields of an improvement report in form order, by field key, with the heading of each."""
        return {
            "version": self.feedback_version,
            "symptom": self.feedback_symptom,
            "reproduce": self.feedback_reproduce,
            "expected": self.feedback_expected,
            "proposal": self.feedback_proposal,
            "evidence": self.field_basis,
        }


# @doc: knowledge/semantic/design/Language.md#97-낱말-표
WORD_GROUPS: dict[str, tuple[str, ...]] = {
    "help sections": (
        "help_section_when",
        "help_section_default",
        "help_section_change",
        "help_section_usage",
        "help_section_more",
        "help_section_checkers",
    ),
    "record sections": (
        "section_plan",
        "section_progress",
        "section_decisions",
        "section_files",
        "section_result",
        "section_verification",
    ),
    "record fields": ("field_started", "field_finished", "field_basis_docs", "field_references", "field_related_issues"),
    "roadmap and issue fields": (
        "field_depends",
        "field_write_scope",
        "field_done_when",
        "field_registered",
        "field_light",
        "field_linked_task",
        "field_finished",
    ),
    "event kinds": (
        "kind_user_request",
        "kind_user_decision",
        "kind_assigned",
        "kind_report",
        "kind_accepted",
        "kind_rejected",
        "kind_raised",
        "kind_told",
    ),
    "event fields": (
        "field_date",
        "field_task",
        "field_parties",
        "field_basis",
        "field_rule",
        "field_reject_reason",
        "field_to_fix",
    ),
    "reject criteria": (
        "reject_unmet",
        "reject_defect",
        "reject_out_of_scope",
        "reject_decision_conflict",
        "reject_no_basis",
        "reject_report_conflict",
        "reject_too_specific",
        "reject_too_broad",
    ),
    "fact kinds": ("decision", "kind_fact", "kind_preference"),
    "fact fields": ("field_registered", "field_basis", "field_state"),
    "review fields": (
        "field_task",
        "field_registered",
        "field_provisional",
        "field_alternatives",
        "field_why_deferred",
        "field_basis",
        "stopped",
        "field_review",
        "decision",
    ),
    "run fields": ("field_scope", "field_started", "field_state", "field_stop_reason"),
    "run sections": ("section_current_run", "section_past_runs"),
    "board sections": ("section_assignments", "section_shared"),
    "board fields": ("field_goal", "field_scope", "field_done_when", "field_notes", "evaluation"),
    "report fields": (
        "field_task",
        "field_result",
        "field_changed",
        "field_checks",
        "field_basis",
        "field_blockers",
        "field_auto_reject",
    ),
    "evaluation fields": (
        "field_task",
        "field_worker",
        "field_verdict",
        "field_reject_reason",
        "field_to_fix",
        "field_checked",
        "field_raise",
    ),
    "feedback draft fields": ("field_state", "field_kind", "field_key", "field_count"),
    "feedback states": ("feedback_draft", "feedback_sent", "feedback_link", "feedback_discarded"),
    "question kinds": ("question_conflict", "question_fixed_changed", "question_retired_changed", "question_unknown"),
}
