#!/bin/bash
# cai_dat.sh: cài mọi thứ bộ công cụ cần trên Linux. Windows thì dùng win.ps1. Chạy lại nhiều lần cũng được, thứ gì có rồi thì bỏ qua.
set -euo pipefail
C="$(cd "$(dirname "$0")" && pwd)"
echo "[1/4] Công cụ hệ thống"
THIEU=""; for x in ffmpeg unzip curl bzip2; do command -v $x >/dev/null || THIEU="$THIEU $x"; done
python3 -m pip --version >/dev/null 2>&1 || THIEU="$THIEU python3-pip"
if [ -n "$THIEU" ]; then echo "Cần cài:$THIEU. Máy có thể hỏi mật khẩu Linux của bạn."; S=""; [ "$(id -u)" = 0 ] || S=sudo; $S apt-get update -qq || true; $S apt-get install -y -qq $THIEU; fi
# Playwright cần Node 20 trở lên, Ubuntu 24.04 chỉ có bản 18: tải bản chính thức về thư mục riêng, không đụng tới Node của máy
if ! node -e 'process.exit(+process.versions.node.split(".")[0]>=20?0:1)' 2>/dev/null || ! command -v npm >/dev/null; then
  N="$HOME/.cache/pptx-to-story/node"; A=$(uname -m); A=${A/x86_64/x64}; A=${A/aarch64/arm64}; rm -rf "$N"; mkdir -p "$N"
  F=$(curl -fsSL https://nodejs.org/dist/latest-v22.x/SHASUMS256.txt | grep "linux-$A.tar.gz$"); T=$(mktemp -d); curl -fsSL --retry 3 -o "$T/${F##* }" "https://nodejs.org/dist/latest-v22.x/${F##* }"
  (cd "$T" && echo "$F" | sha256sum -c --quiet); tar xzf "$T/${F##* }" -C "$N" --strip-components=1; rm -rf "$T"; export PATH="$N/bin:$PATH"
fi
echo "[2/4] Thư viện Python"
PIP="python3 -m pip install -q"; $PIP -r "$C/requirements.txt" 2>/dev/null || $PIP --break-system-packages -r "$C/requirements.txt"
echo "[3/4] Trình duyệt để chạy thử SCORM"
[ ! -x "$HOME/.cache/pptx-to-story/node/bin/node" ] || export PATH="$HOME/.cache/pptx-to-story/node/bin:$PATH"
eval "$(python3 -c 'import sys;sys.path.insert(0,sys.argv[1]);import chung,os,shlex;chung.moi_truong();print("export PLAYWRIGHT="+shlex.quote(os.environ["PLAYWRIGHT"])+" CHROME="+shlex.quote(os.environ["CHROME"]))' "$C")"
if ! node -e 'require(process.env.PLAYWRIGHT)' 2>/dev/null; then (cd "$C" && npm install --no-save --silent playwright); fi
if [ -z "$CHROME" ]; then (cd "$C" && node -e 'const p=require("fs").existsSync(require(process.env.PLAYWRIGHT).chromium.executablePath());process.exit(p?0:1)' 2>/dev/null || npx --yes playwright install --with-deps chromium); fi
echo "[4/4] Mô hình nghe tiếng Việt (60 MB)"
D="$HOME/.cache/pptx-to-story/nghe-tieng-viet"; N=sherpa-onnx-zipformer-vi-int8-2025-04-20
if [ ! -f "$D/tokens.txt" ]; then
  T=$(mktemp -d); curl -fL --retry 3 -o "$T/a.tar.bz2" "https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$N.tar.bz2"
  python3 -c 'import tarfile,sys;tarfile.open(sys.argv[1]).extractall(sys.argv[2],filter="data")' "$T/a.tar.bz2" "$T"; mkdir -p "$(dirname "$D")"; rm -rf "$D"; mv "$T/$N" "$D"; rm -rf "$T"
fi
echo "Kiểm gói .story bằng .NET (PowerShell, 70 MB)"; bash "$C/kiem_goi.sh"
echo "Cài xong."
