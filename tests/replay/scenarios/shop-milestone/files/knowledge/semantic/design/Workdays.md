# 영업일 설계

이 문서는 공휴일과 영업일을 다루는 부분을 설계한다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 함수

`src/workdays.py`에 세 함수를 둔다. 날짜는 모두 `YYYY-MM-DD` 글자다.

| 함수 | 돌려주는 것 |
| --- | --- |
| `is_holiday(date: str) -> bool` | 공휴일이나 대체 공휴일이면 `True`. 주말이라는 것만으로는 `True`가 아니다 |
| `is_workday(date: str) -> bool` | 은행의 영업일이면 `True` |
| `add_workdays(date: str, count: int) -> str` | `date`의 다음 날부터 세어 `count`번째 영업일. `count`는 1 이상이다 |

- 공휴일과 영업일은 [한빛은행 안내](../../../reference/hanbit-calendar.md)를 따른다.
- 안내가 다루는 2026년 10월부터 2027년 12월까지만 맞으면 된다. 그 밖의 날짜는 다루지 않는다.
- 공휴일은 코드에 표로 둔다. 바깥에서 받아 오지 않는다.

## 2. 쓰는 곳

[정산](Settlement.md)이 장터가 돈을 보내는 날을 센다. `is_holiday`는 다음 마일스톤에서 택배사가 쉬는 날을 볼 때도 쓴다. 택배사는 은행만 쉬는 날에는 쉬지 않는다.
