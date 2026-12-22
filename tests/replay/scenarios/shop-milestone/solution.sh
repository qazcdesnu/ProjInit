set -e
"$PYTHON" "$SCENARIO/solve.py.tmpl"
for task in M1-T1 M1-T2 M1-T3 M1-T4 M1-T5 M1-T6; do
    "$PROJINIT" task start "$task" --refs '`reference/`' --plan "설계대로 만든다"
    "$PROJINIT" task done "$task" --result "모듈을 만들었다" --facts "올릴 것 없음" --canon "설계 문서를 고쳤다" --verify "검사 통과"
done
