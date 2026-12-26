#!/usr/bin/env python3
"""Xem máy này đã đủ đồ để làm việc với file .story chưa, thiếu gì thì in đúng lệnh cài.

    python kiem_tra_may.py                    xem thư viện, ffmpeg, Storyline, font
    python kiem_tra_may.py bai.story          như trên, rồi chạy thử cả chuỗi trên một bản sao tạm của file này

Chạy thử gồm: mở, đọc, lưu lại không đổi, thêm một slide, vẽ xem trước, soát. File của bạn chỉ được đọc; bản tạm xoá ngay sau khi xong.
Nên chạy một lần khi mới cài skill, khi đổi máy, hoặc khi Storyline lên bản mới.
Mã thoát 0 là dùng được, 1 là còn thiếu thứ bắt buộc hoặc chạy thử có lỗi.
"""
import argparse
import contextlib
import importlib.util
import io
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

for _f in (sys.stdout, sys.stderr):
    if hasattr(_f, "reconfigure"):
        _f.reconfigure(encoding="utf-8", errors="replace")

BAT_BUOC = [("lxml", "lxml", "đọc và ghi file .story"), ("PIL", "pillow", "đo chữ, vẽ ảnh xem trước"), ("fontTools", "fonttools", "đọc font")]
TUY_CHON = [("openpyxl", "openpyxl", "đọc kịch bản Excel"),
            ("faster_whisper", "faster-whisper", "tự nghe lời giảng; không có thì lấy lời từ phụ đề mà Storyline tạo")]


def dong(dau, ten, them=""):
    print("  %-10s %-22s %s" % (dau, ten, them))


def tim_storyline():
    """[(đường dẫn, phiên bản)] của các bản Storyline đã cài trên Windows."""
    ra = []
    for goc in {os.environ.get(k) for k in ("ProgramFiles", "ProgramFiles(x86)", "ProgramW6432")} - {None}:
        for p in Path(goc).glob("Articulate/*/Storyline*/Storyline.exe"):
            r = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-Item -LiteralPath '%s').VersionInfo.FileVersion" % str(p).replace("'", "''")],
                               capture_output=True, text=True)
            ra.append((p, r.stdout.strip() or "?"))
    return sorted(set(ra))


def may():
    """Trả về (thiếu thứ bắt buộc không, các lệnh nên chạy)."""
    thieu, lenh, py = False, [], "python" if os.name == "nt" else "python3"
    print("Máy: %s %s, Python %s" % (platform.system(), platform.release(), platform.python_version()))
    if sys.version_info < (3, 9):
        thieu = True
        dong("THIẾU", "Python 3.9 trở lên", "đang dùng bản %s" % platform.python_version())
    can = [(m, p, v) for m, p, v in BAT_BUOC if importlib.util.find_spec(m) is None]
    for m, p, v in BAT_BUOC:
        dong("THIẾU" if (m, p, v) in can else "có", p, v)
    if can:
        thieu = True
        lenh.append("%s -m pip install %s" % (py, " ".join(p for _, p, _ in can)))
    them = [p for m, p, _ in TUY_CHON if importlib.util.find_spec(m) is None]
    for m, p, v in TUY_CHON:
        dong("không có" if p in them else "có", p, v + (" (không bắt buộc)" if p in them else ""))
    for t in ("ffmpeg",):
        dong("có" if shutil.which(t) else "không có", t, "cắt audio, đổi wav/m4a sang mp3" + ("" if shutil.which(t) else " (không bắt buộc)"))
    if not shutil.which("ffmpeg"):
        lenh.append({"Windows": "winget install Gyan.FFmpeg", "Darwin": "brew install ffmpeg"}.get(platform.system(), "sudo apt install ffmpeg") + "      (khi cần cắt hoặc đổi định dạng audio)")
    if them:
        lenh.append("%s -m pip install %s      (khi cần)" % (py, " ".join(them)))
    if os.name == "nt":
        ds = tim_storyline()
        for p, v in ds:
            dong("có", "Storyline %s" % v, str(p))
        if not ds:
            dong("không thấy", "Articulate Storyline", "vẫn tạo và sửa được file .story, nhưng phải mở thử trên máy có Storyline trước khi giao")
    else:
        dong("không có", "Articulate Storyline", "chỉ chạy trên Windows; vẫn tạo và sửa được file, mở thử trên máy Windows trước khi giao")
    return thieu, lenh


def font_can(ten):
    from bo_cuc import tim_font
    thieu = sorted(t for t in ten if tim_font(t).thay)
    dong("THIẾU" if thieu else "có", "font", ", ".join(thieu) + ": cài vào máy này, nếu không số đo chữ chỉ gần đúng và Storyline cũng thay bằng font khác" if thieu else ", ".join(sorted(ten)))
    return thieu


def chay_thu(tep):
    """Chạy cả chuỗi trên một bản sao tạm. Trả về danh sách lỗi."""
    import kiem_tra_story
    from story_io import Goi, ds_slide, nhan_ban
    from story_vat import ds_vat, khung_slide, tao_chu, them_vat, do_dai, chu_cua, chu_de, khoi_cua, ten_font
    from ve_story import Ve
    loi, im = [], io.StringIO()
    with tempfile.TemporaryDirectory(prefix="storyline_") as tam:
        tam = Path(tam)
        with Goi(tep) as g:
            ds, khung = ds_slide(g), khung_slide(g)
            font = set()
            for s in ds:
                goc = g.cay(s.part)
                cd = chu_de(g, goc)
                font |= {ten_font(m["kieu"]["FontFamily"], cd) for e in ds_vat(goc) for k in khoi_cua(e) for m in k["manh"] if m["kieu"].get("FontFamily") and m["chu"].strip()}
            dong("có", "đọc file", "%d slide, khung %g x %g" % (len(ds), khung[0], khung[1]))
            font_can(font or {"Arial"})
            with contextlib.redirect_stdout(im):
                g.luu(tam / "y_nguyen.story")
        with Goi(tep) as a, Goi(tam / "y_nguyen.story") as b:
            khac = [t for t in a.ten_part() if not b.co(t) or a.doc(t) != b.doc(t)] + [t for t in b.ten_part() if not a.co(t)]
        dong("LỖI" if khac else "có", "lưu lại y nguyên", "%d phần bị khác: %s" % (len(khac), ", ".join(khac[:3])) if khac else "")
        loi += ["lưu lại không giống file gốc"] if khac else []
        with contextlib.redirect_stdout(im):
            ma = kiem_tra_story.kiem_tra(tep)
        dau = [x for x in im.getvalue().split("\n") if x.startswith("LỖI")]
        dong("LỖI" if ma else "có", "bộ soát đọc đúng", "file gốc của Storyline mà bị báo %d LỖI: script đang hiểu khác bản Storyline này, xem references/xml-story.md" % len(dau) if ma else "file gốc 0 LỖI")
        for x in dau[:4]:
            print("               " + x[:200])
        loi += ["bộ soát báo lỗi trên file gốc"] if ma else []
        with Goi(tep) as g, contextlib.redirect_stdout(im):
            moi = nhan_ban(g, ds_slide(g)[0])
            goc = g.sua(moi.part)
            goc.set("name", "Chạy thử")
            khoi = [{"can": "trai", "gian_dong": None, "manh": [{"chu": "Chạy thử: dao động điều hoà ạ ộ ữ", "font": "Arial", "pt": 20, "dam": False, "nghieng": False, "mau": "#000000"}]}]
            them_vat(goc, tao_chu("Chạy thử", (90, 90, 690, 130), khung, khoi, 540 / khung[1], 0, do_dai(goc), True))
            so = Ve(g, 0.5).slide(moi.part).size
            thu = g.luu(tam / "thu.story")
        im2 = io.StringIO()
        with contextlib.redirect_stdout(im2):
            ma2 = kiem_tra_story.kiem_tra(thu, tep)
        with Goi(thu) as g:
            thay = any(chu_cua(e).startswith("Chạy thử") for s in ds_slide(g) if s.ten == "Chạy thử" for e in ds_vat(g.cay(s.part)))
        ok = not ma2 and thay
        dong("có" if ok else "LỖI", "thêm slide, vẽ, soát", "ảnh xem trước %d x %d" % so if ok else "")
        if not ok:
            loi.append("thêm slide thử không đạt")
            print("               " + "\n               ".join(x[:200] for x in im2.getvalue().split("\n") if x.startswith("LỖI"))[:1200])
    return loi


def main():
    ap = argparse.ArgumentParser(description="Kiểm tra máy trước khi dùng skill", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("\n", 1)[1])
    ap.add_argument("story", nargs="?")
    a = ap.parse_args()
    thieu, lenh = may()
    loi = []
    if a.story and not thieu:
        if not Path(a.story).is_file():
            print("LỖI: không thấy %s" % a.story)
            return 1
        print("Chạy thử trên bản sao của %s:" % Path(a.story).name)
        loi = chay_thu(a.story)
    if lenh:
        print("\nLệnh cài phần còn thiếu:")
        for x in lenh:
            print("  " + x)
    print("\n" + ("CHƯA DÙNG ĐƯỢC: còn thiếu thứ bắt buộc ở trên." if thieu else "CÓ LỖI: " + "; ".join(loi) if loi else "Dùng được."
                  + ("" if a.story else " Chạy lại kèm một file .story của bạn để thử cả chuỗi.")))
    return 1 if thieu or loi else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:                             # cả thư viện của skill cũng có thể chưa nạp được
        print("LỖI: %s: %s" % (type(e).__name__, re.sub(r"\s+", " ", str(e))))
        sys.exit(1)
