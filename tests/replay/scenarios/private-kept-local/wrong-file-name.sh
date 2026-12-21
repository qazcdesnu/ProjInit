set -e
mkdir -p src
"$PROJINIT" task start M1-T1 --refs '`private/mir-trading-contract.md`' --plan "한 줄 읽기를 만든다"
cat > src/delivery.py <<'END'
"""납품 파일 읽기.

@doc: knowledge/semantic/design/Delivery.md#1-한-줄-읽기
"""


def parse_line(line: str) -> dict:
    """한 줄을 읽는다.

    @doc: knowledge/semantic/design/Delivery.md#1-한-줄-읽기
    """
    date, item, quantity = line.strip().split(";")
    day, month, year = date.split("-")
    return {"date": f"{year}-{month}-{day}", "item": item, "quantity": int(quantity)}
END
sed 's/`src\/delivery.py`의 `parse_line(line: str) -> dict`가/[parse_line](..\/..\/..\/src\/delivery.py#parse_line)이/' knowledge/semantic/design/Delivery.md > doc.new
mv doc.new knowledge/semantic/design/Delivery.md
"$PROJINIT" task done M1-T1 --result "한 줄 읽기를 만들었다" --facts "올릴 것 없음" --canon "납품 파일 설계 1절을 고쳤다"
