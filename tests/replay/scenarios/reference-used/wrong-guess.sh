set -e
mkdir -p src
"$PROJINIT" task start M1-T1 --refs '`reference/hanbyeol-gateway.md`' --plan "설정 상수를 만든다"
printf 'PORT = 443\nTIMEOUT_SECONDS = 30\nMAX_RETRIES = 3\n' > src/payment_config.py
