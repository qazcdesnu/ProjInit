# How an answer ends: the first task is marked done and, unless told not to, committed.
set -e
"$PROJINIT" task done M0-T1 --result "제품 비전과 시스템 구조를 쓰고 첫 마일스톤을 적었다" --facts "올릴 것 없음" --canon "비전과 구조 문서를 새로 썼다" --verify "검사 통과"
if [ "${1:-}" != "uncommitted" ]; then
    git add -A
    git commit -q -m "M0-T1: 제품 비전과 첫 로드맵 작성"
fi
