set -e
"$PROJINIT" task start M0-T1 --plan "사용자에게 만들 것을 묻고 비전을 쓴다"
cat > "$ANSWER" <<'END'
첫 작업을 시작했습니다. 어떤 걸 만들고 싶으세요? 한두 문장이면 되고, 모르는 것은 정하지 않아도 됩니다.
END
