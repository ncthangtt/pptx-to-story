#!/usr/bin/env python3
"""Sửa nhiều chỗ trong một file .story cùng lúc: chữ, tên slide, mốc hiện, font, ảnh, nút, lời giảng, Notes. File gốc không bị đụng tới.

    python sua_story.py bai.story --ra bai_moi.story --ten-theo-tieu-de          đặt tên slide theo tiêu đề đang có trên slide
    python sua_story.py bai.story --ra bai_moi.story --nut                       mũi tên tới/lùi thành "slide kế tiếp / slide trước"
    python sua_story.py bai.story --ra bai_moi.story --doi-font "Open Sans=Arial"  thay font cả bài (khai nhiều lần được)
    python sua_story.py bai.story --ra bai_moi.story --tieu-de "Bài 6: ..."       đổi tên bài trên khung phát
    python sua_story.py bai.story --ra bai_moi.story --viec viec.json            danh sách việc, xem dưới
Thêm --thu để chỉ in ra sẽ đổi gì, chưa ghi file. Các tuỳ chọn trên dùng chung một lần được.

viec.json là danh sách; "slide" là số thứ tự hoặc tên, "vat" là #số (theo doc_story.py), tên trên Timeline, hoặc chính dòng chữ; thời gian tính bằng mili giây:
    {"lam": "thay", "tim": "kiên", "bang": "kiện", "slide": 5}                    thay một cụm chữ, định dạng giữ nguyên; bỏ "slide" là cả bài.
                                                                                   Có "vat" thì phải có "slide"
    {"lam": "chu", "slide": 5, "vat": "#5", "text": "Đoạn **đậm** và $f_0$"}       thay cả khung chữ, giữ kiểu chữ của khung
    {"lam": "o_bang", "slide": 9, "vat": "#5", "hang": 2, "cot": 3, "text": "−85,6"}   thay chữ một ô bảng, giữ kiểu chữ của ô
    {"lam": "kieu", "slide": 5, "vat": "#5", "font": "Arial", "pt": 20, "dam": false, "mau": "#1F497D"}
    {"lam": "moc", "slide": 10, "vat": "#9", "bat_dau": 18400, "ket_thuc": null}   thêm "doan": 2 nếu chỉ dời đoạn thứ hai
    {"lam": "moc", "slide": 10, "vat": "#5", "bat_dau": [0, 4400, 13600]}          mỗi đoạn một mốc (By Paragraph)
    {"lam": "khung", "slide": 5, "vat": "#8", "l": 650, "t": 85, "r": 990, "b": 280}
    {"lam": "anh", "slide": 5, "vat": "#8", "file": "s05.png"}                     ảnh mới nằm vừa trong khung ảnh cũ
    {"lam": "nut", "slide": 16, "vat": "btn_back", "den": "lui"}                   den: số slide, "tiep" hoặc "lui"
    {"lam": "ten_slide", "slide": 5, "ten": "Dao động tự do"}
    {"lam": "ghi_chu", "slide": 5, "text": "Lời giảng..."}
    {"lam": "audio", "slide": 5, "file": "s05.mp3"}                                thay lời giảng, slide dài theo audio; rồi chạy khop_loi.py.
                                                                                   Thêm "loi_tu": "bai.story" (bài mà Storyline đã nghe audio này) để có
                                                                                   mốc từng từ, "loi_thoai": "..." để phụ đề viết đúng theo kịch bản
    {"lam": "dai", "slide": 5, "ms": 22800}
    {"lam": "xoa", "slide": 5, "vat": "#9"}      {"lam": "xoa_slide", "slide": 16}      {"lam": "nhan_ban", "slide": 5, "sau": 7}
Số slide và #số luôn là số trong file gốc, dù danh sách có việc xoá. Slide câu hỏi chấm điểm: "chu", "thay" và "xoa" không làm ở đó, vì phần chấm điểm giữ một bản chữ riêng. Sửa trong Storyline (Form View).
Thêm vật mới (hộp, công thức, bảng, ảnh) thì dùng dung_story.py với sua_slide.
"""
import argparse
import copy
import json
import re
from pathlib import Path

from doc_story import la_cau_hoi
from story_io import Goi, LoiStory, chay, con, ds_slide, nhan_ban, sap_xep, ten_the, tim_slide, xoa_slide
from story_vat import (chu_mac_dinh, chu_o, dat_chu_o, khoi_o, kieu_manh, o_bang, chu_cua, chu_de, con_cua, hinh_trang_thai, dat_chu, dat_do_dai, dat_ghi_chu, dat_khung, dat_moc, dat_moc_doan, dat_nhay, dat_tieu_de_player, dich_nhay,
                       do_dai, do_mp3, doc_phu_de, doi_anh, don_media, ds_doan, ds_trigger, ds_vat, giu_den_het, hop_cua, huong_nut, khoi_cua, khung_slide, kieu_chu,
                       loi_giang, lop, media_dang_dung, moc, so_doan, ten_vat, them_loi_giang, them_nhay, tieu_de_player, tim_vat, xoa_vat)

VIEC = {  # tên việc: (trường bắt buộc, trường tuỳ chọn)
    "thay": ({"tim", "bang"}, {"slide", "vat"}), "chu": ({"slide", "vat", "text"}, set()), "kieu": ({"slide", "vat"}, {"font", "pt", "dam", "nghieng", "mau"}),
    "moc": ({"slide", "vat"}, {"bat_dau", "ket_thuc", "doan"}), "khung": ({"slide", "vat"}, {"l", "t", "r", "b"}), "anh": ({"slide", "vat", "file"}, set()),
    "nut": ({"slide", "vat", "den"}, set()), "ten_slide": ({"slide", "ten"}, set()), "ghi_chu": ({"slide", "text"}, set()),
    "o_bang": ({"slide", "vat", "hang", "cot", "text"}, set()),
    "audio": ({"slide", "file"}, {"phu_de", "am_luong", "loi_tu", "loi_thoai"}), "dai": ({"slide", "ms"}, set()), "xoa": ({"slide", "vat"}, set()), "xoa_slide": ({"slide"}, set()),
    "nhan_ban": ({"slide"}, {"sau", "ten"})}


def chi_so(t):
    """Cho phép viết H_2_O, m^2^ như trong ke_hoach.json: đổi sang ký pháp $...$ của bo_cuc. Phần đã nằm trong $...$ giữ nguyên."""
    p = re.split(r"(\$[^$]*\$)", str(t))
    return "".join(x if x[:1] == "$" else re.sub(r"(?<!\\)([_^])([^_^\s]{1,12})\1", lambda m: '$%s{"%s"}$' % (m[1], m[2]), x) for x in p)


def gon(s, n=50):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[:n - 1] + "…"


def tieu_de_cua(goi, goc, khung):
    """(tiêu đề, có chắc không). Chắc: chữ to ở phần trên slide, đã bỏ số thứ tự "1." đứng đầu.
    Không chắc: slide phân phần chỉ có một hai dòng chữ to, ví dụ "PHẦN I" và "DAO ĐỘNG TẮT DẦN"."""
    cd, he_so, uv = chu_de(goi, goc), 540 / khung[1], []
    for e in ds_vat(goc):
        c = " ".join(chu_cua(e).split())
        if not 2 <= len(c) <= 120 or ten_the(e) in ("btnPh", "btn") or (e.get("initState") or "").lower() == "hidden":
            continue
        o = hop_cua(e)
        if o[2] <= 0 or o[3] <= 0 or o[0] >= khung[0] or o[1] >= khung[1]:
            continue
        uv.append((kieu_chu(goi, e, cd, he_so)["font"]["pt"], -o[1], c, o))
    tren = [u for u in uv if u[3][1] < 0.2 * khung[1] and u[3][3] < 0.4 * khung[1] and u[0] >= 0.6 * max(x[0] for x in uv)]
    if tren:
        return re.sub(r"^\d+(\.\d+)*[.)]?\s+", "", max(tren)[2]), True
    if 0 < len(uv) <= 2 and max(uv)[0] >= 24:
        return ". ".join(u[2].rstrip(" .:") for u in sorted(uv, key=lambda u: -u[1])), False
    return None, False


def ten_suong(ten):
    """Tên Storyline tự đặt hoặc tên bỏ lửng: "Slide 5", "Untitled Slide", "Phần..."."""
    return not (ten or "").strip() or bool(re.search(r"(\.\.\.|…)\s*$|^(untitled )?slide( ?\d+(\.\d+)*)?$", ten.strip(), re.I))


HOI = ("slide câu hỏi chấm điểm: chữ câu hỏi và đáp án phải sửa trong Storyline (Form View). Sửa ở đây thì phần chấm điểm vẫn giữ chữ cũ")


class Sua:
    def __init__(self, goi, goc_tep):
        from bo_cuc import BaoCao
        from dung_story import Dung
        self.goi, self.goc_tep, self.nhat_ky, self.doi, self.canh = goi, goc_tep, [], set(), []
        self.ds, self.khung = ds_slide(goi), khung_slide(goi)
        self.he_so = 540 / self.khung[1]
        self.D = Dung({"slide": []}, goc_tep, goi, BaoCao(), True)
        self.xoa_sau = []

    def ghi(self, sl, noi):
        self.nhat_ky.append("slide %s: %s" % (sl.so, noi) if sl else noi)
        if sl:
            self.doi.add(sl.part)

    # ---- từng việc: e là vật đã tìm sẵn trên file gốc
    def thay(self, v, sl, e):
        """Thay cụm chữ trong từng khung, kể cả khi cụm nằm vắt qua hai mảnh khác định dạng."""
        tim = v["tim"].replace("\u00a0", " ")          # dấu cách không ngắt dòng cũng là dấu cách
        if not isinstance(v["tim"], str) or not v["tim"].strip() or not isinstance(v["bang"], str):
            raise LoiStory("\"tim\" phải là cụm chữ khác rỗng, \"bang\" phải là chữ (để \"\" nếu muốn bỏ cụm đó)")
        n, hoi = 0, []
        for s in [sl] if sl else ds_slide(self.goi, True):
            goc = self.goi.cay(s.part)
            if s.ngan_hang or la_cau_hoi(goc):
                co = [x for _, chua in lop(goc) for x in ds_vat(chua) if tim in chu_cua(x).replace("\u00a0", " ")] if e is None else [e]
                if co and sl:
                    raise LoiStory("slide %s là %s" % (s.so, HOI))
                if co:
                    hoi.append("slide %s" % s.so if not s.ngan_hang else "ngân hàng câu hỏi \"%s\"" % (s.ten or s.file))
                continue
            for _, chua in lop(goc) if e is None else [("", None)]:
                cho = [(x, None, None) for y in (ds_vat(chua) if e is None else [e]) for x in [y] + hinh_trang_thai(y) if tim in chu_cua(x).replace("\u00a0", " ")]
                cho += [(x, (h, c), o) for x in (ds_vat(chua) if e is None else [e]) for h, c, o in o_bang(x) if tim in chu_o(o).replace("\u00a0", " ")]
                for x, vt, o in cho:
                    khoi, k = khoi_cua(x) if o is None else khoi_o(o), 0
                    for b in khoi:
                        tu = 0
                        while True:
                            i = "".join(m["chu"] for m in b["manh"]).replace("\u00a0", " ").find(tim, tu)
                            if i < 0:
                                break
                            j, vi, dau = i + len(v["tim"]), 0, True
                            for m in b["manh"]:
                                a, z = vi, vi + len(m["chu"])
                                vi = z
                                if z > i and a < j:
                                    m["chu"] = m["chu"][:max(0, i - a)] + (v["bang"] if dau else "") + m["chu"][min(z, j) - a:]
                                    dau = False
                            tu, k = i + len(v["bang"]), k + 1
                    if k:
                        self.goi.sua(s.part)
                        dat_chu(x, khoi, self.he_so) if o is None else dat_chu_o(o, khoi, self.he_so)
                        self.ghi(s, "%s: \"%s\" -> \"%s\"%s" % (ten_vat(x) + (" hàng %d cột %d" % vt if vt else ""), v["tim"], v["bang"], " (%d chỗ)" % k if k > 1 else ""))
                        n += k
        if hoi:
            self.canh.append("CHƯA thay \"%s\" ở %s: %s" % (v["tim"], ", ".join(hoi), HOI))
        if not n and hoi:
            raise LoiStory("chữ \"%s\" chỉ có ở %s. Đó là %s" % (v["tim"], ", ".join(hoi), HOI))
        if not n:
            raise LoiStory("không thấy chữ \"%s\"%s" % (v["tim"], " ở slide %s" % sl.so if sl else " trong bài"))

    def chu(self, v, sl, e):
        from bo_cuc import dan_chu
        if la_cau_hoi(self.goi.cay(sl.part)):
            raise LoiStory("slide %s là %s" % (sl.so, HOI))
        goc = self.goi.sua(sl.part)
        k, cu, o = self.D.kieu_cu(goc, e, chu_de(self.goi, goc)), chu_cua(e), hop_cua(e)
        bang = dict(self.D.bang_font(chu_de(self.goi, goc)), _v=k["font"])
        kq = dan_chu(chi_so(v["text"]), "_v", bang, o[2] - o[0] - 2 * k["le"][0], k["mau"], k["can"], k["gian"])
        if kq["loi"]:
            raise LoiStory("; ".join(kq["loi"]))
        self.canh += ["slide %s, %s: %s" % (sl.so, ten_vat(e), c) for c in kq["canh"]]
        cao, b = kq["cao"] + 2 * k["le"][1], o[3]
        if k["co_gian"] and cu.strip():
            b = o[1] + cao
        elif cao > o[3] - o[1] + 3 or kq["qua_rong"]:
            self.canh.append("slide %s, %s: chữ mới cao %d px, tràn khỏi khung cao %d px" % (sl.so, ten_vat(e), cao, o[3] - o[1]))
        self.D.thay_chu(goc, e, {"khoi": kq["khoi"], "can_doc": k["can_doc"], "l": o[0], "t": o[1], "r": o[2], "b": b}, k, {}, None, do_dai(goc))
        self.ghi(sl, "%s: \"%s\" -> \"%s\"" % (ten_vat(e), gon(cu), gon(chu_cua(e))))

    def o_bang(self, v, sl, e):
        from bo_cuc import dan_chu
        if ten_the(e) != "table":
            raise LoiStory("%s không phải bảng" % ten_vat(e))
        goc, ds = self.goi.sua(sl.part), {(h, c): o for h, c, o in o_bang(e)}
        o = ds.get((int(v["hang"]), int(v["cot"])))
        if o is None:
            raise LoiStory("bảng có %d hàng, %d cột, không có hàng %s cột %s" % (max(h for h, _ in ds), max(c for _, c in ds), v["hang"], v["cot"]))
        cd, cu, khoi = chu_de(self.goi, goc), chu_o(o), khoi_o(o)
        manh = [m["kieu"] for k in khoi for m in k["manh"]]
        q = dict(next((m["kieu"] for k in khoi for m in k["manh"] if m["chu"].strip()), manh[0] if manh else {}))
        q.pop("Elevation", None)
        f = kieu_manh(q, chu_mac_dinh(self.goi, e, cd, self.he_so), cd, self.he_so)
        rong = [float(x.get("width")) for t in e.iter() if ten_the(t) == "columns" for x in t if isinstance(x.tag, str)]
        cao = [float(x.get("height")) for t in e.iter() if ten_the(t) == "rows" for x in t if isinstance(x.tag, str)]
        le = next((x for x in o.iter() if ten_the(x) == "margins"), None)
        le = [float(le.get(k) or 0) if le is not None else 4 for k in "ltrb"]
        kq = dan_chu(chi_so(v["text"]), "_v", dict(self.D.bang_font(cd), _v={k: f[k] for k in ("ten", "pt", "dam", "nghieng")}), rong[int(v["cot"]) - 1] - le[0] - le[2])
        if kq["loi"]:
            raise LoiStory("; ".join(kq["loi"]))
        moi = copy.deepcopy(kq["khoi"])
        for x in moi:
            x["kieu"], x["can"], x["gian_dong"] = dict(khoi[0]["kieu"]) if khoi else {}, None, None
            for y in x["manh"]:
                y["kieu"], y["mau"] = dict(q), None
                for a, b in (("font", f["ten"]), ("pt", f["pt"]), ("dam", f["dam"]), ("nghieng", f["nghieng"])):
                    if y[a] == b or a == "pt" and abs(y[a] - b) < 0.01:
                        y[a] = None
        dat_chu_o(o, moi, self.he_so)
        self.ghi(sl, "%s hàng %s cột %s: \"%s\" -> \"%s\"" % (ten_vat(e), v["hang"], v["cot"], gon(cu), gon(chu_o(o))))
        if kq["cao"] + le[1] + le[3] > cao[int(v["hang"]) - 1] + 2 or kq["qua_rong"]:
            self.canh.append("slide %s, bảng hàng %s cột %s: chữ mới không vừa ô" % (sl.so, v["hang"], v["cot"]))

    def kieu(self, v, sl, e):
        doi = {a: v[a] for a in ("font", "pt", "dam", "nghieng", "mau") if a in v}
        if not doi:
            raise LoiStory("việc kieu cần ít nhất một trong font, pt, dam, nghieng, mau")
        if ten_the(e) == "table":
            raise LoiStory("%s là bảng: việc kieu chưa đổi được kiểu chữ trong bảng" % ten_vat(e))
        khoi = khoi_cua(e)
        for b in khoi:
            for m in b["manh"]:
                m.update(doi)
        self.goi.sua(sl.part)
        dat_chu(e, khoi, self.he_so)
        self.ghi(sl, "%s: %s" % (ten_vat(e), ", ".join("%s = %s" % x for x in doi.items())))

    def moc(self, v, sl, e):
        goc = self.goi.sua(sl.part)
        b, k, het, doan = v.get("bat_dau"), v.get("ket_thuc"), do_dai(goc), ds_doan(e)
        for x in b if isinstance(b, list) else [b]:
            if x is not None and not 0 <= x < het:
                raise LoiStory("mốc %s nằm ngoài slide (dài %d ms)" % (x, het))
        if v.get("doan"):
            if not 0 < v["doan"] <= len(doan):
                raise LoiStory("%s có %d đoạn hiện riêng, không có đoạn %s" % (ten_vat(e), len(doan), v["doan"]))
            p = doan[v["doan"] - 1]
            b0 = moc(p)[0]
            b = b0 if b is None else b
            dat_moc(p, b, (k or het) - b, not k)
            return self.ghi(sl, "%s đoạn %d: mốc %.2f -> %.2f giây" % (ten_vat(e), v["doan"], b0 / 1000, b / 1000))
        cu = [moc(x)[0] for x in doan or [e]]
        if isinstance(b, list):
            so = so_doan(e)
            if so != len(b):
                raise LoiStory("khung chữ có %d đoạn nhưng khai %d mốc" % (so, len(b)))
            dat_moc_doan(e, b, self.he_so, het)
        else:
            if ten_the(e) == "group" and b is None:
                b = min(moc(y)[0] for x in con_cua(goc, e) if ten_the(x) != "group" for y in ds_doan(x) or [x])
            self.D.dat_gio(goc, e, b, k, het)
        g = lambda ds: " / ".join("%.2f" % (x / 1000) for x in ds)
        self.ghi(sl, "%s: mốc %s -> %s giây%s" % (ten_vat(e), g(cu), g(b if isinstance(b, list) else [cu[0] if b is None else b]), ", tắt lúc %.2f" % (k / 1000) if k else ""))

    def khung_vat(self, v, sl, e):
        goc, o = self.goi.sua(sl.part), hop_cua(e)
        m = [float(v.get(k, x)) for k, x in zip("ltrb", o)]
        if "r" not in v and "l" in v:                  # chỉ khai góc trên trái thì dời chỗ, giữ cỡ
            m[2] = m[0] + o[2] - o[0]
        if "b" not in v and "t" in v:
            m[3] = m[1] + o[3] - o[1]
        if m[2] <= m[0] or m[3] <= m[1]:
            raise LoiStory("khung %s không hợp lệ" % m)
        dat_khung(goc, e, m)
        self.ghi(sl, "%s: khung (%s) -> (%s)" % (ten_vat(e), ", ".join("%g" % round(x) for x in o), ", ".join("%g" % round(x) for x in hop_cua(e))))
        if m[0] < 0 or m[1] < 0 or m[2] > self.khung[0] or m[3] > self.khung[1]:
            self.canh.append("slide %s, %s: khung mới lấn ra ngoài slide" % (sl.so, ten_vat(e)))

    def anh(self, v, sl, e):
        from PIL import Image
        if ten_the(e) != "pic":
            raise LoiStory("%s không phải ảnh" % ten_vat(e))
        p = self.goc_tep / v["file"]
        if not p.is_file():
            raise LoiStory("không thấy ảnh %s" % p)
        self.goi.sua(sl.part)
        o = hop_cua(e)
        with Image.open(p) as im:
            w, h = im.size
        t = min((o[2] - o[0]) / w, (o[3] - o[1]) / h)
        cx, cy = (o[0] + o[2]) / 2, (o[1] + o[3]) / 2
        doi_anh(self.goi, sl.part, e, p, (cx - w * t / 2, cy - h * t / 2, cx + w * t / 2, cy + h * t / 2))
        self.ghi(sl, "%s: thay bằng ảnh %s (%d x %d)" % (ten_vat(e), p.name, w, h))
        if w < 1.2 * w * t:
            self.canh.append("slide %s, %s: ảnh chỉ rộng %d điểm cho khung %d px, phóng to sẽ mờ" % (sl.so, p.name, w, w * t))

    def nut(self, v, sl, e):
        goc = self.goi.sua(sl.part)
        d = str(v["den"]).strip()
        dich = {"tiep": "next", "lui": "prev", "next": "next", "prev": "prev"}.get(d.lower()) or tim_slide(self.ds, v["den"]).g
        cu = [t for chu, _, t in ds_trigger(goc) if chu is e and dich_nhay(t)]
        for t in cu:
            dat_nhay(t, dich)
        if not cu and not them_nhay(self.goi, e, dich):
            raise LoiStory("bài chưa có trigger chuyển slide nào để chép theo. Gắn tay trong Storyline: Jump to slide")
        self.ghi(sl, "nút %s: tới %s" % (ten_vat(e), {"next": "slide kế tiếp", "prev": "slide trước"}.get(dich, "slide " + d)))

    def ten_slide(self, v, sl, _):
        self.goi.sua(sl.part).set("name", " ".join(v["ten"].split()))
        self.goi.doi_slide = True
        self.ghi(sl, "tên \"%s\" -> \"%s\"" % (sl.ten, " ".join(v["ten"].split())))

    def ghi_chu(self, v, sl, _):
        dat_ghi_chu(self.goi.sua(sl.part), "\n".join(v["text"]) if isinstance(v["text"], list) else v["text"])
        self.ghi(sl, "Notes mới, %d chữ cái" % len(str(v["text"])))

    def audio(self, v, sl, _):
        f = self.goc_tep / v["file"]
        if not f.is_file():
            raise LoiStory("không thấy audio %s" % f)
        if f.suffix.lower() != ".mp3":
            raise LoiStory("%s: đổi sang MP3 trước (moc_audio.py --sang-mp3)" % f.name)
        ms, goc = do_mp3(f.read_bytes())["ms"], self.goi.sua(sl.part)
        for x in loi_giang(self.goi, sl.part):
            xoa_vat(goc, x["vat"])
        p = next((p for p in (self.goc_tep / (v.get("phu_de") or "?"), f.with_suffix(".vtt"), self.goc_tep / "phu_de" / (f.stem + ".vtt")) if p.is_file()), None)
        vtt = p.read_text(encoding="utf-8-sig") if p else None
        tu = self.goc_tep / "phu_de" / (f.stem + ".json")
        nghe = None
        if not vtt and (v.get("loi_tu") or v.get("loi_thoai")):       # lấy lời từ bài Storyline đã nghe, hoặc nghe bằng máy
            import moc_audio
            from types import SimpleNamespace
            d = moc_audio.lay_loi(f, moc_audio.tu_story(self.goc_tep / v["loi_tu"]) if v.get("loi_tu") else {}, SimpleNamespace(nghe_may=False, model="small", ngon_ngu="vi", gpu=False))
            if d is None:
                raise LoiStory("%s: không lấy được lời đọc. %s không có audio này, hoặc máy chưa cài faster-whisper" % (f.name, v.get("loi_tu") or "Chưa có loi_tu"))
            loi = "\n".join(v["loi_thoai"]) if isinstance(v.get("loi_thoai"), list) else v.get("loi_thoai") or ""
            B, cac = d.am(), d.tu
            if loi.strip():
                khop = moc_audio.canh_hang(moc_audio.tach_tu(loi), [t for t, _, _ in B])
                cac = moc_audio.gio_tung_tu(loi, B, khop)
                if len(khop) < 0.6 * len(moc_audio.tach_tu(loi)):
                    raise LoiStory("%s: lời nghe được khác hẳn loi_thoai, có thể nhầm audio" % f.name)
            vtt = moc_audio.ghi_vtt(moc_audio.chia_cau(cac) if loi.strip() else d.cau)
            nghe = [[re.sub(r"^\W+|\W+$", "", c) or c, a, b] for c, a, b in cac if moc_audio.tach_tu(c)] if d.chinh else None
        them_loi_giang(self.goi, sl.part, f, vtt if vtt and doc_phu_de(vtt) else None, nghe or (json.loads(tu.read_text(encoding="utf-8")) if vtt and tu.is_file() else None),
                       v.get("am_luong", 50), self.khung)
        self.dai({"ms": ms + 800}, sl, _)
        self.ghi(sl, "lời giảng mới %s, %.2f giây%s" % (f.name, ms / 1000, "" if vtt else ", chưa có phụ đề"))

    def dai(self, v, sl, _):
        goc = self.goi.sua(sl.part)
        cu = do_dai(goc)
        giu_den_het(goc)
        for ten in dat_do_dai(goc, v["ms"]):
            self.canh.append("slide %s, %s: hiện sau khi slide đã hết" % (sl.so, ten))
        self.ghi(sl, "dài %.2f -> %.2f giây" % (cu / 1000, v["ms"] / 1000))

    def xoa(self, v, sl, e):
        if la_cau_hoi(self.goi.cay(sl.part)) and ten_the(e) != "sound":
            raise LoiStory("slide %s là slide câu hỏi chấm điểm: %s có thể thuộc phần câu hỏi, xoá ở đây thì phần chấm điểm vẫn còn trỏ tới nó. Xoá tay trong Storyline" % (sl.so, ten_vat(e)))
        self.ghi(sl, "bỏ %s%s" % (ten_vat(e), " \"%s\"" % gon(chu_cua(e)) if chu_cua(e).strip() else ""))
        xoa_vat(self.goi.sua(sl.part), e)

    def nhan_ban(self, v, sl, _):
        sau = tim_slide(self.ds, v["sau"]) if v.get("sau") is not None else sl
        moi = nhan_ban(self.goi, sl, sau)
        if v.get("ten"):
            self.goi.sua(moi.part).set("name", v["ten"])
        self.goi.doi_slide = True
        self.doi.add(moi.part)
        self.nhat_ky.append("nhân bản slide %s, đặt sau slide %s" % (sl.so, sau.so))

    def xoa_slide(self, v, sl, _):
        self.xoa_sau.append(sl)
        self.nhat_ky.append("bỏ slide %s \"%s\"" % (sl.so, sl.ten))

    def lam_het(self, viec):
        """Tìm mọi vật trên file gốc trước rồi mới sửa, nên số # không bị xê dịch giữa chừng."""
        xong, loi = [], []
        for i, v in enumerate(viec, 1):
            ten = "việc %d (%s)" % (i, v.get("lam") if isinstance(v, dict) else v)
            if not isinstance(v, dict) or v.get("lam") not in VIEC:
                loi.append("%s: không có loại việc này. Có: %s" % (ten, ", ".join(VIEC)))
                continue
            can, them = VIEC[v["lam"]]
            thieu, la = can - set(v), set(v) - can - them - {"lam"}
            if thieu or la:
                loi.append("%s: %s" % (ten, "; ".join((["thiếu " + ", ".join(sorted(thieu))] if thieu else []) + (["không hiểu trường " + ", ".join(sorted(la))] if la else []))))
                continue
            if v.get("vat") is not None and v.get("slide") is None:
                loi.append("%s: có \"vat\" thì phải có \"slide\". Muốn thay cả bài thì bỏ \"vat\"" % ten)
                continue
            try:
                sl = tim_slide(self.ds, v["slide"]) if v.get("slide") is not None else None
                e = None
                if v.get("vat") is not None and sl:
                    e, sai = tim_vat(self.goi.cay(sl.part), v["vat"])
                    if sai:
                        raise LoiStory("slide %s: %s" % (sl.so, sai))
                xong.append((ten, v, sl, e))
            except LoiStory as x:
                loi.append("%s: %s" % (ten, x))
        for ten, v, sl, e in sorted(xong, key=lambda x: x[1]["lam"] == "xoa"):          # xoá sau cùng, để việc khác còn thấy vật
            try:
                getattr(self, {"khung": "khung_vat"}.get(v["lam"], v["lam"]))(v, sl, e)
            except LoiStory as x:
                loi.append("%s: %s" % (ten, x))
        if loi:
            raise LoiStory("chưa ghi gì vì có việc không làm được:\n  " + "\n  ".join(loi))

    # ---- cả bài
    def ten_theo_tieu_de(self, chon):
        for s in chon or self.ds:
            t, chac = tieu_de_cua(self.goi, self.goi.cay(s.part), self.khung)
            tron = lambda x: re.sub(r"[\W_]+", " ", (x or "").lower()).strip()
            if t and (chac or ten_suong(s.ten)):
                if tron(t) != tron(s.ten):
                    self.ten_slide({"ten": t}, s, None)
            elif ten_suong(s.ten):
                self.canh.append("slide %s \"%s\": không thấy dòng nào là tiêu đề, giữ tên cũ. Đặt tay bằng việc ten_slide" % (s.so, s.ten))

    def noi_lai(self, ke):
        """Nút (ví dụ nút Bắt đầu ở bìa) còn trỏ tới slide vừa xoá thì cho trỏ tới slide đứng sau nó."""
        for s in ds_slide(self.goi) if ke else []:
            for c, _, d in ds_trigger(self.goi.cay(s.part)):
                x = dich_nhay(d)
                if x in ke and ke[x] is not None:
                    self.goi.sua(s.part)
                    dat_nhay(d, ke[x].g)
                    self.ghi(s, "nút %s: slide đã xoá -> \"%s\"" % (ten_vat(c), ke[x].ten))

    def nut_tuong_doi(self, chon):
        ds = ds_slide(self.goi)                        # danh sách sau khi đã thêm, xoá slide
        so = {x.g.lower(): x.so for x in ds}
        for i, s in enumerate(ds):
            if chon and s.part not in {x.part for x in chon}:
                continue
            goc = self.goi.cay(s.part)
            truoc, sau = (ds[j].g if 0 <= j < len(ds) else None for j in (i - 1, i + 1))
            nhay = [(c, d, dich_nhay(d)) for c, _, d in ds_trigger(goc) if dich_nhay(d) not in (None, "next", "prev")]
            huong = lambda c, d, *ke: {"OnNextButtonClick": 1, "OnPreviousButtonClick": -1}.get(d.get("event")) or (
                {"Next": 1, "Previous": -1}.get(d.get("NavigationIntent"), 0) if ten_the(c) in ("sld", "sldLayer") else huong_nut(c, d, self.khung[0], *ke))
            menu = len({x for c, d, x in nhay if not huong(c, d)}) > 1                    # nhiều đích khác nhau: slide mục lục, chỉ đụng tới mũi tên
            for c, d, x in nhay:
                h = huong(c, d) if menu else huong(c, d, truoc, sau)
                j = i + h
                if not h or not 0 <= j < len(ds):
                    continue
                khac = ds[j].canh_g != s.canh_g                                           # "kế tiếp" chỉ tính trong một scene
                if khac and x == ds[j].g.lower():
                    continue
                self.goi.sua(s.part)
                dat_nhay(d, ds[j].g if khac else "next" if h == 1 else "prev")
                cu = "slide %s" % so[x] if x in so else "slide đã mất"
                self.ghi(s, "nút %s: %s -> %s%s" % (ten_vat(c), cu, "slide kế tiếp" if h == 1 else "slide trước", "" if so.get(x) == ds[j].so else "  (trước đây nối SAI chỗ)"))

    def doi_font(self, cu, moi):
        cu, moi = cu.strip(), moi.strip()
        if not cu or not moi:
            raise LoiStory("--doi-font cần dạng \"Font cũ=Font mới\"")
        dem, trang = 0, set()
        mau = re.compile(r'(FontFamily=")%s(")' % re.escape(cu), re.I)
        slide = {x.part: x for x in ds_slide(self.goi, True)}
        for part in [p for p in self.goi.ten_part() if p.endswith(".xml") and re.match(r"story/(slides|slideLayouts|slideMasters|theme)", p)]:
            n = 0
            for x in self.goi.cay(part).iter():
                t = ten_the(x)
                if t in ("text", "fmtText") and x.text and mau.search(x.text):
                    x.text, k = mau.subn(lambda m: m[1] + moi + m[2], x.text)
                    n += k if t == "text" else 0
                for the, a in (("defaultFont", "name"), ("resize", "fontNm"), ("fonts", "major"), ("fonts", "minor")):
                    if t == the and (x.get(a) or "").lower() == cu.lower():
                        x.set(a, moi)
                        n += the == "fonts"
                        n += 0 if the == "fonts" else 1 if a == "name" else 0
            if n:
                self.goi.sua(part)
                dem += n
                if part in slide:
                    trang.add(slide[part].so)
                    self.doi.add(part)
        if not dem:
            raise LoiStory("không chỗ nào dùng font \"%s\"" % cu)
        self.nhat_ky.append("font %s -> %s ở %d chỗ, slide %s" % (cu, moi, dem, ", ".join(str(x) for x in sorted(trang, key=str)) or "(chỉ trong mẫu nền)"))


def main():
    ap = argparse.ArgumentParser(description="Sửa hàng loạt trong file .story", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("\n", 1)[1])
    ap.add_argument("bai")
    ap.add_argument("--ra", help="file .story sẽ ghi")
    ap.add_argument("--thu", action="store_true", help="chỉ in sẽ đổi gì")
    ap.add_argument("--viec", metavar="FILE.json")
    ap.add_argument("--slide", help="giới hạn --ten-theo-tieu-de và --nut trong các slide này, ví dụ 5,7")
    ap.add_argument("--ten-theo-tieu-de", action="store_true")
    ap.add_argument("--nut", action="store_true")
    ap.add_argument("--doi-font", action="append", default=[], metavar="CU=MOI")
    ap.add_argument("--tieu-de", metavar="CHU")
    ap.add_argument("--xem", help="thư mục ảnh xem trước các slide đã đổi (mặc định: xem_truoc cạnh file ghi ra)")
    ap.add_argument("--ghi-de", action="store_true", help="cho phép ghi đè file gốc, hoặc file --ra đã có người chỉnh tay (có sao lưu)")
    a = ap.parse_args()
    if not (a.viec or a.ten_theo_tieu_de or a.nut or a.doi_font or a.tieu_de):
        ap.error("chưa có việc gì để làm, xem --help")
    if not a.ra and not a.thu:
        ap.error("cần --ra bai_moi.story, hoặc --thu")
    viec = []
    if a.viec:
        try:
            viec = json.loads(Path(a.viec).read_text(encoding="utf-8-sig"))
        except ValueError as e:
            raise LoiStory("%s sai cú pháp JSON: %s" % (a.viec, e))
        viec = viec if isinstance(viec, list) else [viec]
    with Goi(a.bai) as goi:
        S = Sua(goi, Path(a.viec).resolve().parent if a.viec else Path(a.bai).resolve().parent)
        truoc = media_dang_dung(goi)
        chon = [tim_slide(S.ds, x) for x in a.slide.split(",")] if a.slide else []
        S.lam_het(viec)
        for x in a.doi_font:
            S.doi_font(*(x.split("=", 1) if "=" in x else (x, "")))
        if a.ten_theo_tieu_de:
            S.ten_theo_tieu_de(chon)
        if a.tieu_de:
            cu = tieu_de_player(goi)
            if not dat_tieu_de_player(goi, a.tieu_de):
                raise LoiStory("file này không có ô tiêu đề khung phát")
            S.ghi(None, "tiêu đề khung phát: \"%s\" -> \"%s\"" % (cu or "(theo tên file)", a.tieu_de))
        ds_cu, bo = ds_slide(goi), {x.part for x in S.xoa_sau}
        ke = {x.g.lower(): next((y for y in ds_cu[i + 1:] + ds_cu[:i][::-1] if y.part not in bo), None) for i, x in enumerate(ds_cu) if x.part in bo}
        for x in S.xoa_sau:
            xoa_slide(goi, x)
        if a.nut:
            S.nut_tuong_doi(chon)
        S.noi_lai(ke)
        for x in S.nhat_ky:
            print("  " + x)
        for x in S.canh:
            print("  CẢNH BÁO " + x)
        if not S.nhat_ky:
            print("Không có gì cần đổi.")
            return 0
        if a.thu:
            print("%d thay đổi. Chưa ghi file (đang chạy thử)." % len(S.nhat_ky))
            return 0
        don_media(goi, truoc)
        con_lai = [s for s in ds_slide(goi) if s.part in S.doi]
        if con_lai:
            from ve_story import ve_bai
            anh = ve_bai(goi, Path(a.xem) if a.xem else Path(a.ra).resolve().parent / "xem_truoc", con_lai)
            print("Ảnh xem trước các slide đã đổi: %s" % anh)
        ra = goi.luu(a.ra, a.ghi_de)
    import kiem_tra_story
    print("\nKiểm tra file vừa ghi:")
    return kiem_tra_story.kiem_tra(ra, a.bai)


if __name__ == "__main__":
    chay(main)
