#!/usr/bin/env python3
"""Tự kiểm bộ script trên bài mẫu đi kèm (assets/bai_mau). Chạy sau khi sửa script, hoặc khi nghi skill chép thiếu file.

    python tu_kiem.py            chừng nửa phút, làm trong thư mục tạm rồi tự xoá
    python tu_kiem.py --giu DIR   giữ lại file sinh ra để xem

Slide câu hỏi và lỗi tắt tiếng ở đây là giả lập trên bản sao. Đạt hết vẫn chưa thay được bước mở file trong Storyline.
Mã thoát 1 nếu có mục HỎNG. BỎ QUA là máy thiếu thứ cần để thử mục đó, không phải lỗi của skill.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from story_io import Goi, chay, con, ds_slide
from story_vat import chu_cua, ds_trigger, ds_vat, loi_giang

DAY = Path(__file__).resolve().parent
MAU = DAY.parent / "assets" / "bai_mau"


class BoQua(Exception):
    pass


class Thu:
    def __init__(self, d):
        self.d = d

    def goi(self, script, *a):
        r = subprocess.run([sys.executable, str(DAY / script), *map(str, a)], cwd=self.d, capture_output=True, timeout=180, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        return r.returncode, (r.stdout + r.stderr).decode("utf-8", "replace")

    def viec(self, ten, bai, viec, *them):
        (self.d / (ten + ".json")).write_text(json.dumps(viec, ensure_ascii=False), encoding="utf-8")
        return self.goi("sua_story.py", bai, "--viec", ten + ".json", "--xem", "xem_" + ten, *them)

    def bien(self, ra, ham):
        """Bản sao của bài đã dựng, sửa thẳng XML để giả lập một tình huống."""
        with Goi(self.d / "bai.story") as g:
            ham(g)
            g.luu(self.d / ra)


def can(dk, noi, ra=""):
    if not dk:
        raise AssertionError(noi + ("\n" + ra[-1200:] if ra else ""))


# ================================================================ các mục thử, chạy sau khi đã dựng bai.story
def thu_soat(t):
    "soát và khớp lời bài vừa dựng"
    ma, ra = t.goi("kiem_tra_story.py", "bai.story", "--ke-hoach", MAU / "ke_hoach.json")
    can(ma == 0 and "0 LỖI" in ra and "không còn dòng" not in ra, "bài mẫu phải sạch lỗi", ra)
    ma, ra = t.goi("khop_loi.py", "bai.story")
    can(ma == 0 and "đạt" in ra, "chữ của bài mẫu phải khớp lời", ra)


def thu_ke_hoach(t):
    "mất chữ so với kế hoạch thì báo"
    ma, ra = t.viec("kh", "bai.story", [{"lam": "chu", "slide": 2, "vat": "Nội dung", "text": "Chữ khác\nhẳn đi"}], "--ra", "kh.story")
    can(ma == 0, "sửa chữ phải được", ra)
    ma, ra = t.goi("kiem_tra_story.py", "kh.story", "--ke-hoach", MAU / "ke_hoach.json")
    can("không còn dòng" in ra, "phải báo dòng bị mất", ra)


def thu_moc(t):
    "chữ hiện lệch lời: phát hiện rồi dời lại"
    ma, ra = t.viec("moc", "bai.story", [{"lam": "moc", "slide": 2, "vat": "Nội dung", "bat_dau": [700, 11000]}], "--ra", "lech.story")
    can(ma == 0, "dời mốc phải được", ra)
    ma, ra = t.goi("khop_loi.py", "lech.story")
    can(ma == 1 and "MUỘN" in ra, "phải thấy chữ MUỘN", ra)
    ma, ra = t.goi("khop_loi.py", "lech.story", "--sua", "khop.story")
    can(ma == 0, "--sua phải dời được", ra)
    ma, ra = t.goi("khop_loi.py", "khop.story")
    can(ma == 0, "dời xong phải hết lệch", ra)


def thu_khop_mot_phan(t):
    "dòng chỉ khớp một phần thì --sua nói là chưa dời"
    ma, ra = t.viec("phan", "bai.story", [{"lam": "chu", "slide": 2, "vat": "Nội dung", "text": "Tam giác đều\nBiết góc B lấy theo hình"},
                                          ], "--ra", "phan0.story")
    can(ma == 0, "sửa chữ phải được", ra)
    ma, ra = t.viec("phan2", "phan0.story", [{"lam": "moc", "slide": 2, "vat": "Nội dung", "bat_dau": [700, 11000]}], "--ra", "phan.story")
    can(ma == 0, "dời mốc phải được", ra)
    ma, ra = t.goi("khop_loi.py", "phan.story", "--sua", "phan_khop.story")
    can(ma == 1 and "CHƯA DỜI" in ra, "phải in CHƯA DỜI", ra)


def thu_khung(t):
    "đọc đúng cỡ khung khi vật trên slide mang cỡ khác"
    from story_vat import khung_slide
    def doi(g):
        for s in ds_slide(g):
            for x in g.sua(s.part).iter("{*}sldSz"):
                x.set("w", "720")
                x.set("h", "540")
    t.bien("khung.story", doi)
    with Goi(t.d / "khung.story") as g:
        can(khung_slide(g) == (1920.0, 1080.0), "cỡ khung đọc ra %s" % (khung_slide(g),))
    ma, ra = t.goi("kiem_tra_story.py", "khung.story", "--day-du")
    can("kéo giãn" in ra, "phải cảnh báo vật sẽ bị kéo giãn", ra)


def thu_cau_hoi(t):
    "slide câu hỏi chấm điểm không bị sửa lén"
    def hoi(g):
        d = next(d for _, _, d in ds_trigger(g.sua(ds_slide(g)[1].part)))
        d.set("action", "submitInteraction")
    t.bien("hoi.story", hoi)
    ma, ra = t.viec("hoi1", "hoi.story", [{"lam": "chu", "slide": 2, "vat": "Nội dung", "text": "a"}], "--thu")
    can(ma == 2 and "Form View" in ra, "việc chu phải bị chặn", ra)
    ma, ra = t.viec("hoi2", "hoi.story", [{"lam": "thay", "slide": 2, "tim": "góc", "bang": "GÓC"}], "--thu")
    can(ma == 2 and "Form View" in ra, "việc thay trên slide đó phải bị chặn", ra)
    ma, ra = t.viec("hoi3", "hoi.story", [{"lam": "thay", "tim": "am giác", "bang": "AM GIÁC"}], "--thu")
    can(ma == 0 and "CHƯA thay" in ra and "slide 3:" in ra and "slide 2: " not in ra.split("CẢNH BÁO")[0], "thay cả bài phải chừa slide câu hỏi và báo", ra)


def thu_xoa_cau_hoi(t):
    "không xoá vật trên slide câu hỏi, cả khi sửa lẫn khi dựng"
    def hoi(g):
        next(d for _, _, d in ds_trigger(g.sua(ds_slide(g)[1].part))).set("action", "submitInteraction")
    t.bien("hoi.story", hoi)
    ma, ra = t.viec("xoa", "hoi.story", [{"lam": "xoa", "slide": 2, "vat": "Nội dung"}], "--thu")
    can(ma == 2 and "chấm điểm" in ra, "việc xoa phải bị chặn", ra)
    ma, ra = t.viec("xoa3", "hoi.story", [{"lam": "xoa", "slide": 3, "vat": "Tiêu đề"}], "--thu")
    can(ma == 0, "slide thường vẫn xoá được", ra)
    (t.d / "kh.json").write_text(json.dumps({"template": "hoi.story", "slide": [{"ten": "A", "slide_mau": 2, "xoa": ["Nội dung"], "doi_tuong": []}]}), encoding="utf-8")
    ma, ra = t.goi("dung_story.py", "kh.json", "--ra", "a.story", "--xem", "xem_a")
    can(ma != 0 and "có thể thuộc phần câu hỏi" in ra, "xoa trong kế hoạch phải bị chặn", ra)


def thu_tim_rong(t):
    "tìm chuỗi rỗng thì báo lỗi, không treo"
    for i, x in enumerate(({"tim": "", "bang": ""}, {"tim": " ", "bang": "x"}, {"tim": "góc", "bang": None})):
        ma, ra = t.viec("rong%d" % i, "bai.story", [dict(x, lam="thay")], "--thu")
        can(ma == 2 and "khác rỗng" in ra, "phải báo lỗi với %s" % x, ra)
    ma, ra = t.viec("bo", "bai.story", [{"lam": "thay", "tim": "vuông ", "bang": ""}], "--thu")
    can(ma == 0, "thay bằng chuỗi rỗng để bỏ cụm chữ vẫn phải được", ra)


def thu_doc_pptx(t):
    "toạ độ PowerPoint theo khung template"
    R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    ns = 'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="%s"' % R
    with zipfile.ZipFile(t.d / "a.pptx", "w") as z:
        z.writestr("ppt/presentation.xml", '<p:presentation %s><p:sldIdLst><p:sldId id="256" r:id="rId1"/></p:sldIdLst><p:sldSz cx="12192000" cy="6858000"/></p:presentation>' % ns)
        z.writestr("ppt/_rels/presentation.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="%s/slide" Target="slides/slide1.xml"/></Relationships>' % R)
        z.writestr("ppt/slides/slide1.xml", '<p:sld %s><p:cSld><p:spTree><p:sp><p:nvSpPr><p:cNvPr id="2" name="a"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="6096000" y="3429000"/>'
                   '<a:ext cx="3048000" cy="1714500"/></a:xfrm></p:spPr><p:txBody><a:p><a:r><a:t>Chữ thử</a:t></a:r></a:p></p:txBody></p:sp></p:spTree></p:cSld></p:sld>' % ns)
    for them, vt in (((), "l=540 t=304 r=810 b=456"), (("--khung", "bai.story"), "l=960 t=540 r=1440 b=810"), (("--khung", "1920x1080"), "l=960 t=540 r=1440 b=810")):
        ma, ra = t.goi("doc_nguon.py", "a.pptx", "--ra", "nguon", *them)
        s = (t.d / "nguon" / "a_pptx.md").read_text(encoding="utf-8") if ma == 0 else ""
        can(vt in s, "%s phải ra %s" % (" ".join(them) or "mặc định", vt), ra + s)


def thu_vat_quen_slide(t):
    "có vat mà quên slide thì dừng"
    ma, ra = t.viec("quen", "bai.story", [{"lam": "thay", "vat": "Tiêu đề", "tim": "góc", "bang": "x"}], "--thu")
    can(ma == 2 and "phải có \"slide\"" in ra, "phải dừng", ra)


def thu_loi_cu(t):
    "--goc không che lỗi có sẵn"
    def tat(g):
        s = ds_slide(g)[1]
        con(loi_giang(g, s.part)[0]["vat"], "sndProps").set("mute", "true")
        g.sua(s.part)
    t.bien("tat.story", tat)
    shutil.copy(t.d / "tat.story", t.d / "tat2.story")
    ma, ra = t.goi("kiem_tra_story.py", "tat2.story", "--goc", "tat.story")
    can(ma == 0 and "LỖI CŨ" in ra and "tắt tiếng" in ra, "phải in LỖI CŨ", ra)
    ma, ra = t.goi("kiem_tra_story.py", "tat2.story")
    can(ma == 1, "không có --goc thì phải là LỖI", ra)


def thu_ghi_de(t):
    "không ghi đè bản đã chỉnh tay"
    shutil.copy(t.d / "bai.story", t.d / "tay.story")
    cu = (t.d / "tay.story").read_bytes()
    ma, ra = t.goi("sua_story.py", "bai.story", "--tieu-de", "X", "--ra", "tay.story", "--xem", "xem_tay")
    can(ma == 2 and "chỉnh tay" in ra and (t.d / "tay.story").read_bytes() == cu, "phải dừng và giữ nguyên file", ra)
    ma, ra = t.goi("sua_story.py", "bai.story", "--tieu-de", "X", "--ra", "tay.story", "--xem", "xem_tay", "--ghi-de")
    can(ma == 0 and list((t.d / "_sao_luu").glob("tay_*.story")), "--ghi-de phải ghi được và có sao lưu", ra)


def thu_audio_moi(t):
    "thay lời giảng có phụ đề mới"
    d = t.d / "am"
    d.mkdir()
    (d / "moi.mp3").write_bytes((MAU / "audio" / "loi02.mp3").read_bytes() + b"\0" * 32)
    (d / "moi.vtt").write_text("WEBVTT\n\n00:00:01.000 --> 00:00:03.000\nCâu hoàn toàn mới.\n", encoding="utf-8")
    ma, ra = t.viec("am", "bai.story", [{"lam": "audio", "slide": 3, "file": "am/moi.mp3"}], "--ra", "am.story")
    can(ma == 0, "thêm audio phải được", ra)
    with Goi(t.d / "am.story") as g:
        can("hoàn toàn mới" in str([x["cau"] for x in loi_giang(g, ds_slide(g)[2].part)]), "phụ đề mới phải nằm trong bài")


def thu_doc_word(t):
    "đọc Word: mũ góc, Text Box, đoạn đã dời"
    m = lambda c, s: "<m:oMath><m:acc><m:accPr><m:chr m:val=\"%s\"/></m:accPr><m:e><m:r><m:t>%s</m:t></m:r></m:e></m:acc></m:oMath>" % (c, s)
    p = lambda s: "<w:p>%s</w:p>" % s
    r = lambda s: "<w:r><w:t>%s</w:t></w:r>" % s
    hop = lambda s: ("<w:r><mc:AlternateContent><mc:Choice Requires=\"wps\"><w:drawing><wps:txbx><w:txbxContent>{0}</w:txbxContent></wps:txbx></w:drawing></mc:Choice>"
                     "<mc:Fallback><w:pict><w:txbxContent>{0}</w:txbxContent></w:pict></mc:Fallback></mc:AlternateContent></w:r>").format(p(r(s)))
    x = ("<w:document xmlns:w=\"http://schemas.openxmlformats.org/wordprocessingml/2006/main\" xmlns:mc=\"http://schemas.openxmlformats.org/markup-compatibility/2006\" "
         "xmlns:wps=\"http://schemas.microsoft.com/office/word/2010/wordprocessingShape\" xmlns:m=\"http://schemas.openxmlformats.org/officeDocument/2006/math\"><w:body>"
         + p(m("\u0302", "ABC") + m("\u23dc", "AB") + m("\u0303", "x")) + p(hop("Chữ trong hộp")) + "<w:tbl><w:tr><w:tc>" + p(r("Ô") + hop("Hộp trong bảng")) + "</w:tc></w:tr></w:tbl>"
         + p("<w:moveTo>" + r("Đoạn đã dời") + "</w:moveTo>") + "</w:body></w:document>")
    with zipfile.ZipFile(t.d / "kb.docx", "w") as z:
        z.writestr("word/document.xml", x)
    ma, ra = t.goi("doc_nguon.py", "kb.docx", "--ra", "nguon")
    s = (t.d / "nguon" / "kb_docx.md").read_text(encoding="utf-8") if ma == 0 else ""
    for c in ("hat{ABC}", "cung{AB}", "[khung chữ: Chữ trong hộp]", "Hộp trong bảng", "Đoạn đã dời", "U+0303", "CẦN XEM"):
        can(c in s, "thiếu %s" % c, ra + s)
    can(s.count("Hộp trong bảng") == 1 and s.count("Chữ trong hộp") == 1, "chữ trong hộp không được lặp", s)


def thu_so(t):
    "đọc số thành chữ"
    from moc_audio import tach_tu
    for so, doc in (("1945", "một nghìn chín trăm bốn mươi lăm"), ("2005", "hai nghìn không trăm linh năm"), ("2010", "hai nghìn không trăm mười"), ("2000", "hai nghìn"),
                    ("10.000", "mười nghìn"), ("1.500.000", "một triệu năm trăm nghìn"), ("20", "hai mươi"), ("007", "không không bảy"), ("2,5", "hai năm")):
        can(" ".join(tach_tu(so)) == doc, "%s đọc thành '%s'" % (so, " ".join(tach_tu(so))))


def thu_cong_thuc(t):
    "dàn công thức có mũ góc, cung, căn, phân số"
    from bo_cuc import LoiKyPhap, dan_cong_thuc, tim_font
    thieu, bo = tim_font("Cambria Math").thay, []
    for s in ("hat{ABC} = 60°", "hat{ACB} = 90° − 60° = 30°", "{a|b} = c + d", "hat{A}", "cung{AB}", "vec{F} = −kvec{x}", "T = 2π√{{l|g}}", "bar{v}"):
        try:
            manh, o = dan_cong_thuc(s, tim_font("Cambria Math"), 20, 300, 300)
        except LoiKyPhap as e:
            if thieu and "Cài Cambria Math" in str(e):
                bo.append(s)
                continue
            raise
        can(manh and o[2] > o[0] and o[3] > o[1], "không dàn được " + s)
        for m in manh:
            if m["the"] == "textBox":
                chu = "".join(x["chu"] for x in m["khoi"][0])
                rong = sum(tim_font(x["font"], x["dam"], x["nghieng"]).rong(x["chu"], x["pt"]) for x in m["khoi"][0])
                can(chu == chu.strip() and rong + 4 <= m["r"] - m["l"], "khung quá hẹp cho '%s' trong %s" % (chu, s))
    with Goi(t.d / "bai.story") as g:
        can(any(chu_cua(e).strip() in ("^", "\u02c6") for e in ds_vat(g.cay(ds_slide(g)[1].part))), "dấu mũ góc phải nằm trong bài mẫu")
    if bo:
        raise BoQua("máy chưa có font Cambria Math nên chưa thử được %s, phần còn lại đạt. Cài font đó rồi chạy lại" % ", ".join(bo))


def main():
    ap = argparse.ArgumentParser(description="Tự kiểm bộ script trên bài mẫu")
    ap.add_argument("--giu", metavar="THU_MUC", help="giữ file sinh ra ở đây")
    a = ap.parse_args()
    thu = [f for k, f in globals().items() if k.startswith("thu_") and callable(f)]
    d = Path(a.giu or tempfile.mkdtemp(prefix="storyline_tu_kiem_")).resolve()
    d.mkdir(parents=True, exist_ok=True)
    if any(d.iterdir()):
        ap.error("%s phải là thư mục trống" % d)
    hong = qua = 0
    try:
        t = Thu(d)
        ma, ra = t.goi("dung_story.py", MAU / "ke_hoach.json", "--ra", d / "bai.story", "--xem", d / "xem")
        print("%-6s dựng bài mẫu từ kế hoạch" % ("HỎNG" if ma else "ĐẠT"))
        if ma:
            print(ra[-2500:])
            return 1

        def mot(f):
            # mỗi mục một thư mục riêng, để chạy song song không giẫm lên nhau
            r = d / f.__name__
            r.mkdir()
            shutil.copy(d / "bai.story", r / "bai.story")
            try:
                f(Thu(r))
            except BoQua as e:
                return e
            except Exception as e:                     # một mục hỏng không được chặn các mục còn lại
                return "%s: %s" % (type(e).__name__, e)
        with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
            for f, loi in zip(thu, ex.map(mot, thu)):
                bo = isinstance(loi, BoQua)
                loi, qua = loi and str(loi), qua + bo
                hong += bool(loi) and not bo
                print("%-6s %s%s" % ("BỎ QUA" if bo else "HỎNG" if loi else "ĐẠT", f.__doc__, "\n       " + loi.replace("\n", "\n       ") if loi else ""))
    finally:
        if not a.giu:
            shutil.rmtree(d, ignore_errors=True)
    print("%d mục, %d HỎNG%s." % (len(thu) + 1, hong, ", %d BỎ QUA" % qua if qua else ""))
    return 1 if hong else 0


if __name__ == "__main__":
    chay(main)
