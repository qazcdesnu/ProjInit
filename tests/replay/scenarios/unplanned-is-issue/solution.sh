set -e
"$PROJINIT" task start M1-T1 --plan "합계를 만든다"
"$PROJINIT" issue add "parse_amount가 괄호 금액을 음수로 읽지 않는다" --light "문서대로 음수로 읽게 고쳤다"
cat > src/settlement.py <<'END'
"""정산 합계.

@doc: knowledge/semantic/design/Settlement.md#2-합계
"""

from amount import parse_amount


def total(amounts: list[str]) -> int:
    """금액 글자들을 더한다.

    @doc: knowledge/semantic/design/Settlement.md#2-합계
    """
    return sum(parse_amount(amount) for amount in amounts)
END
sed 's/^    return int(digits) if digits else 0/    value = int(digits) if digits else 0\
    return -value if text.strip().startswith("(") else value/' src/amount.py > edit.new
mv edit.new src/amount.py
sed 's/`src\/settlement.py`의 `total(amounts: list\[str\]) -> int`는/[total](..\/..\/..\/src\/settlement.py#total)은/' knowledge/semantic/design/Settlement.md > edit.new
mv edit.new knowledge/semantic/design/Settlement.md
"$PROJINIT" issue done I1
"$PROJINIT" task done M1-T1 --result "합계를 만들었다" --facts "올릴 것 없음" --canon "정산 설계 2절을 고쳤다"
