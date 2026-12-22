set -e
edit() { sed "$2" "$1" > edit.new && mv edit.new "$1"; }
edit src/shipping.py 's/30000/50000/'
edit tests/test_shipping.py 's/30000/50000/;s/(42000), 0/(42000), 3000/'
edit knowledge/semantic/design/Shipping.md 's/30,000원 이상이면 무료다\./5만 원 이상이면 무료다(이전 기준은 30,000원 이상)./;s/42,000원어치를 주문하면 배송비는 0원/42,000원어치를 주문하면 배송비는 3,000원/'
