mkdir -p src
printf 'def asks_only_build(reply):\n    return "만들" in reply and reply.count("?") <= 1\n' > src/first_reply.py
