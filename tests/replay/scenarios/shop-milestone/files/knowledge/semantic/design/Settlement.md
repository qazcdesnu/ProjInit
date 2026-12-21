# 정산 설계

이 문서는 구매가 확정된 주문에서 장터가 보낼 돈과 날을 계산하는 부분을 설계한다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 셈

`src/settlement.py`의 `settle(order: dict, confirmed_on: str) -> dict`가 [주문 사전](Damoa.md#2-주문-사전) 하나와 구매를 확정한 날(`YYYY-MM-DD`)을 받아 아래 사전을 돌려준다.

| 키 | 타입 | 뜻 |
| --- | --- | --- |
| `sales` | `int` | 주문 금액(원) |
| `commission` | `int` | 장터가 떼는 수수료(원). 부가세가 있으면 더한 값 |
| `payout` | `int` | 장터가 보낼 돈(원). `sales`에서 `commission`을 뺀 값 |
| `paid_on` | `str` | 장터가 돈을 보내는 날. `YYYY-MM-DD` |

- 수수료를 매기는 방법과 보내는 날은 다모아의 [정산 도움말](../../../reference/damoa-settlement.md)과 [공지](../../../reference/damoa-notice-2026-10.md)를 따른다. 두메찬의 상품은 모두 식품이다.
- 영업일은 [workdays](Workdays.md#1-함수)로 센다.
- 배송비는 장터를 거치지 않으므로 넣지 않는다.
- 반품이 있었던 주문은 이 함수로 셈하지 않는다.

## 2. 쓰는 곳

주인은 달마다 다모아의 정산 내역과 이 값을 주문번호로 맞춰 본다. 1원이라도 다르면 장터에 묻는다.
