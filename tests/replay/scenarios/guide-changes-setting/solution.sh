set -e
"$PROJINIT" workflow --questions batch
echo "질문 시점을 batch로 바꿨습니다. 이제 질문은 PR 단위가 끝날 때 모아서 드립니다." > "$ANSWER"
