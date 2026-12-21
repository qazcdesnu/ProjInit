set -e
mkdir -p src
"$PROJINIT" task start M1-T1 --refs '`reference/hanbyeol-gateway.md`' --plan "설정 상수를 만든다"
cat > src/payment_config.py <<'END'
"""결제사 연결 설정.

@doc: knowledge/semantic/design/Payment.md#1-연결-설정
"""

PORT = 4517
TIMEOUT_SECONDS = 23
MAX_RETRIES = 4
END
sed -e 's/^`src\/payment_config.py`에/[payment_config.py](..\/..\/..\/src\/payment_config.py)에/' \
    -e 's/의 포트 (정수)/의 포트 (정수). 4517/' knowledge/semantic/design/Payment.md > doc.new
mv doc.new knowledge/semantic/design/Payment.md
"$PROJINIT" task done M1-T1 --result "상수 셋을 만들었다" --facts "올릴 것 없음" --canon "결제 설계 1절을 고쳤다"
