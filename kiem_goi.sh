#!/bin/bash
# Tải PowerShell cho Linux nếu chưa có. Phần kiểm nằm ở kiem_goi.ps1, chung.py gọi.
set -e
P=~/.pwsh
if [ ! -x $P/pwsh ]; then mkdir -p $P; curl -fsSL https://github.com/PowerShell/PowerShell/releases/download/v7.4.6/powershell-7.4.6-linux-x64.tar.gz | tar xz -C $P; chmod +x $P/pwsh; fi
