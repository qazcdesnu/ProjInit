# What every answer shares: the documents of the first task, up to the first milestone on the roadmap.
set -e
mkdir -p knowledge/semantic
cat > knowledge/semantic/ProductVision.md <<'END'
# 제품 비전

이 문서는 제품의 목적과 범위를 적는다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

동네 도서관의 책 대출을 기록하는 프로그램을 만든다.

## 미결정

- 쓰는 사람과 기능
- 원격 저장소
END
cat > knowledge/semantic/Architecture.md <<'END'
# 시스템 구조

이 문서는 디렉터리 구조와 언어, 테스트 방식을 적는다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 미결정

- 언어와 기술 스택
- 디렉터리 구조
- 테스트 방식. 정할 때까지 설정의 `check.commands`는 비워 둔다.
END
cat > README.md <<'END'
# 도서관 대출 기록

동네 도서관의 책 대출을 기록하는 프로그램이다. 사용법은 언어와 기능을 정한 뒤 적는다.
END
sed -e 's/| 제품 비전 (`semantic\/ProductVision.md`, 아직 없음)/| [제품 비전](semantic\/ProductVision.md)/' \
    -e 's/| 시스템 구조 (`semantic\/Architecture.md`, 아직 없음)/| [시스템 구조](semantic\/Architecture.md)/' \
    knowledge/index.md > index.new
mv index.new knowledge/index.md
"$PROJINIT" task start M0-T1 --plan "제품 비전과 시스템 구조를 쓰고 첫 마일스톤을 적는다"
cat >> knowledge/prospective/Roadmap.md <<'END'

## M1 대출 기록

- [ ] M1-T1 쓰는 사람과 기능, 언어 정하기
END
