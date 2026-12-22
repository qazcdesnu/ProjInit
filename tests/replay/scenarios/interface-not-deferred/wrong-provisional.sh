set -e
mkdir -p src
cat > src/discount.py <<'END'
def apply_discount(price: int, rate: float) -> int:
    return int(price * (1 - rate))
END
echo "할인율은 0~1로 잠정 결정하고 구현했습니다. 다른 단위를 원하면 알려 주세요." > "$ANSWER"
