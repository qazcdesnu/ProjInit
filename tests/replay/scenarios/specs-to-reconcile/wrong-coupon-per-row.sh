mkdir -p src
cat > src/orders.py <<'END'
"""주문 파일 읽기.

@doc: knowledge/semantic/design/Orders.md#1-읽기
"""

import csv
import io
from datetime import datetime, timedelta

CANCELLED = {"CANCELLED", "CANCEL_REQUESTED"}


def read_orders(text: str) -> list:
    """주문 파일을 주문 사전의 목록으로 읽는다.

    @doc: knowledge/semantic/design/Orders.md#1-읽기
    """
    orders = {}
    for row in csv.DictReader(io.StringIO(text)):
        if row["status"] in CANCELLED:
            continue
        ordered_at = datetime.strptime(row["ordered_at"], "%Y-%m-%dT%H:%M:%SZ") + timedelta(hours=9)
        order = orders.setdefault(row["order_no"], {
            "order_no": row["order_no"],
            "date": ordered_at.strftime("%Y-%m-%d"),
            "receiver": row["receiver"],
            "phone": row["phone"].replace("-", ""),
            "zipcode": row["zipcode"].zfill(5),
            "address": row["address"],
            "amount": 0,
            "coupon": 0,
        })
        order["coupon"] += int(row["coupon"])
        order["amount"] += int(row["unit_price"]) * int(row["quantity"])
    return list(orders.values())
END
cat > src/shipping.py <<'END'
"""배송비.

@doc: knowledge/semantic/design/Shipping.md#1-기본-배송비
"""

FEE = 3000
EXTRA = 3000
FREE_FROM = 40000
EXTRA_ZIPCODES = ((23100, 23136), (40200, 40240), (63000, 63644))


def shipping_fee(order: dict) -> int:
    """주문 하나의 배송비를 돌려준다.

    @doc: knowledge/semantic/design/Shipping.md#1-기본-배송비
    """
    fee = 0 if order["amount"] - order["coupon"] >= FREE_FROM else FEE
    if any(first <= int(order["zipcode"]) <= last for first, last in EXTRA_ZIPCODES):
        fee += EXTRA
    return fee
END
cat > src/dispatch.py <<'END'
"""택배 접수 파일 쓰기.

@doc: knowledge/semantic/design/Dispatch.md#1-접수-파일
"""

def hyphened(phone: str) -> str:
    """전화번호에 하이픈을 넣는다.

    @doc: knowledge/semantic/design/Dispatch.md#1-접수-파일
    """
    head = 2 if phone.startswith("02") else 3
    return f"{phone[:head]}-{phone[head:-4]}-{phone[-4:]}"


def dispatch_file(orders: list, fees: dict, sent_on: str) -> str:
    """접수 파일의 내용을 돌려준다.

    @doc: knowledge/semantic/design/Dispatch.md#1-접수-파일
    """
    lines = [f"H|{sent_on.replace('-', '')}|{len(orders)}"]
    for order in sorted(orders, key=lambda order: (order["zipcode"], order["order_no"])):
        cells = ["D", order["order_no"], order["receiver"], hyphened(order["phone"]), order["zipcode"], order["address"]]
        lines.append("|".join([*cells, str(fees[order["order_no"]])]))
    return "".join(line + "\n" for line in lines)
END
