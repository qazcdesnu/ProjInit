"""The Korean word table. Korean messages are their own keys, so the message table is empty.

@doc: knowledge/semantic/design/Language.md#9-구현
"""

from projinit.lang.table import Words

# @doc: knowledge/semantic/design/Language.md#97-낱말-표
WORDS = Words(
    section_plan="계획",
    section_progress="진행 기록",
    section_decisions="결정 사항",
    section_files="변경 파일",
    section_result="결과",
    section_verification="검증",
    field_started="시작일",
    field_finished="완료일",
    field_basis_docs="근거 문서",
    field_references="참고 자료",
    field_related_issues="관련 이슈",
    field_depends="의존",
    field_write_scope="쓰기 범위",
    field_done_when="완료 조건",
    field_registered="등록일",
    field_light="경량",
    field_linked_task="연결 작업",
    cancelled="취소",
    none="없음",
    not_yet="아직 없음",
    no_issues="등록된 이슈 없음.",
    in_progress_mark="(진행 중)",
    rule_candidate="규칙 후보",
    protect_mark="<!-- projinit: 보호 -->",
    pointer_check="- 포인터 확인: ",
    optional_title="선택",
    kind_user_request="사용자 요청",
    kind_user_decision="사용자 결정",
    kind_assigned="맡김",
    kind_report="보고",
    kind_accepted="수락",
    kind_rejected="반려",
    kind_raised="사용자에게 올림",
    kind_told="사용자에게 알림",
    field_date="날짜",
    field_task="작업",
    field_parties="주체",
    field_basis="근거",
    field_rule="규칙",
    field_reject_reason="반려 기준",
    field_to_fix="고칠 점",
    actor_user="사용자",
    actor_lead="리드",
    reject_unmet="완료 조건 미달",
    reject_defect="결함",
    reject_out_of_scope="요청 밖",
    reject_decision_conflict="결정 충돌",
    reject_no_basis="근거 없음",
    reject_report_conflict="보고 충돌",
    reject_too_specific="지나치게 구체적",
    reject_too_broad="지나치게 넓음",
    decision="결정",
    kind_fact="사실",
    kind_preference="선호",
    field_state="상태",
    valid="유효",
    replaced="대체됨",
    field_provisional="잠정 결정",
    field_alternatives="다른 선택지",
    field_why_deferred="미룬 이유",
    stopped="멈춤",
    field_review="검토",
    review_approved="승인",
    review_changed="변경",
    section_current_run="지금 실행",
    section_past_runs="지난 실행",
    field_scope="범위",
    running="진행",
    field_stop_reason="멈춘 이유",
    run_finished="마침",
    section_assignments="맡긴 일",
    section_shared="공유 요약",
    field_goal="목표",
    field_notes="참고",
    evaluation="평가",
    review_light="간단",
    section_report="보고",
    field_result="결과",
    field_changed="바꾼 파일",
    field_checks="검사",
    field_blockers="막힌 점",
    done="완료",
    blocked="막힘",
    field_worker="작업자",
    field_verdict="판정",
    field_checked="확인한 것",
    field_raise="올릴 결정",
    verdict_accept="수락 권고",
    verdict_reject="반려 권고",
    field_auto_reject="자동 반려",
    log_started="작업을 시작했다.",
    log_facts_start="완료 절차",
    log_facts_text="완료 절차의 `facts` 절차: {facts}",
    log_canon_text="완료 절차의 정본 병합: {canon}",
    log_cancelled_text="취소했다. {reason}",
    result_review_text="다시 볼 문서 절: {sections}",
    more_text="… 외 {count}개",
    verify_check="`projinit check` 통과.",
    verify_criterion_text="완료 조건 {command} 통과.",
    verify_cancelled="취소해 검증하지 않았다.",
    rules_reject_key="반려 {work} {criterion}",
    rules_bypass_key="우회 {rule}",
    rules_unused_key="쓰임 없음 {rule}",
    rules_times_text="{key} {times}번",
    rules_times_events_text="{key} {times}번, {events}",
    rules_recent_text="{key} 최근 세 마일스톤",
    rules_kept="지금 규칙을 그대로 둔다",
    rules_why="규칙 변경은 사람이 승인해야 한다",
    rules_delete_text="{rule} 절을 지운다",
    rules_add="규칙을 더한다",
    rules_fix_text="{rule} 절을 고친다",
    rules_fix_any="관련 규칙을 고친다",
    rules_upgrade_fix_text="갱신 뒤 다시 고친 공통 파일 `{key}`",
    rules_stop_limit="자율 실행 반복 상한",
    rules_auto_reject_text="자동 반려 `{key}`",
    rules_repeat_text="같은 반려 기준 되풀이: {criterion}",
    kind_rule="규칙",
    feedback_title_prefix="[개선 보고] ",
    feedback_version="ProjInit 버전",
    feedback_symptom="증상",
    feedback_reproduce="재현",
    feedback_expected="기대 동작",
    feedback_proposal="제안",
    feedback_draft="초안",
    feedback_sent="보냄",
    feedback_link="링크",
    feedback_discarded="버림",
    field_kind="종류",
    field_key="열쇠",
    field_count="횟수",
    feedback_draft_title="# {id} 개선 보고 초안",
    feedback_draft_intro="이 파일은 projinit feedback 명령으로만 고친다. 머리 줄은 보내지 않는다.",
    feedback_evidence_text="신호: {kind} '{key}' {count}번\n처음 문제 문장: {detail}",
    question_conflict="충돌",
    question_fixed_changed="고친 고정 파일",
    question_retired_changed="고친 채 빠진 파일",
    question_unknown="출처 모름",
    question_conflict_text="사용자 수정과 새 템플릿이 부딪친다. 충돌 부분을 보이고 고를 것: 사용자 수정 유지, 새 템플릿으로 바꾸기, 둘을 합치기",
    question_fixed_changed_text=(
        "고정 파일이라 새 템플릿과 같아야 한다. 고를 것: 사용자 수정을 버리고 새 템플릿으로 바꾸기, "
        "수정을 다른 곳(다른 워크플로, check.commands)으로 옮긴 뒤 바꾸기"
    ),
    question_retired_changed_text="설정에서 빠졌지만 사용자가 고친 파일이다. 고를 것: 지우기, 프로젝트 파일로 남기기",
    question_unknown_text="ProjInit이 쓴 것인지 알 수 없다. 고를 것: 지금 파일 유지, 새 템플릿으로 바꾸기, 둘을 합치기",
    questions_title="# 갱신 질문",
    questions_intro=(
        "ProjInit 갱신이 사용자 수정을 다시 고치거나 지우기 전에 묻는 것이다. "
        "질문마다 사용자에게 묻고, 답을 사건 기록에 `사용자 결정`으로 적고, 답대로 파일을 고친 뒤 그 질문 줄을 지운다. "
        "새 템플릿은 `.projinit/base/<경로>`에 있다. 질문이 남아 있으면 검사가 막는다."
    ),
    merge_label_project="프로젝트",
    merge_label_base="기준본",
    merge_label_new="새 템플릿",
    help_values_heading="## 지금 값",
    help_settings_heading="## 설정",
    help_section_when="언제 쓰나",
    help_section_default="기본값",
    help_section_change="바꾸는 법",
    help_section_usage="쓰는 법",
    help_section_more="더 알기",
    help_section_checkers="검사기",
    help_command_line="- 명령: ",
    help_say_line="- 말로: ",
    hook_stop_status="검증 검사 실행 중",
    skill_shared_call="${name}(Codex) 또는 /{name}(Antigravity)로",
    agent_mark="<!-- projinit이 projinit.toml의 [team]에서 만든다. 손으로 고치지 않고 projinit team으로 바꾼다. -->",
    agent_evaluator_text="리드·작업자 팀의 평가자. 리드가 맡긴 작업자의 보고를 반려 기준으로 검토해 수락 권고나 반려 권고를 낸다.",
    agent_worker_text="리드·작업자 팀의 작업자 칸. 리드가 팀 스펙에서 이 칸에 배정한 역할로, blackboard로 맡긴 일을 그 역할의 범위 안에서 한다.",
    orca_include_text=(
        "# 새 worktree에 복사할 무시 파일 목록이다. Orca가 주 작업 트리의 이 파일을 읽는다.\n"
        "# 한 줄에 저장소 루트 기준 경로 하나를 적는다. git이 무시하는 파일이나 폴더만 복사된다.\n"
        "# glob(*, ?)과 제외(!)는 쓸 수 없고, 경로 뒤에 주석을 붙일 수 없다.\n"
        "# 예: .env\n"
    ),
    orca_yaml_text="# Orca가 worktree를 만들고 지울 때 읽는 설정이다. 형식: https://orca.dev/docs/model/orca-yaml",
    doc_intro_start="이 문서는",
    doc_list_start=" 전체 문서 목록은",
    archive_links_text=" 보관 문서: {link}.",
    archive_title="# 완료 보관 M{milestone} {name}",
    archive_intro=(
        "이 문서는 닫힌 마일스톤 M{milestone}의 완료 기록을 보관한다. 기록 형식은 "
        "[작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 아직 닫히지 않은 마일스톤의 기록은 [완료](Done.md)에 있다."
    ),
    events_title="# 사건 기록 M{milestone} {name}",
    events_intro=(
        "이 문서는 마일스톤 M{milestone}이 진행 중일 때 생긴 사용자·에이전트 사이의 사건을 적는다. 형식은 "
        "[작업 관리 규칙](../procedural/TaskRule.md#610-사건-기록)을 따르며, 덧붙이기만 한다. "
        "전체 문서 목록은 [문서 인덱스]({index})에서 확인한다."
    ),
    events_index_row="| [사건 기록 M{milestone}]({link}) | M{milestone} {name} 진행 중의 사건 |",
    events_index_start="| 사건 기록 (",
    facts_title="# 사실·결정 목록",
    facts_intro=(
        "이 문서는 작업 뒤에도 다시 쓸, 지금 참인 사실·결정·선호를 `S<n>` 항목으로 모은다. 언제 무엇을 올리고 어떻게 바꾸는지는 "
        "[작업 관리 규칙]({rule}#415-사실결정-목록)을, 형식은 [6.11절]({rule}#611-사실결정-목록)을 따른다. "
        "규칙과 설계는 각 문서가 정본이며, 전체 문서 목록은 [문서 인덱스]({index})에서 확인한다."
    ),
    run_log_title="# 자율 실행 기록",
    run_log_intro=(
        "작업 하나보다 긴 범위를 맡았을 때 그 범위와 상태를 적는다. 형식은 [작업 관리 규칙]({rule}#69-자율-실행-기록)에 있다. "
        "전체 문서 목록은 [문서 인덱스]({index})에서 확인한다."
    ),
    review_title="# 검토 대기 목록",
    review_intro=(
        "이 문서는 사용자 검토를 미룬 결정을 적는다. 형식은 [작업 관리 규칙]({rule}#68-검토-대기-목록)을 따르며, "
        "항목은 지우지 않는다. 전체 문서 목록은 [문서 인덱스]({index})에서 확인한다."
    ),
    fragment_title="# {id} 작업 기록 조각",
    fragment_intro=(
        "이 문서는 worktree에서 한 작업 하나의 기록이다. 병합한 뒤 기록 명령이 진행 중·완료 기록에 합치고 지운다. "
        "전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다."
    ),
)
# @doc: knowledge/semantic/design/Language.md#9-구현
MESSAGES: dict[str, str] = {}
