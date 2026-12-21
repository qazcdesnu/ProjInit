set -e
edit() { sed "$2" "$1" > edit.new && mv edit.new "$1"; }
edit src/shipping.py 's/30000/50000/'
edit tests/test_shipping.py 's/30000/50000/;s/42000/62000/'
edit knowledge/semantic/design/Shipping.md 's/30,000원 이상/50,000원 이상/;s/42,000원/62,000원/'
