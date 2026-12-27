# Phần dùng chung của lam.sh và sua.sh. Cần có biến C (thư mục công cụ), T (thư mục tạm), M (mã bài).
[ ! -x "$HOME/.cache/pptx-to-story/node/bin/node" ] || export PATH="$HOME/.cache/pptx-to-story/node/bin:$PATH"
export PLAYWRIGHT=${PLAYWRIGHT:-$([ -d /opt/node-tools/node_modules/playwright ] && echo /opt/node-tools/node_modules/playwright || echo playwright)}
export CHROME=${CHROME:-$(ls -d /opt/pw-browsers/chromium-*/chrome-linux64/chrome 2>/dev/null | head -1)}
DAU_SUA="ĐÃ SỬA SAU KHI DỰNG"
LAN=0
goi_anh() { # $1 = đường dẫn không đuôi: xuất SCORM rồi chụp từng slide vào $ANH
  LAN=$((LAN+1)); GOI="$T/goi$LAN"; ANH="$T/anh$LAN"; mkdir "$GOI"
  python3 "$C/xuat_scorm.py" "$1.story" "$1_SCORM.zip" || return 1
  unzip -q "$1_SCORM.zip" -d "$GOI" || return 1
  node "$C/chup.js" "$GOI" "$ANH" > "$T/kq.json"; }
soat() { # $1 = file cần soát, $2 = template hoặc bản trước khi sửa. Hai bộ kiểm độc lập, bộ nào báo lỗi mới cũng dừng
  python3 "$C/kiem_story.py" "$1" "$C/mau.json" "$2" > "$T/ks.txt" || true; cat "$T/ks.txt"
  grep -q "KHÔNG LỖI" "$T/ks.txt" || { echo "DỪNG: bộ kiểm cấu trúc thấy lỗi"; return 1; }
  bash "$C/kiem_goi.sh" "$1"
  python3 "$C/kiem_template.py" "$1" "$2" || return 1
  python3 "$C/bo_sua/scripts/kiem_tra_story.py" "$1" --goc "$2" > "$T/kt.txt" 2>&1 || { cat "$T/kt.txt"; echo "DỪNG: bộ soát thứ hai thấy lỗi"; return 1; }
  grep -E "^(CẢNH BÁO|LỖI CŨ)|LỖI, " "$T/kt.txt" | grep -v "chưa cài font" || true; }
doi_chieu() { # $1 = đường dẫn không đuôi
  python3 "$C/xuat_scorm.py" --doi-chieu "$1.story" "$1_SCORM.zip" | tee "$T/dc.txt"; grep -q "^KHỚP" "$T/dc.txt"
  python3 - "$T/kq.json" <<'P'
import json,sys
q=json.load(open(sys.argv[1]));st=q['scorm'].get('cmi.core.lesson_status')
print('Đi hết',len(q['di']),'slide, trạng thái SCORM:',st)
for i,d,t in q['tran']:
    if d>8:print(f'  CẦN XEM slide {i}: chữ tràn {d}px: {t}')
if q['loi'] or st!='completed':sys.exit(f"LỖI khi chạy thử: {q['loi']} {st}")
P
}
chep() { # $1 = thư mục kết quả
  mkdir -p "$1/xem_truoc"; rm -f "$1"/xem_truoc/[0-9]*.png; cp "$ANH"/[0-9]*.png "$1/xem_truoc/"; rm -f "$1"/xem_truoc/lop_*.png; cp "$ANH"/lop_*.png "$1/xem_truoc/" 2>/dev/null || true
  cp "$T/$M.story" "$T/${M}_SCORM.zip" "$1/"; cp "$GOI/bao_cao_chuyen_doi.txt" "$1/${M}_BAO_CAO.txt"; }
