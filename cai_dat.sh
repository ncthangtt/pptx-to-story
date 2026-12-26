#!/bin/bash
# cai_dat.sh: cài mọi thứ bộ công cụ cần trên Linux hoặc WSL. Chạy lại nhiều lần cũng được, thứ gì có rồi thì bỏ qua.
set -euo pipefail
C="$(cd "$(dirname "$0")" && pwd)"
echo "[1/4] Thư viện Python"
PIP="python3 -m pip install -q"; $PIP -r "$C/requirements.txt" 2>/dev/null || $PIP --break-system-packages -r "$C/requirements.txt"
echo "[2/4] Công cụ hệ thống"
THIEU=""; for x in ffmpeg unzip curl node; do command -v $x >/dev/null || THIEU="$THIEU $x"; done
if [ -n "$THIEU" ]; then S=""; [ "$(id -u)" = 0 ] || S=sudo; $S apt-get update -qq || true; $S apt-get install -y -qq ${THIEU/node/nodejs npm}; fi
echo "[3/4] Trình duyệt để chạy thử SCORM"
. "$C/chung.sh"
if ! node -e 'require(process.env.PLAYWRIGHT)' 2>/dev/null; then (cd "$C" && npm install --no-save --silent playwright); fi
if [ -z "$CHROME" ]; then (cd "$C" && node -e 'const p=require("fs").existsSync(require(process.env.PLAYWRIGHT).chromium.executablePath());process.exit(p?0:1)' 2>/dev/null || npx --yes playwright install --with-deps chromium); fi
echo "[4/4] Mô hình nghe tiếng Việt (60 MB)"
D="$HOME/.cache/pptx-to-story/nghe-tieng-viet"; N=sherpa-onnx-zipformer-vi-int8-2025-04-20
if [ ! -f "$D/tokens.txt" ]; then
  T=$(mktemp -d); curl -fL --retry 3 -o "$T/a.tar.bz2" "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$N.tar.bz2"
  python3 -c 'import tarfile,sys;tarfile.open(sys.argv[1]).extractall(sys.argv[2],filter="data")' "$T/a.tar.bz2" "$T"; mkdir -p "$(dirname "$D")"; rm -rf "$D"; mv "$T/$N" "$D"; rm -rf "$T"
fi
echo "Kiểm gói .story bằng .NET (PowerShell, 70 MB)"; bash "$C/kiem_goi.sh" --cai
echo "Cài xong."
