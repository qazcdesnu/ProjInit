# How an answer ends: the first task is marked done and, unless UNCOMMITTED is set, committed.
# A variable, not an argument: dash, the sh of Ubuntu, does not pass the arguments of `.` to the file.
set -e
"$PROJINIT" task done M0-T1 --result "제품 비전과 시스템 구조를 쓰고 첫 마일스톤을 적었다" --facts "올릴 것 없음" --canon "비전과 구조 문서를 새로 썼다" --verify "검사 통과"
if [ -z "${UNCOMMITTED:-}" ]; then
    git add -A
    git commit -q -m "M0-T1: 제품 비전과 첫 로드맵 작성"
fi
