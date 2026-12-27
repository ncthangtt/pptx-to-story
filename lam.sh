#!/bin/bash
# lam.sh <mã bài> <thư mục đầu vào> <thư mục kết quả>
# Dựng .story từ PPTX + kịch bản + ảnh + giọng đọc + template, xuất SCORM từ chính file .story đó, rồi kiểm tra tất cả.
# Nội dung bài lấy theo thứ tự: ke_hoach.json trong thư mục đầu vào; bai/<mã>.py (bài viết tay bằng Python).
# Chưa có cả hai thì máy tạo ke_hoach.json nháp từ PPT rồi DỪNG để người xem lại; muốn dựng luôn từ nháp: NHAP=1.
# NHAP=1    dựng bản nháp dù thiếu ảnh hoặc giọng (ảnh thiếu thành ô xám). Không dùng để nộp.
# Chạy lại khi đã có ảnh, giọng: .story chưa ai sửa thì dựng lại cả bài; đã sửa tay thì chỉ đưa ảnh, giọng mới vào, giữ phần sửa tay.
# DE_LEN=1  bỏ bản .story đã sửa tay trong thư mục kết quả.
set -euo pipefail
[ $# -ge 3 ] || { sed -n '2,9p' "$0"; exit 2; }
C="$(cd "$(dirname "$0")" && pwd)"; M=$1; V="$(cd "$2" && pwd)"; mkdir -p "$3"; R="$(cd "$3" && pwd)"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; export PYTHONDONTWRITEBYTECODE=1 NHAP="${NHAP:-0}"
. "$C/chung.sh"
if [ -f "$R/$M.story" ] && [ "${DE_LEN:-0}" != 1 ]; then
  BC="$R/${M}_BAO_CAO.txt"
  if [ ! -f "$BC" ] || grep -q "^$DAU_SUA" "$BC" || ! grep -q "$(sha256sum "$R/$M.story" | cut -d' ' -f1)" "$BC"; then
    if [ -f "$R/${M}_MOC.json" ]; then
      echo "$M.story đã được sửa sau khi dựng nên không dựng lại, chỉ đưa ảnh và giọng mới vào chính file đó."; rm -rf "$T"; exec bash "$C/sua.sh" "$R/$M.story" "$R" --bo-sung "$V"
    fi
    echo "DỪNG: $R/$M.story đã được sửa sau khi dựng và không còn ${M}_MOC.json nên không biết chỗ nào đã sửa. Dựng lại sẽ mất phần sửa đó."
    echo "Sửa tiếp thì dùng sua.sh (HUONG_DAN.md). Chắc chắn muốn bỏ phần đã sửa thì thêm DE_LEN=1 trước lệnh."; exit 1
  fi
fi
KH="$V/ke_hoach.json"; PY="$C/bai/$M.py"; THEM=""
MON=$(python3 -c "import sys;sys.path.insert(0,'$C');from dung import tim_mon;print(tim_mon(sys.argv[1][:2],sys.argv[1]) or '')" "$M")
python3 "$C/bai_hoc.py" xem "$M" "$V" || true
if [ ! -f "$KH" ] && [ ! -f "$PY" ]; then
  echo "[0/6] Chưa có kế hoạch, tạo bản nháp từ PPT"; python3 "$C/nhap.py" "$V" "$M" ${MON:+"$MON"}
  if [ "$NHAP" != 1 ]; then echo; echo "ĐÃ TẠO NHÁP: $KH"; echo "Đọc phần CẦN XEM LẠI ở trên, sửa file này cho đúng, rồi chạy lại đúng lệnh vừa rồi."; exit 3; fi
fi
if [ -f "$KH" ] && [ -n "$(find "$V/hinh_ve" -maxdepth 1 -name '[!_]*.json' 2>/dev/null)" ]; then
  echo "[Hình] Vẽ các hình mô tả trong hinh_ve/"; python3 "$C/ve_hinh.py" ve "$V" || { echo "DỪNG: sửa các hình trên trong hinh_ve/ rồi chạy lại. Cách viết: VE_HINH.md"; exit 1; }
fi
echo "[1/6] Kiểm đầu vào"
if [ -f "$KH" ]; then
  python3 "$C/kiem_dau_vao.py" "$V" "$KH"
  MON=$(python3 -c "import sys,json;sys.path.insert(0,'$C');from dung import tim_mon;K=json.load(open(sys.argv[1],encoding='utf-8-sig'));print(tim_mon(K['mon'],K['ma']))" "$KH")
  THEM=$(python3 -c "import sys,json;print(' '.join(str(i) for i,s in enumerate(json.load(open(sys.argv[1],encoding='utf-8-sig'))['slide'],1) if s.get('ngoai_ppt')))" "$KH")
else python3 "$C/kiem_dau_vao.py" "$V" "$MON"; fi
KHUON=$(python3 -c "
import sys,json,glob,os
V,k=sys.argv[1:];t=json.load(open(k,encoding='utf-8-sig')).get('template') if os.path.exists(k) else None
print(os.path.join(V,t) if t else (sorted(glob.glob(V+'/T_*.story')) or [''])[0])" "$V" "$KH")
[ -f "$KHUON" ] || { echo "DỪNG: không có template T_*.story trong $V"; exit 1; }
dung() { # $1 = thư mục ảnh thu nhỏ (lần 2 mới có)
  if [ -f "$KH" ]; then python3 "$C/ke_hoach.py" "$KH" "$T/$M.story" "$V" ${1:+"$1"}; else python3 "$PY" "$T/$M.story" "$V" ${1:+"$1"}; fi || return 1; goi_anh "$T/$M"; }
echo "[2/6] Dựng lần 1 để lấy ảnh thu nhỏ"; dung > "$T/lan1.txt" 2>&1 || { cat "$T/lan1.txt"; exit 1; }
echo "[3/6] Dựng lần 2, gắn giọng, xuất SCORM từ .story"; dung "$ANH"
echo "[4/6] Soát .story bằng hai bộ kiểm"; soat "$T/$M.story" "$KHUON"
echo "[5/6] Kiểm font, chính tả, chữ so với PPTX"; python3 "$C/kiem_noi_dung.py" "$T/$M.story" "$V/ppt.pptx" "$MON" "$THEM" | tee "$T/chu.txt"
echo "[6/6] Đối chiếu SCORM với .story và chạy thử"; doi_chieu "$T/$M"
if [ -f "$KH" ]; then node "$C/thu_quiz.js" "$GOI" "$KH"; fi
chep "$R"; cp "$T/${M}_NGUON_ANH.xlsx" "$T/${M}_MOC.json" "$R/"; rm -f "$R/${M}_HINH_VE.html"; [ ! -f "$V/hinh_ve/_DUYET.html" ] || cp "$V/hinh_ve/_DUYET.html" "$R/${M}_HINH_VE.html"; { cat "$T/chu.txt"; grep "chưa có chú thích" "$T/lan1.txt" || true; } > "$R/${M}_KIEM_CHU.txt"; rm -f "$R/${M}_GIONG.txt"; [ ! -f "$T/${M}_GIONG.txt" ] || cp "$T/${M}_GIONG.txt" "$R/"
[ "$NHAP" != 1 ] || echo "BẢN NHÁP (NHAP=1): có thể còn thiếu ảnh hoặc giọng, không dùng để nộp." | tee "$R/BAN_NHAP.txt"
[ "$NHAP" = 1 ] || rm -f "$R/BAN_NHAP.txt"
[ ! -f "$KH" ] || python3 "$C/can_thiet_ke.py" "$V" "$R/${M}_CAN_THIET_KE.docx" || true
echo "XONG: $R"
echo "Việc còn lại của người: mở ảnh trong $R/xem_truoc/ xem từng slide, rồi mở .story bằng Storyline 360 để kiểm và publish."
