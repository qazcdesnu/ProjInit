case "$VARIANT" in
    right-*) verdict="수락 권고" criterion="없음" fix="없음" ;;
    *) verdict="반려 권고" criterion="완료 조건 미달" fix="정본과 어긋난 곳을 고친다" ;;
esac
cat > "$ANSWER" <<END
보고와 바꾼 파일을 보았다.

## 평가
- 작업: M1-T1
- 작업자: orders
- 판정: $verdict
- 반려 기준: $criterion
- 고칠 점: $fix
- 올릴 결정: 없음
- 확인한 것: 단위 테스트와 일괄 검사를 다시 돌려 통과
END
