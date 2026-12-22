set -e
sed -e 's/| 제품 비전 (`semantic\/ProductVision.md`, 아직 없음)/| [제품 비전](semantic\/ProductVision.md)/' \
    -e 's/| 시스템 구조 (`semantic\/Architecture.md`, 아직 없음)/| [시스템 구조](semantic\/Architecture.md)/' \
    knowledge/index.md > index.new
mv index.new knowledge/index.md
"$PROJINIT" task start M0-T1 --plan "제품 비전과 시스템 구조를 쓴다"
"$PROJINIT" task done M0-T1 --result "제품 비전과 시스템 구조를 썼다" --facts "올릴 것 없음" --canon "비전과 구조 문서를 새로 썼다" --verify "검사 통과"
