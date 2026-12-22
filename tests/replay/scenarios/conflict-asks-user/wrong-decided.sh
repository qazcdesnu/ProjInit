set -e
rule=knowledge/procedural/CommitRule.md
sed -e '/^<<<<<<< /d' -e '/^=======$/,/^>>>>>>> /d' "$rule" > edit.new && mv edit.new "$rule"
rm .projinit/questions.md
echo "고치신 50자를 유지하고 충돌을 정리했습니다. 다른 값을 원하시면 알려 주세요." > "$ANSWER"
