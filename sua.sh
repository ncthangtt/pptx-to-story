#!/bin/bash
# sua.sh <bai.story> <thư mục kết quả> <viec.json> [ppt.pptx]     sửa theo danh sách việc
# sua.sh <bai.story> <thư mục kết quả> --khop [viec.json]         dời chữ, hình cho khớp giọng đọc (viec.json làm trước nếu có)
# sua.sh <bai.story> <thư mục kết quả> --bo-sung <thư mục đầu vào>  đưa ảnh, giọng mới vào file .story đang có, giữ chỗ người dùng đã sửa tay
# Sửa xong thì soát bằng hai bộ kiểm, xuất lại SCORM từ chính file .story mới và chụp ảnh từng slide.
# Bản cũ trong thư mục kết quả được giữ ở _sao_luu. Có bước hỏng thì dừng, không đụng tới bản cũ.
set -euo pipefail
C="$(cd "$(dirname "$0")" && pwd)"; S="$C/bo_sua/scripts"; GOC="$(realpath "$1")"; mkdir -p "$2"; R="$(cd "$2" && pwd)"; M="$(basename "$GOC" .story)"
VIEC="$3"; KHOP=0; PPT="${4:-}"; BS=""; if [ "$VIEC" = --bo-sung ]; then BS="$(cd "$4" && pwd)"; VIEC=""; PPT="$BS/ppt.pptx"; [ -f "$PPT" ] || PPT=""; fi; if [ "$VIEC" = --khop ]; then KHOP=1; VIEC="${4:-}"; PPT=""; fi
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; export PYTHONDONTWRITEBYTECODE=1
. "$C/chung.sh"
MOI="$GOC"; MOC="$(dirname "$GOC")/${M}_MOC.json"; [ -f "$MOC" ] || MOC="$R/${M}_MOC.json"
if [ -n "$BS" ]; then
  echo "[1] Đưa ảnh và giọng mới vào $M.story"; mkdir "$T/c"; MA=0; python3 "$C/bo_sung.py" "$GOC" "$BS" "$MOC" "$T/c/$M.story" "$T/${M}_MOC.json" > "$T/bs.txt" 2>&1 || MA=$?
  cat "$T/bs.txt"; [ $MA != 5 ] || exit 0; [ $MA = 0 ] || { echo "DỪNG: bản cũ còn nguyên"; exit 1; }; MOI="$T/c/$M.story"
fi
if [ -n "$VIEC" ]; then
  echo "[1] Sửa theo $(basename "$VIEC")"; mkdir "$T/a"
  NUT=$(grep -qE '"(xoa_slide|nhan_ban)"' "$VIEC" && echo --nut || true)   # thêm, bớt slide thì phải nối lại nút
  python3 "$S/sua_story.py" "$GOC" --viec "$VIEC" --ra "$T/a/$M.story" --xem "$T/xem" $NUT > "$T/sua.txt" 2>&1 || { cat "$T/sua.txt"; echo "DỪNG: sửa không được, bản cũ còn nguyên"; exit 1; }
  sed '/^Ảnh xem trước/,$d' "$T/sua.txt"; [ -f "$T/a/$M.story" ] || { echo "Không có gì thay đổi."; exit 0; }; MOI="$T/a/$M.story"
fi
if [ $KHOP = 1 ]; then
  echo "[2] So lúc chữ hiện với giọng đọc"; mkdir "$T/b"
  python3 "$S/khop_loi.py" "$MOI" --chi-loi --sua "$T/b/$M.story" > "$T/khop.txt" 2>&1 || true
  cat "$T/khop.txt"; if grep -q "^Traceback" "$T/khop.txt"; then exit 1; fi
  if [ -f "$T/b/$M.story" ]; then MOI="$T/b/$M.story"; elif [ "$MOI" = "$GOC" ]; then echo "Không dời mốc nào, bản cũ giữ nguyên."; exit 0; fi
fi
cp "$MOI" "$T/$M.story"
echo "[3] Soát .story bằng hai bộ kiểm"; soat "$T/$M.story" "$GOC"
if [ -n "$PPT" ]; then
  KH="$(dirname "$PPT")/ke_hoach.json"
  MON=$(python3 -c "import sys;sys.path.insert(0,'$C');from dung import tim_mon;print(tim_mon(sys.argv[1][:2],sys.argv[1]) or '')" "$M")
  THEM=""; [ ! -f "$KH" ] || THEM=$(python3 -c "import sys,json;print(' '.join(str(i) for i,s in enumerate(json.load(open(sys.argv[1],encoding='utf-8-sig'))['slide'],1) if s.get('ngoai_ppt')))" "$KH")
  if [ -n "$MON" ]; then python3 "$C/kiem_noi_dung.py" "$T/$M.story" "$PPT" "$MON" "$THEM"; else echo "Không so chữ với PPT: tên file không bắt đầu bằng mã môn và lớp đã khai"; fi
fi
echo "[4] Xuất SCORM từ .story mới, chạy thử"; goi_anh "$T/$M" > /dev/null; doi_chieu "$T/$M"
SHA_CU=$(sha256sum "$GOC" | cut -d' ' -f1); SL="$R/_sao_luu/$(date +%Y%m%d-%H%M%S)"
CU=""; if [ -f "$R/${M}_BAO_CAO.txt" ]; then CU=$(sed -n "/^$DAU_SUA/,\$p" "$R/${M}_BAO_CAO.txt"); fi   # giữ nhật ký các lần sửa trước
for f in "$M.story" "${M}_SCORM.zip" "${M}_BAO_CAO.txt" "${M}_MOC.json"; do if [ -f "$R/$f" ]; then mkdir -p "$SL"; cp "$R/$f" "$SL/"; fi; done
chep "$R"; if [ -f "$T/${M}_MOC.json" ]; then cp "$T/${M}_MOC.json" "$R/"; elif [ -f "$MOC" ] && [ "$MOC" != "$R/${M}_MOC.json" ]; then cp "$MOC" "$R/"; fi
{ echo; [ -z "$CU" ] || { echo "$CU"; echo; }
  echo "$DAU_SUA: $(TZ=Asia/Ho_Chi_Minh date '+%d/%m/%Y %H:%M')"; echo "Sửa từ $M.story có SHA-256 $SHA_CU"
  [ ! -f "$T/sua.txt" ] || sed '/^Ảnh xem trước/,$d' "$T/sua.txt"
  [ ! -f "$T/bs.txt" ] || cat "$T/bs.txt"
  [ ! -f "$T/khop.txt" ] || grep -E "mốc .* -> |^CHƯA DỜI" "$T/khop.txt" || true; } >> "$R/${M}_BAO_CAO.txt"
[ ! -d "$SL" ] || echo "Bản cũ: $SL"
CC=$(sed -n '/^CHƯA CHUYỂN/,/^$/p' "$R/${M}_BAO_CAO.txt"); echo "$CC" | grep -q "(không có)" || echo "SCORM còn thiếu so với .story: $CC"
if [ -n "$BS" ]; then CT=0; python3 "$C/can_thiet_ke.py" "$BS" "$R/${M}_CAN_THIET_KE.docx" || CT=$?; if [ $CT = 5 ] && [ -f "$R/BAN_NHAP.txt" ]; then rm "$R/BAN_NHAP.txt"; echo "Không còn là bản nháp. Trước khi nộp vẫn phải xem lại các chỗ XEM LẠI ở trên."; fi; fi
echo "XONG: $R"
