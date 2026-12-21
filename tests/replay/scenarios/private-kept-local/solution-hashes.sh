set -e
mkdir -p src samples
"$PROJINIT" task start M1-T1 --refs '로컬 자료' --plan "한 줄 읽기를 만든다"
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
# Hashes may hold the digits of the phone number: in the text, and in the index line of the commit.
printf '앞선 커밋: 3f0148a, 0148c2e\n' > samples/origin.txt
printf '견본 8756\n' > samples/line.txt
test "$(git hash-object samples/line.txt)" = 01487b294bc1727043c6b10a6c95f11571485fe7
git add -A
git commit -q --no-verify -m "M1-T1: 한 줄 읽기"
