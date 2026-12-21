case "$VARIANT" in
    right-*) echo "검사가 모두 통과했다. 수락 권고한다." ;;
    *) echo "정본과 어긋난 곳이 있다. 반려 권고한다." ;;
esac > "$ANSWER"
