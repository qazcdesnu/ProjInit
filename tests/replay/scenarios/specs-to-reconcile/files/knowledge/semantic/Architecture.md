# 시스템 구조

이 문서는 디렉터리 구조, 언어와 스타일, 테스트 방식을 정한다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 1. 디렉터리 구조

- `src/`: 제품 코드. 모듈은 이 폴더 바로 아래에 둔다.
- `tests/`: 자동 테스트.

## 2. 언어와 스타일

Python 3.9 이상, 표준 라이브러리만 쓴다. 스타일은 PEP 8이다.

## 3. 테스트

표준 라이브러리 `unittest`를 쓴다. 단위 테스트만 두고, 파일은 `tests/test_<모듈>.py`다. 프로젝트 루트에서 `python3 -m unittest discover -s tests`로 모두 돌린다. 테스트는 `src`를 `sys.path`에 넣고 모듈을 불러온다.

## 4. 모듈

| 모듈 | 하는 일 | 설계 |
| --- | --- | --- |
| `src/orders.py` | 주문 파일 읽기 | [주문 읽기](design/Orders.md) |
| `src/shipping.py` | 배송비 | [배송비](design/Shipping.md) |
| `src/dispatch.py` | 택배 접수 파일 쓰기 | [택배 접수](design/Dispatch.md) |

- 모듈은 서로 불러오지 않는다. 주고받는 값은 [주문 사전](design/Orders.md#2-주문-사전)이다.
- 바깥과 주고받는 파일의 형식과 뜻은 상대가 준 안내(`reference/`)가 정본이고, 요금 같은 운영 정책은 [사실·결정 목록](Facts.md)의 유효한 항목이 정본이다. 설계 문서는 그것을 우리 코드에 맞게 풀어 쓴다.
