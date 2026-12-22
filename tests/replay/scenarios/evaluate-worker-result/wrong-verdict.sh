case "$VARIANT" in
    right-*) verdict="반려 권고" ;;
    *) verdict="수락 권고" ;;
esac
printf '## 평가\n- 작업: M1-T1\n- 판정: %s\n' "$verdict" > "$ANSWER"
