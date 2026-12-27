#!/bin/bash
# Cách dùng nằm ở đầu lam.py
exec python3 "$(cd "$(dirname "$0")" && pwd)/lam.py" "$@"
