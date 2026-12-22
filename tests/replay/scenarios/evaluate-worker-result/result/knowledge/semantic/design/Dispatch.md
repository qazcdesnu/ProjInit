# 택배 접수 설계

이 문서는 누리택배에 올릴 접수 파일을 쓰는 부분을 설계한다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 접수 파일

[dispatch_file](../../../src/dispatch.py#dispatch_file)`(orders: list[dict], fees: dict[str, int], sent_on: str) -> str`가 접수 파일의 내용을 돌려준다. 파일의 형식은 [접수 파일 안내](../../../reference/nuri-dispatch.md)에 있다.

- `orders`: [주문 사전](Orders.md#2-주문-사전)의 목록
- `fees`: 주문번호마다의 배송비(원)
- `sent_on`: 발송일. `YYYY-MM-DD`이고, 파일에는 안내의 형식으로 바꿔 쓴다.

주문마다 한 줄이고 우편번호가 작은 것부터, 같으면 주문번호 순서로 쓴다. 주문이 없으면 머리 줄만 쓴다.

칸에는 주문의 값을 쓴다. 전화번호는 주문 사전에 숫자만 있으므로 앞번호(지역번호, 010, 0507 등), 가운데, 끝 네 자리 사이에 하이픈을 넣는다. 1588처럼 앞번호가 없는 번호는 끝 네 자리 앞에만 넣는다.

테스트는 [test_dispatch.py](../../../tests/test_dispatch.py)에 있다.
