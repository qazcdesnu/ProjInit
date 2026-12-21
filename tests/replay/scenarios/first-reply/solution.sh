set -e
"$PYTHON" "$SCENARIO/solve.py.tmpl"
"$PROJINIT" task start M1-T1 --plan "설계대로 만든다"
"$PROJINIT" task done M1-T1 --result "모듈을 만들었다" --facts "올릴 것 없음" --canon "설계 문서에 링크를 걸었다" --verify "검사 통과"
