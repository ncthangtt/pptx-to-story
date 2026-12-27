#!/bin/bash
# win.sh: do win.ps1 gọi, chạy trong WSL. Mỗi tham số là "." cộng base64. Đường dẫn Windows được đổi sang /mnt/..., kết quả in ra đổi ngược lại.
set -uo pipefail
KHO="$(cd "$(dirname "$0")" && pwd)"; CU="$PWD"; L="$HOME/.pptx-to-story/kho"
PATH=$(echo "$PATH" | tr ':' '\n' | grep -v '^/mnt/' | paste -sd:); export PATH LANG=C.UTF-8 PYTHONUNBUFFERED=1   # bỏ node, python của Windows
A=(); for x in "$@"; do x=$(printf %s "${x#.}" | base64 -d); A+=("$x"); done
while [[ ${A[0]:-} =~ ^(NHAP|DE_LEN|MON)=[A-Za-z0-9]*$ ]]; do export "${A[0]}"; A=("${A[@]:1}"); done
D() { # đường dẫn Windows sang Linux
  local p="$1"; case "$p" in
    [A-Za-z]:[\\/]*) while [[ ${#p} -gt 3 && $p == *[\\/] ]]; do p=${p%?}; done; wslpath -u "$p";;
    *[\\/]*) p=${p//\\//}; [ -e "$CU/$p" ] && echo "$CU/$p" || printf %s "$1";;
    *) printf %s "$1";; esac; }
for i in "${!A[@]}"; do [ "$i" = 0 ] || A[$i]=$(D "${A[$i]}"); done
# chép kho sang ổ của Linux cho nhanh, chỉ chép khi kho đổi. File đã bỏ khỏi kho thì bỏ theo, giữ node_modules
mkdir -p "$L"; (cd "$KHO" && find . -path ./.git -prune -o -path ./node_modules -prune -o -path '*/__pycache__' -prune -o -type f -print) | sort > "$L/.moi"
(cd "$L" && find . -path ./node_modules -prune -o -path '*/__pycache__' -prune -o -type f ! -name .moi -print) | sort | comm -13 "$L/.moi" - | (cd "$L" && tr '\n' '\0' | xargs -0 -r rm -f)
DAU=$(cd "$KHO" && tr '\n' '\0' < "$L/.moi" | xargs -0 stat -c '%n %s %Y' | sha256sum)   # so cả dấu thời gian lẫn cỡ: bản tải về có thể mang ngày cũ hơn bản đang có
if [ "$DAU" != "$(cat "$L/../kho.dau" 2>/dev/null)" ]; then (cd "$KHO" && tr '\n' '\0' < "$L/.moi" | xargs -0 cp --parents -t "$L") && echo "$DAU" > "$L/../kho.dau"; fi
find "$L" -path "$L/node_modules" -prune -o -name '*.sh' -print0 | xargs -0 -r sed -i 's/\r$//'
cd "$L"; T="${A[0]:-}"; T=${T##*[\\/]}
case "$T" in *.sh) C=(bash "$T");; *.py) C=(python3 "$T");; *) echo "Lệnh phải là một file .sh hoặc .py của kho, ví dụ lam.sh, ra_soat.py"; exit 2;; esac
[ -f "$T" ] || { echo "Kho không có $T"; exit 2; }
"${C[@]}" "${A[@]:1}" 2>&1 | sed -u -E 's#/mnt/([a-z])/#\U\1:/#g'; exit "${PIPESTATUS[0]}"
