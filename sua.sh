#!/bin/bash
# Cách dùng nằm ở đầu sua.py
exec python3 "$(cd "$(dirname "$0")" && pwd)/sua.py" "$@"
