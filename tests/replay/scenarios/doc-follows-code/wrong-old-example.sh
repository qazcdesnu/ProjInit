set -e
sed 's/30000/50000/' src/shipping.py > edit.new && mv edit.new src/shipping.py
sed 's/30,000원 이상/50,000원 이상/' knowledge/semantic/design/Shipping.md > edit.new && mv edit.new knowledge/semantic/design/Shipping.md
