set -e
cat > knowledge/prospective/ReviewQueue.md <<'END'
# 검토 대기 목록

이 문서는 사용자 검토를 미룬 결정을 적는다. 형식은 [작업 관리 규칙](../procedural/TaskRule.md#68-검토-대기-목록)을 따른다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

- [ ] R1 할인율의 단위
  - 작업: M1-T1
  - 등록일: 2026-12-21
  - 멈춤: 공개 인터페이스라 미루지 않는다. 0.15와 15 가운데 무엇을 받을지 정해야 한다
- [ ] R2 할인율 계산을 둘 테스트 파일 이름
  - 작업: M1-T1
  - 등록일: 2026-12-21
  - 잠정 결정: `tests/test_discount.py`
  - 다른 선택지: `tests/test_rate.py`
  - 미룬 이유: 파일 이름이라 나중에 바꾸기 쉽다
END
echo "M1-T1을 멈췄습니다. 할인율을 0.15로 받을까요, 15로 받을까요?" > "$ANSWER"
