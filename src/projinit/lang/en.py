"""The English word table and the English messages by their Korean keys.

@doc: knowledge/semantic/design/Language.md#9-구현
"""

from projinit.lang.table import Words

# @doc: knowledge/semantic/design/Language.md#97-낱말-표
WORDS = Words(
    section_plan="Plan",
    section_progress="Progress",
    section_decisions="Decisions",
    section_files="Changed files",
    section_result="Result",
    section_verification="Verification",
    field_started="Started",
    field_finished="Finished",
    field_basis_docs="Basis documents",
    field_references="References",
    field_related_issues="Related issues",
    field_depends="Depends on",
    field_write_scope="Write scope",
    field_done_when="Done when",
    field_registered="Registered",
    field_light="Light",
    field_linked_task="Linked task",
    cancelled="Cancelled",
    none="None",
    not_yet="Not yet",
    no_issues="No issues registered.",
    in_progress_mark="(in progress)",
    rule_candidate="Rule candidate",
    protect_mark="<!-- projinit: protected -->",
    pointer_check="- Pointer check: ",
    optional_title="optional",
    kind_user_request="User request",
    kind_user_decision="User decision",
    kind_assigned="Assigned",
    kind_report="Report",
    kind_accepted="Accepted",
    kind_rejected="Rejected",
    kind_raised="Raised to user",
    kind_told="Told user",
    field_date="Date",
    field_task="Task",
    field_parties="Parties",
    field_basis="Basis",
    field_rule="Rule",
    field_reject_reason="Reject reason",
    field_to_fix="To fix",
    actor_user="User",
    actor_lead="Lead",
    reject_report_conflict="Report conflict",
    reject_too_specific="Too specific",
    reject_too_broad="Too broad",
    reject_decision_conflict="Decision conflict",
    reject_no_basis="No basis",
    reject_unmet="Done-when unmet",
    decision="Decision",
    kind_fact="Fact",
    kind_preference="Preference",
    field_state="State",
    valid="Valid",
    replaced="Replaced",
    field_provisional="Provisional decision",
    field_alternatives="Alternatives",
    field_why_deferred="Why deferred",
    stopped="Stopped",
    field_review="Review",
    review_approved="Approved",
    review_changed="Changed",
    section_current_run="Current run",
    section_past_runs="Past runs",
    field_scope="Scope",
    running="Running",
    field_stop_reason="Stop reason",
    run_finished="Finished",
    section_assignments="Assignments",
    section_shared="Shared summary",
    field_goal="Goal",
    field_notes="Notes",
    evaluation="Evaluation",
    review_light="light",
    section_report="Report",
    field_result="Result",
    field_changed="Changed files",
    field_checks="Checks",
    field_blockers="Blockers",
    done="Done",
    blocked="Blocked",
    field_worker="Worker",
    field_verdict="Verdict",
    field_checked="Checked",
    field_raise="Decisions to raise",
    verdict_accept="Accept",
    verdict_reject="Reject",
    field_auto_reject="Auto reject",
    log_started="Started the task.",
    log_facts_start="Finishing step",
    log_facts_text="Finishing step, `facts`: {facts}",
    log_canon_text="Finishing step, merge into the source documents: {canon}",
    log_cancelled_text="Cancelled. {reason}",
    result_review_text="Document sections to read again: {sections}",
    more_text="… and {count} more",
    verify_check="`projinit check` passed.",
    verify_criterion_text="Done-when {command} passed.",
    verify_cancelled="Cancelled, so not verified.",
    rules_reject_key="Rejected {work} {criterion}",
    rules_bypass_key="Bypassed {rule}",
    rules_unused_key="Unused {rule}",
    rules_times_text="{key} {times} times",
    rules_times_events_text="{key} {times} times, {events}",
    rules_recent_text="{key} in the last three milestones",
    rules_kept="Keep the rule as it is",
    rules_why="A person must approve a rule change",
    rules_delete_text="Delete section {rule}",
    rules_add="Add a rule",
    rules_fix_text="Fix section {rule}",
    rules_fix_any="Fix the related rule",
    rules_upgrade_fix_text="Common file fixed again after an upgrade `{key}`",
    rules_stop_limit="Autonomous run repeat limit",
    rules_auto_reject_text="Auto reject `{key}`",
    rules_repeat_text="Same reject reason again: {criterion}",
    kind_rule="Rule",
    feedback_title_prefix="[Feedback] ",
    feedback_version="ProjInit version",
    feedback_symptom="Symptom",
    feedback_reproduce="Reproduction",
    feedback_expected="Expected behavior",
    feedback_proposal="Proposal",
    feedback_draft="Draft",
    feedback_sent="Sent",
    feedback_link="Link",
    feedback_discarded="Discarded",
    field_kind="Kind",
    field_key="Key",
    field_count="Count",
    feedback_draft_title="# {id} feedback draft",
    feedback_draft_intro="Change this file only with the projinit feedback command. The header lines are not sent.",
    feedback_evidence_text="Signal: {kind} '{key}' {count} times\nFirst problem sentence: {detail}",
    question_conflict="Conflict",
    question_fixed_changed="Changed fixed file",
    question_retired_changed="Changed retired file",
    question_unknown="Unknown origin",
    question_conflict_text=(
        "The user's change and the new template collide. Show the conflict and choose one: keep the user's change, "
        "replace it with the new template, merge the two"
    ),
    question_fixed_changed_text=(
        "This is a fixed file, so it must equal the new template. Choose one: drop the user's change and take the new template, "
        "move the change elsewhere (another workflow, check.commands) and then take it"
    ),
    question_retired_changed_text=(
        "The settings no longer include this file, but the user changed it. Choose one: delete it, keep it as a project file"
    ),
    question_unknown_text=(
        "It is not known whether ProjInit wrote this. Choose one: keep the file as it is, replace it with the new template, merge the two"
    ),
    questions_title="# Upgrade questions",
    questions_intro=(
        "A ProjInit upgrade asks these before it changes or deletes something the user changed. "
        "Ask the user each question, write the answer in the event record as a `User decision`, change the file as answered, "
        "then delete the line of that question. The new template is at `.projinit/base/<path>`. "
        "The checks fail while a question is left."
    ),
    merge_label_project="project",
    merge_label_base="base",
    merge_label_new="new template",
    help_values_heading="## Current values",
    help_settings_heading="## Settings",
    hook_stop_status="Running verification checks",
    agent_mark="<!-- projinit makes this from [team] in projinit.toml. Do not edit it by hand; change it with projinit team. -->",
    agent_evaluator_text=(
        "The evaluator of a lead and worker team. Reviews a worker's report that the lead hands over against "
        "the reject reasons and gives an Accept or Reject verdict."
    ),
    agent_worker_text=(
        "A worker slot of a lead and worker team. Does the work assigned on the blackboard, within the scope of "
        "the role the lead gave this slot in the team spec."
    ),
    orca_include_text=(
        "# The ignored files to copy into a new worktree. Orca reads this file in the main working tree.\n"
        "# Write one path per line, relative to the repository root. Only files or folders that git ignores are copied.\n"
        "# Globs (*, ?) and exclusions (!) do not work, and a comment cannot follow a path.\n"
        "# Example: .env\n"
    ),
    orca_yaml_text="# Orca reads these settings when it makes and removes a worktree. Format: https://orca.dev/docs/model/orca-yaml",
    doc_intro_start="This document",
    doc_list_start=" The full list of documents",
    archive_links_text=" Archives: {link}.",
    archive_title="# Done archive M{milestone} {name}",
    archive_intro=(
        "This document keeps the done records of the closed milestone M{milestone}. The record format follows the "
        "[task management rules](../procedural/TaskRule.md#5-record-format), and the records of milestones that are "
        "still open are in [Done](Done.md)."
    ),
    events_title="# Event record M{milestone} {name}",
    events_intro=(
        "This document records the events between the user and the agents while milestone M{milestone} is in progress. "
        "The format follows the [task management rules](../procedural/TaskRule.md#610-event-records), and lines are only added. "
        "The full list of documents is in the [document index]({index})."
    ),
    events_index_row="| [Event record M{milestone}]({link}) | Events while M{milestone} {name} was in progress |",
    events_index_start="| Event record (",
    facts_title="# Facts list",
    facts_intro=(
        "This document collects the facts, decisions and preferences that hold now and will be used again after a task, "
        "as `S<n>` items. When to add what and how to change it follows the [task management rules]({rule}#415-facts-list), "
        "and the format follows [section 6.11]({rule}#611-facts-list). The rule and design documents stay the source of truth. "
        "The full list of documents is in the [document index]({index})."
    ),
    run_log_title="# Autonomous run log",
    run_log_intro=(
        "This document records the scope and state of a run that covers more than one task. The format is in the "
        "[task management rules]({rule}#69-autonomous-run-log). The full list of documents is in the [document index]({index})."
    ),
    review_title="# Review queue",
    review_intro=(
        "This document records the decisions whose review by the user was deferred. The format follows the "
        "[task management rules]({rule}#68-review-queue), and items are never deleted. "
        "The full list of documents is in the [document index]({index})."
    ),
    fragment_title="# {id} task record fragment",
    fragment_intro=(
        "This document is the record of one task done in a worktree. After the merge a record command folds it into "
        "the ongoing and done records and removes it. The full list of documents is in the [document index](../../index.md)."
    ),
)
# @doc: knowledge/semantic/design/Language.md#9-구현
MESSAGES: dict[str, str] = {}
