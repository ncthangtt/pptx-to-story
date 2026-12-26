#!/usr/bin/env python3
"""Đọc slide mẫu (.pptx) và kịch bản (.docx, .xlsx, .md, .txt), giữ lại cả công thức.

Vì sao có script này: python-pptx và python-docx bỏ qua công thức gõ bằng Equation. Riêng
python-pptx còn bỏ luôn khung chữ chứa công thức, nên nội dung mất mà không báo gì.

Cách dùng:
    python doc_nguon.py bai1.pptx kich_ban.docx --ra nguon

Kết quả:
    nguon/bai1.md và nguon/bai1.json   nội dung, toạ độ đã quy về khung 1080 x 608, hoặc khung khai bằng --khung
    nguon/anh/bai1_s05_1.png           ảnh lấy ra từ pptx

Công thức được viết bằng ký pháp một dòng mà bo_cuc.py hiểu:
    {tử|mẫu}   √{...}   √[3]{...}   vec{F}   bar{v}   hat{ABC}   cung{AB}   x^{2}   v_{0}
"""
import argparse
import json
import posixpath
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

try:
    from lxml import etree
except ImportError:
    getattr(sys.stderr, "reconfigure", lambda **k: None)(encoding="utf-8", errors="replace")
    sys.exit("Thiếu thư viện lxml. Cài bằng: python -m pip install lxml")

RONG, CAO = 1080, 608


def doc_khung(s):
    """'1920x1080', hoặc đường dẫn template .story để lấy đúng khung của nó."""
    m = re.fullmatch(r"\s*(\d+)\s*[x×*]\s*(\d+)\s*", s, re.I)
    if m and int(m[1]) and int(m[2]):
        return int(m[1]), int(m[2])
    if s.lower().endswith(".story"):
        from story_io import Goi
        from story_vat import khung_slide
        with Goi(s) as g:
            return tuple(round(x) for x in khung_slide(g))
    raise ValueError(s)

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "o": "urn:schemas-microsoft-com:office:office",
}
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}Relationship"


def q(tien_to, ten):
    return "{%s}%s" % (NS[tien_to], ten)


def ten_the(el):
    return etree.QName(el).localname if isinstance(el.tag, str) else ""


# ---------------------------------------------------------------- font Symbol
# Bảng mã của font Symbol (mã gốc Adobe). Chữ "j" gõ bằng font này hiện ra là phi, nên nếu
# chỉ lấy text thô thì công thức sẽ sai kí hiệu.
SYMBOL = {
    0x22: "∀", 0x24: "∃", 0x27: "∍", 0x2D: "\u2212", 0x40: "≅", 0x5C: "∴", 0x5E: "⊥",
    0x61: "α", 0x62: "β", 0x63: "χ", 0x64: "δ", 0x65: "ε", 0x66: "φ", 0x67: "γ", 0x68: "η",
    0x69: "ι", 0x6A: "φ", 0x6B: "κ", 0x6C: "λ", 0x6D: "μ", 0x6E: "ν", 0x6F: "ο", 0x70: "π",
    0x71: "θ", 0x72: "ρ", 0x73: "σ", 0x74: "τ", 0x75: "υ", 0x76: "ϖ", 0x77: "ω", 0x78: "ξ",
    0x79: "ψ", 0x7A: "ζ", 0x7E: "∼", 0x4A: "ϑ", 0x56: "ς",
    0x41: "Α", 0x42: "Β", 0x43: "Χ", 0x44: "Δ", 0x45: "Ε", 0x46: "Φ", 0x47: "Γ", 0x48: "Η",
    0x49: "Ι", 0x4B: "Κ", 0x4C: "Λ", 0x4D: "Μ", 0x4E: "Ν", 0x4F: "Ο", 0x50: "Π", 0x51: "Θ",
    0x52: "Ρ", 0x53: "Σ", 0x54: "Τ", 0x55: "Υ", 0x57: "Ω", 0x58: "Ξ", 0x59: "Ψ", 0x5A: "Ζ",
    0xA2: "′", 0xA3: "≤", 0xA5: "∞", 0xAB: "↔", 0xAC: "←", 0xAD: "↑", 0xAE: "→", 0xAF: "↓",
    0xB0: "°", 0xB1: "±", 0xB2: "″", 0xB3: "≥", 0xB4: "×", 0xB5: "∝", 0xB6: "∂", 0xB7: "•",
    0xB8: "÷", 0xB9: "≠", 0xBA: "≡", 0xBB: "≈", 0xBC: "…", 0xC7: "∩", 0xC8: "∪", 0xCC: "⊂",
    0xCD: "⊆", 0xCE: "∈", 0xCF: "∉", 0xD0: "∠", 0xD1: "∇", 0xD6: "√", 0xD7: "⋅", 0xDB: "⇔",
    0xDC: "⇐", 0xDE: "⇒", 0xE5: "∑", 0xF2: "∫",
}


def giai_symbol(s, la_symbol):
    """Đổi chữ gõ bằng font Symbol sang Unicode. Vùng F020..F0FF luôn là font kí hiệu."""
    ra = []
    for c in s:
        ma = ord(c)
        if 0xF020 <= ma <= 0xF0FF:
            ra.append(SYMBOL.get(ma - 0xF000, chr(ma - 0xF000) if ma - 0xF000 < 0x7F else c))
        elif la_symbol and ma < 0x100:
            ra.append(SYMBOL.get(ma, c))
        else:
            ra.append(c)
    return "".join(ra)


# ---------------------------------------------------------------- công thức OMML
def chu_toan(s):
    """PowerPoint hay lưu biến ở khối chữ toán (𝑥, 𝜑). Đưa về chữ thường để đo và tra font."""
    ra = []
    for c in s:
        if 0x1D400 <= ord(c) <= 0x1D7FF or c in "ℎℏ":
            c = unicodedata.normalize("NFKC", c) if c != "ℏ" else c
        if c in "\u2061\u2062\u2063\u2064\u200b":
            continue
        ra.append(" " if c in "\u00a0\u2009\u202f\u2005" else c)
    return "".join(ra)


def thoat(s):
    return re.sub(r"([\\{}|])", r"\\\1", s)


def _con(el, ten):
    c = el.find(q("m", ten))
    return "" if c is None else "".join(toan(x) for x in c)


def _thuoc(el, duong, mac_dinh=None):
    c = el.find(duong, NS)
    return mac_dinh if c is None else c.get(q("m", "val"), "")


DAU_TREN = {"\u0302": "hat", "^": "hat", "\u02c6": "hat", "\u0311": "cung", "\u2322": "cung", "\u23dc": "cung", "\u0305": "bar", "\u00af": "bar", "\u0304": "bar"}
VECTO = ("\u20d7", "\u2192", "\u20d1")
GACH = ("\u2015", "\u2500", "_", "\u0332")


def dau_la(el):
    """Dấu đặt trên hoặc dưới kí hiệu (ngã, chấm, ngoặc ôm...) mà ký pháp một dòng không ghi được: [(dấu, chữ bên trong)]."""
    ra = []
    for t, mac in (("acc", "\u0302"), ("groupChr", "\u23df")):
        for x in el.iter(q("m", t)):
            dau = _thuoc(x, "m:%sPr/m:chr" % t, mac)
            if dau and dau not in VECTO and toan(x) == _con(x, "e"):
                ra.append((dau, _con(x, "e")))
    return ra


def toan(el):
    """Đổi một phần tử OMML thành ký pháp một dòng."""
    t = ten_the(el)
    if t == "r":
        return thoat(chu_toan("".join(x.text or "" for x in el.findall(q("m", "t")))))
    if t == "f":
        tu, mau = _con(el, "num"), _con(el, "den")
        return tu + "/" + mau if _thuoc(el, "m:fPr/m:type") == "lin" else "{%s|%s}" % (tu, mau)
    if t == "sSup":
        return _con(el, "e") + "^{%s}" % _con(el, "sup")
    if t == "sSub":
        return _con(el, "e") + "_{%s}" % _con(el, "sub")
    if t == "sSubSup":
        return _con(el, "e") + "_{%s}^{%s}" % (_con(el, "sub"), _con(el, "sup"))
    if t == "sPre":
        return "_{%s}^{%s}" % (_con(el, "sub"), _con(el, "sup")) + _con(el, "e")
    if t == "rad":
        bac = _con(el, "deg").strip()
        return ("√[%s]" % bac if bac else "√") + "{%s}" % _con(el, "e")
    if t in ("acc", "groupChr"):
        dau = _thuoc(el, "m:%sPr/m:chr" % t, "\u0302" if t == "acc" else "\u23df")
        trong = _con(el, "e")
        if dau in VECTO:
            return "vec{%s}" % trong
        ten = DAU_TREN.get(dau) or ("bar" if _thuoc(el, "m:%sPr/m:pos" % t) == "top" and dau in GACH else None)
        return "%s{%s}" % (ten, trong) if ten else trong
    if t == "bar":
        return "bar{%s}" % _con(el, "e")
    if t == "d":
        mo = _thuoc(el, "m:dPr/m:begChr", "(")
        dong = _thuoc(el, "m:dPr/m:endChr", ")")
        ngan = _thuoc(el, "m:dPr/m:sepChr", "|")
        phan = ["".join(toan(x) for x in e) for e in el.findall(q("m", "e"))]
        return thoat(mo) + thoat(ngan).join(phan) + thoat(dong)
    if t == "nary":
        s = _thuoc(el, "m:naryPr/m:chr", "∫") or "∫"
        for ten, dau in (("sub", "_"), ("sup", "^")):
            v = _con(el, ten)
            s += "%s{%s}" % (dau, v) if v else ""
        return s + _con(el, "e")
    if t == "func":
        ten, e = _con(el, "fName"), _con(el, "e")
        return ten + ("" if e[:1] in "([" else " ") + e
    if t in ("limLow", "limUpp"):
        return _con(el, "e") + ("_{%s}" if t == "limLow" else "^{%s}") % _con(el, "lim")
    if t == "eqArr":
        return " ;; ".join("".join(toan(x) for x in e).replace("&", "") for e in el.findall(q("m", "e")))
    if t == "m":
        return "[" + " ; ".join(", ".join("".join(toan(x) for x in e) for e in h.findall(q("m", "e")))
                                for h in el.findall(q("m", "mr"))) + "]"
    if t.endswith("Pr") or t == "rPr":
        return ""
    return "".join(toan(x) for x in el)


class Dem:
    """Đếm những thứ cần báo lại cho người dùng."""

    def __init__(self):
        self.cong_thuc = 0
        self.hinh = 0
        self.can_xem = []

    def xem(self, s):
        if s not in self.can_xem:
            self.can_xem.append(s)


def dan_cong_thuc(el, dem):
    dem.cong_thuc += 1
    s = re.sub(r" {2,}", " ", toan(el)).strip()
    if ";;" in s or re.match(r"^\[.*;.*\]$", s):
        dem.xem("Công thức nhiều dòng (hệ phương trình, ma trận): " + s)
    for dau, trong in dau_la(el):
        dem.xem("Công thức %s: dấu U+%04X trên hoặc dưới '%s' không ghi lại được, mở nguồn chép bằng mắt." % (s, ord(dau[0]), trong))
    return "$" + s + "$"


# ---------------------------------------------------------------- pptx
def rels(z, part):
    p = posixpath.join(posixpath.dirname(part), "_rels", posixpath.basename(part) + ".rels")
    ra = {}
    if p in z.namelist():
        for r in etree.fromstring(z.read(p)).iter(REL):
            ngoai = r.get("TargetMode") == "External"
            dich = r.get("Target")
            if not ngoai:
                dich = posixpath.normpath(posixpath.join(posixpath.dirname(part), dich)).lstrip("/")
            ra[r.get("Id")] = (r.get("Type").rsplit("/", 1)[-1], dich, ngoai)
    return ra


def chon_nhanh(el):
    """mc:AlternateContent: lấy Choice, vì công thức chỉ có ở đó. Fallback chỉ là ảnh thay thế."""
    c = el.find(q("mc", "Choice"))
    return c if c is not None and len(c) else el.find(q("mc", "Fallback"))


def chu_doan_a(p, dem):
    ra = []
    for x in p:
        t = ten_the(x)
        if t in ("r", "fld"):
            f = x.find("a:rPr/a:latin", NS)
            la_sym = f is not None and (f.get("typeface") or "").lower() == "symbol"
            ra.append(giai_symbol("".join(y.text or "" for y in x.findall(q("a", "t"))), la_sym))
        elif t == "br":
            ra.append("\n")
        elif t == "m":
            ra.extend(dan_cong_thuc(e, dem) for e in x.iter(q("m", "oMath")))
        elif t == "AlternateContent":
            n = chon_nhanh(x)
            if n is not None:
                ra.append(chu_doan_a(n, dem))
    return "".join(ra)


def chu_khung(tx, dem):
    if tx is None:
        return ""
    dong = [chu_doan_a(p, dem) for p in tx.findall(q("a", "p"))]
    return "\n".join(dong).strip("\n")


def khung_xfrm(el):
    x = el.find("p:spPr/a:xfrm", NS)
    if x is None:
        x = el.find("p:xfrm", NS)
    if x is None or x.find("a:off", NS) is None:
        return None
    o, e = x.find("a:off", NS), x.find("a:ext", NS)
    return [int(o.get("x")), int(o.get("y")), int(e.get("cx")), int(e.get("cy"))]


def cho_ke_thua(el, cac_nguon):
    """Placeholder không ghi toạ độ thì lấy theo layout, rồi tới master."""
    ph = el.find(".//p:nvPr/p:ph", NS)
    if ph is None:
        return None
    loai = {"ctrTitle": "title", "subTitle": "body"}.get(ph.get("type"), ph.get("type") or "body")
    for goc in cac_nguon:
        for theo_idx in (True, False):
            for sp in goc.iter(q("p", "sp")):
                h = sp.find(".//p:nvPr/p:ph", NS)
                if h is None:
                    continue
                l2 = {"ctrTitle": "title", "subTitle": "body"}.get(h.get("type"), h.get("type") or "body")
                trung = h.get("idx") == ph.get("idx") and ph.get("idx") if theo_idx else l2 == loai
                if trung and khung_xfrm(sp):
                    return khung_xfrm(sp)
    return None


def doc_pptx(duong_dan, thu_muc_anh):
    z = zipfile.ZipFile(duong_dan)
    pres = etree.fromstring(z.read("ppt/presentation.xml"))
    kt = pres.find("p:sldSz", NS)
    sw, sh = int(kt.get("cx")), int(kt.get("cy"))
    rp = rels(z, "ppt/presentation.xml")
    ra = {"file": Path(duong_dan).name, "slide": [], "can_xem": []}
    if abs(sw / sh - RONG / CAO) > 0.02:
        ra["can_xem"].append("PPTX khác tỉ lệ với khung %d x %d, toạ độ quy đổi sẽ méo. Xem lại bố cục bằng mắt." % (RONG, CAO))
    cac_id = [s.get(q("r", "id")) for s in pres.find("p:sldIdLst", NS)]
    for so, rid in enumerate(cac_id, 1):
        part = rp[rid][1]
        goc = etree.fromstring(z.read(part))
        rs = rels(z, part)
        nguon_ph = []
        lay = next((d for l, d, n in rs.values() if l == "slideLayout"), None)
        if lay:
            nguon_ph.append(etree.fromstring(z.read(lay)))
            mas = next((d for l, d, n in rels(z, lay).values() if l == "slideMaster"), None)
            if mas:
                nguon_ph.append(etree.fromstring(z.read(mas)))
        dem, vat, so_anh = Dem(), [], [0]

        def them(kieu, el, bien, **k):
            x = khung_xfrm(el) or cho_ke_thua(el, nguon_ph)
            d = {"kieu": kieu}
            if x:
                (ax, ay, kx, ky) = bien
                l, t = ax + x[0] * kx, ay + x[1] * ky
                d.update(l=round(l / sw * RONG), t=round(t / sh * CAO),
                         r=round((l + x[2] * kx) / sw * RONG), b=round((t + x[3] * ky) / sh * CAO))
            d.update(k)
            vat.append(d)

        def luu_anh(rid2):
            if rid2 not in rs or rs[rid2][2] or rs[rid2][1] not in z.namelist():
                return None
            so_anh[0] += 1
            thu_muc_anh.mkdir(parents=True, exist_ok=True)
            f = thu_muc_anh / ("%s_s%02d_%d%s" % (Path(duong_dan).stem, so, so_anh[0], posixpath.splitext(rs[rid2][1])[1]))
            f.write_bytes(z.read(rs[rid2][1]))
            return f.name

        def duyet(cha, bien):
            for el in cha:
                t = ten_the(el)
                if t == "AlternateContent":
                    n = chon_nhanh(el)
                    if n is not None:
                        duyet(n, bien)
                elif t == "grpSp":
                    x = el.find("p:grpSpPr/a:xfrm", NS)
                    b2 = bien
                    if x is not None and x.find("a:chOff", NS) is not None:
                        g = {k: x.find("a:" + k, NS) for k in ("off", "ext", "chOff", "chExt")}
                        kx = bien[2] * int(g["ext"].get("cx")) / max(1, int(g["chExt"].get("cx")))
                        ky = bien[3] * int(g["ext"].get("cy")) / max(1, int(g["chExt"].get("cy")))
                        b2 = (bien[0] + int(g["off"].get("x")) * bien[2] - int(g["chOff"].get("x")) * kx,
                              bien[1] + int(g["off"].get("y")) * bien[3] - int(g["chOff"].get("y")) * ky, kx, ky)
                    duyet(el, b2)
                elif t == "sp":
                    ph = el.find(".//p:nvPr/p:ph", NS)
                    if ph is not None and ph.get("type") in ("dt", "ftr", "sldNum"):
                        continue
                    s = chu_khung(el.find(q("p", "txBody")), dem)
                    nen = el.find("p:spPr/a:blipFill/a:blip", NS)
                    if nen is not None:
                        them("anh", el, bien, file=luu_anh(nen.get(q("r", "embed"))), chu=s or None)
                    elif s.strip():
                        them("chu", el, bien, chu=s)
                    else:
                        them("trong", el, bien)
                elif t == "pic":
                    if el.find("p:nvPicPr/p:nvPr/a:videoFile", NS) is not None or el.find("p:nvPicPr/p:nvPr/a:audioFile", NS) is not None:
                        dem.xem("Có video hoặc âm thanh chèn trong slide PPTX, script chỉ lấy được ảnh bìa.")
                    b = el.find("p:blipFill/a:blip", NS)
                    c = el.find(".//p:cNvPr", NS)
                    them("anh", el, bien, file=luu_anh(b.get(q("r", "embed"))) if b is not None else None,
                         mo_ta=(c.get("descr") if c is not None else None) or None)
                elif t == "graphicFrame":
                    ole = el.find(".//p:oleObj", NS)
                    bang = el.find(".//a:tbl", NS)
                    if ole is not None:
                        ten = ole.get("progId") or "OLE"
                        them("ole", el, bien, loai=ten)
                        if ten.lower().startswith("equation"):
                            dem.xem("Có công thức MathType (%s), không đọc được chữ. Mở slide, chép lại bằng mắt." % ten)
                    elif bang is not None:
                        hang = [[chu_khung(o.find(q("a", "txBody")), dem) for o in h.findall(q("a", "tc"))]
                                for h in bang.findall(q("a", "tr"))]
                        them("bang", el, bien, hang=hang)
                    else:
                        them("khac", el, bien)
                        dem.xem("Có biểu đồ hoặc SmartArt, script không đọc được. Mở slide xem bằng mắt.")

        duyet(goc.find("p:cSld/p:spTree", NS), (0, 0, 1, 1))
        phan_loai_khung_trong(vat)
        ghi = ""
        note = next((d for l, d, n in rs.values() if l == "notesSlide"), None)
        if note:
            for sp in etree.fromstring(z.read(note)).iter(q("p", "sp")):
                h = sp.find(".//p:nvPr/p:ph", NS)
                if h is not None and h.get("type") == "body":
                    ghi = chu_khung(sp.find(q("p", "txBody")), dem)
        if goc.get("show") == "0":
            dem.xem("Slide này đang bị ẩn trong PPTX.")
        ra["slide"].append({"so": so, "doi_tuong": vat, "so_cong_thuc": dem.cong_thuc,
                            "ghi_chu_nguoi_noi": ghi, "can_xem": dem.can_xem})
    return ra


def phan_loai_khung_trong(vat):
    """Hình không chữ: nền của thẻ nếu có chữ nằm trên, khung chờ ảnh nếu đứng một mình."""
    ti = CAO / 608
    chu = [v for v in vat if v["kieu"] in ("chu", "anh", "bang", "ole") and "l" in v]
    cho = []
    for v in vat:
        if v["kieu"] != "trong":
            continue
        if "l" not in v:
            v["kieu"] = "hinh"
            continue
        w, h = v["r"] - v["l"], v["b"] - v["t"]
        co_chu = any(min(v["r"], c["r"]) - max(v["l"], c["l"]) > 0.5 * (c["r"] - c["l"]) and
                     min(v["b"], c["b"]) - max(v["t"], c["t"]) > 0.5 * (c["b"] - c["t"]) for c in chu)
        if w < 90 * ti or h < 60 * ti or w * h > 0.85 * RONG * CAO or co_chu:
            v["kieu"] = "hinh"
        else:
            v["kieu"] = "khung_cho_anh"
            cho.append(v)
    cho.sort(key=lambda v: (round(v["t"] / 40 / ti), v["l"]))
    for i, v in enumerate(cho, 1):
        v["thu_tu"] = i


# ---------------------------------------------------------------- docx
def hop_chu_w(el, dem):
    """Chữ trong các Text Box, hình có chữ. Bản Fallback chép lại đúng nội dung đó nên bỏ qua."""
    ra = []

    def duyet(x):
        for y in x:
            t = ten_the(y)
            if t == "AlternateContent":
                n = chon_nhanh(y)
                if n is not None:
                    duyet(n)
            elif t == "txbxContent":
                ra.extend(filter(None, (chu_w(p, dem).strip() for p in y.iter(q("w", "p")) if hop_gan_nhat(p) is y)))
            elif t:
                duyet(y)

    duyet([el] if ten_the(el) == "AlternateContent" else el)
    return ra


def hop_gan_nhat(p):
    """Text Box trong cùng chứa đoạn này; None nếu đoạn nằm ngay trong thân bài."""
    return next((x for x in p.iterancestors() if ten_the(x) == "txbxContent"), None)


def chu_w(el, dem):
    """Lấy chữ trong một đoạn Word theo đúng thứ tự, gồm công thức và kí hiệu chèn."""
    ra = []
    for x in el:
        t, ns = ten_the(x), etree.QName(x).namespace if isinstance(x.tag, str) else ""
        if ns == NS["m"]:
            if t == "oMath":
                ra.append(dan_cong_thuc(x, dem))
            elif t == "oMathPara":
                ra.extend(dan_cong_thuc(e, dem) for e in x.findall(q("m", "oMath")))
        elif t == "r":
            f = x.find("w:rPr/w:rFonts", NS)
            la_sym = f is not None and "symbol" in ((f.get(q("w", "ascii")) or "") + (f.get(q("w", "hAnsi")) or "")).lower()
            for y in x:
                u = ten_the(y)
                if u == "t":
                    ra.append(giai_symbol(y.text or "", la_sym))
                elif u in ("tab",):
                    ra.append("\t")
                elif u in ("br", "cr"):
                    ra.append("\n")
                elif u == "sym":
                    ma, font = int(y.get(q("w", "char")), 16), (y.get(q("w", "font")) or "").lower()
                    c = SYMBOL.get(ma & 0xFF) if "symbol" in font else {0xF0E0: "→", 0xF0E8: "→"}.get(ma)
                    if c is None:
                        dem.xem("Kí hiệu font %s mã %X không tra được, xem lại bằng mắt." % (font, ma))
                    ra.append(c or "\ufffd")
                elif u in ("object", "pict", "drawing", "AlternateContent"):
                    ole = next((e.get("ProgID") for e in y.iter(q("o", "OLEObject"))), "") or ""
                    if ole.lower().startswith("equation"):
                        dem.cong_thuc += 1
                        dem.xem("Có công thức MathType (%s), không đọc được chữ. Mở file, chép lại bằng mắt." % ole)
                        ra.append("[công thức MathType]")
                    else:
                        hop = hop_chu_w(y, dem)
                        if hop:
                            dem.xem("Có chữ trong Text Box, ghi ở dòng [khung chữ: ...]. Vị trí của nó so với các đoạn quanh đó có thể khác khi nhìn trong Word.")
                            ra.append("[khung chữ: %s]" % " // ".join(hop))
                        if not hop or any(ten_the(k) in ("blip", "imagedata") for k in y.iter()):
                            dem.hinh += 1
                            ra.append("[hình]")
                elif u == "noBreakHyphen":
                    ra.append("-")
                elif u in ("footnoteReference", "endnoteReference"):
                    dem.xem("Có chú thích cuối trang, script không lấy chữ trong đó. Mở Word xem.")
        elif t == "AlternateContent":
            n = chon_nhanh(x)
            ra.append(chu_w(n, dem) if n is not None else "")
        elif t in ("hyperlink", "ins", "smartTag", "sdt", "sdtContent", "fldSimple", "moveTo", "customXml"):
            ra.append(chu_w(x, dem))
    return "".join(ra)


def doc_docx(duong_dan):
    z = zipfile.ZipFile(duong_dan)
    than = etree.fromstring(z.read("word/document.xml")).find(q("w", "body"))
    dem, khoi = Dem(), []

    def duyet(cha):
        for x in cha:
            t = ten_the(x)
            if t == "p":
                s = chu_w(x, dem).rstrip()
                if s:
                    khoi.append({"kieu": "doan", "chu": s})
            elif t == "tbl":
                khoi.append({"kieu": "bang", "hang": [
                    ["\n".join(filter(None, (chu_w(p, dem).strip() for p in o.iter(q("w", "p")) if hop_gan_nhat(p) is None))) for o in h.findall(q("w", "tc"))]
                    for h in x.findall(q("w", "tr"))]})
            elif t in ("sdt", "sdtContent"):
                duyet(x)

    duyet(than)
    if dem.hinh:
        dem.xem("Có %d hình trong file Word (chỗ ghi [hình]), script không lấy ra được. Chữ nằm trong hình cũng phải xem bằng mắt." % dem.hinh)
    so = sum(1 for p in than.iter(q("w", "p")) if p.find("w:pPr/w:numPr", NS) is not None)
    if so:
        dem.xem("Có %d đoạn dùng số hoặc gạch đầu dòng tự động của Word (1. 2. hay A. B.): số, chữ cái đó không có trong nội dung đọc ra." % so)
    return {"file": Path(duong_dan).name, "khoi": khoi, "so_cong_thuc": dem.cong_thuc, "can_xem": dem.can_xem}


def doc_xlsx(duong_dan):
    try:
        import openpyxl
    except ImportError:
        getattr(sys.stderr, "reconfigure", lambda **k: None)(encoding="utf-8", errors="replace")
        sys.exit("Thiếu thư viện openpyxl để đọc .xlsx. Cài bằng: python -m pip install openpyxl")
    wb = openpyxl.load_workbook(duong_dan, data_only=True)
    khoi = []
    for ws in wb:
        khoi.append({"kieu": "doan", "chu": "Trang tính: " + ws.title})
        khoi.append({"kieu": "bang", "hang": [["" if v is None else str(v) for v in h] for h in ws.iter_rows(values_only=True)
                                              if any(v is not None for v in h)]})
    return {"file": Path(duong_dan).name, "khoi": khoi, "so_cong_thuc": 0, "can_xem": []}


# ---------------------------------------------------------------- chuẩn chữ
_CU = "òaóaỏaõaọaòeóeỏeõeọeùyúyủyũyụy"
_MOI = "oàoáoảoãoạoèoéoẻoẽoẹuỳuýuỷuỹuỵ"
_DOI = {}
for _i in range(0, len(_CU), 2):
    _c, _m = _CU[_i:_i + 2], _MOI[_i:_i + 2]
    _DOI.update({_c: _m, _c.upper(): _m.upper(), _c.capitalize(): _m.capitalize()})
_RE_DAU = re.compile("(" + "|".join(map(re.escape, _DOI)) + r")(?![^\W\d_])")
NGHI_VAN = {"ˆ": "thường là φ bị mất font", "\ufffd": "kí tự hỏng", "□": "ô vuông thay cho kí tự thiếu font"}


def chuan_hoa(s):
    """Trả về (chữ đã chuẩn hoá, danh sách đổi, danh sách nghi vấn để người xem lại).

    Dấu thanh đặt ở âm chính như SGK: hoà, hoá, khoẻ, thuỷ. Kí hiệu nghi hỏng thì chỉ báo, không tự đoán."""
    s = unicodedata.normalize("NFC", s)
    doi, nghi = [], []

    def thay(m):
        dau = re.search(r"[^\W\d_]*$", s[:m.start()]).group()
        doi.append("%s%s -> %s%s" % (dau, m.group(), dau, _DOI[m.group()]))
        return _DOI[m.group()]

    ra = _RE_DAU.sub(thay, s)
    r2 = re.sub(r"(?<!\.)\.\.(?!\.)", ".", ra)
    if r2 != ra:
        doi.append("'..' -> '.'")
    ngoai_ct = re.sub(r"\$[^$]*\$", " ", r2)
    for m in re.finditer(r"(?<![\d.,])\d+\.(?:\d{1,2}|\d{4,})(?![\d.])", ngoai_ct):
        nghi.append("Số thập phân %s: SGK dùng dấu phẩy" % m.group())
    for c in sorted(set(r2)):
        if c in NGHI_VAN:
            nghi.append("Có '%s': %s" % (c, NGHI_VAN[c]))
        elif 0xE000 <= ord(c) <= 0xF8FF:
            nghi.append("Có kí tự U+%04X thuộc vùng riêng của font, tra lại nguồn" % ord(c))
    return r2, doi, nghi


# ---------------------------------------------------------------- ghi ra
def viet_md(d):
    o = ["# " + d["file"], ""]
    if "slide" in d:
        o.append("Toạ độ đã quy về khung %d x %d. Công thức nằm giữa hai dấu $." % (RONG, CAO))
        for s in d["slide"]:
            o += ["", "## Slide %d" % s["so"], ""]
            for v in s["doi_tuong"]:
                vt = "l=%d t=%d r=%d b=%d" % (v["l"], v["t"], v["r"], v["b"]) if "l" in v else "không rõ vị trí"
                if v["kieu"] == "chu":
                    o.append("- [chữ] %s: %s" % (vt, v["chu"].replace("\n", " // ")))
                elif v["kieu"] == "anh":
                    o.append("- [ảnh] %s: %s %s" % (vt, v.get("file") or "không lấy được file", v.get("mo_ta") or ""))
                elif v["kieu"] == "khung_cho_anh":
                    o.append("- [khung chờ ảnh số %d] %s" % (v["thu_tu"], vt))
                elif v["kieu"] == "bang":
                    o.append("- [bảng] " + vt)
                    o += ["    " + " | ".join(c.replace("\n", " // ") for c in h) for h in v["hang"]]
                elif v["kieu"] in ("ole", "khac"):
                    o.append("- [%s] %s: %s" % (v["kieu"], vt, v.get("loai", "")))
            if s["ghi_chu_nguoi_noi"]:
                o += ["", "Ghi chú người nói: " + s["ghi_chu_nguoi_noi"].replace("\n", " // ")]
            o += ["- CẦN XEM: " + c for c in s["can_xem"]]
    else:
        for k in d["khoi"]:
            if k["kieu"] == "doan":
                o += [k["chu"], ""]
            else:
                o += [" | ".join(c.replace("\n", " // ") for c in h) for h in k["hang"]] + [""]
        o += ["- CẦN XEM: " + c for c in d["can_xem"]]
    return "\n".join(o) + "\n"


def moi_chu(d):
    if isinstance(d, dict):
        for k, v in d.items():
            if k in ("chu", "ghi_chu_nguoi_noi") and isinstance(v, str):
                yield v
            else:
                yield from moi_chu(v)
    elif isinstance(d, list):
        for v in d:
            if isinstance(v, str):
                yield v
            else:
                yield from moi_chu(v)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Đọc pptx, docx, xlsx, md, txt, giữ cả công thức")
    ap.add_argument("file", nargs="+")
    ap.add_argument("--ra", default="nguon", help="thư mục ghi kết quả")
    ap.add_argument("--khung", help="template.story hoặc 1920x1080: quy toạ độ PPTX về khung này (mặc định 1080x608)")
    a = ap.parse_args()
    if a.khung:
        global RONG, CAO
        try:
            RONG, CAO = doc_khung(a.khung)
        except ValueError:
            ap.error("--khung cần file .story hoặc dạng 1920x1080")
    ra = Path(a.ra)
    ra.mkdir(parents=True, exist_ok=True)
    for f in map(Path, a.file):
        duoi = f.suffix.lower()
        if duoi == ".pptx":
            d = doc_pptx(f, ra / "anh")
        elif duoi == ".docx":
            d = doc_docx(f)
        elif duoi == ".xlsx":
            d = doc_xlsx(f)
        elif duoi in (".md", ".txt"):
            d = {"file": f.name, "khoi": [{"kieu": "doan", "chu": x} for x in f.read_text(encoding="utf-8-sig").splitlines() if x.strip()],
                 "so_cong_thuc": 0, "can_xem": []}
        else:
            print("%s: chưa đọc được đuôi %s. PDF thì mở xem bằng mắt vì công thức hay bị vỡ." % (f.name, duoi))
            continue
        ten = f.stem + duoi.replace(".", "_")
        (ra / (ten + ".json")).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        (ra / (ten + ".md")).write_text(viet_md(d), encoding="utf-8")
        ct = d.get("so_cong_thuc", 0) + sum(s["so_cong_thuc"] for s in d.get("slide", []))
        print("%s -> %s.md" % (f.name, ra / ten))
        if "slide" in d:
            print("  Toạ độ theo khung %d x %d%s" % (RONG, CAO, "" if a.khung else ". Template cỡ khác thì chạy lại với --khung template.story"))
            dem = lambda k: sum(v["kieu"] == k for s in d["slide"] for v in s["doi_tuong"])
            print("  %d slide, %d khung chữ, %d ảnh, %d khung chờ ảnh, %d công thức" % (
                len(d["slide"]), dem("chu"), dem("anh"), dem("khung_cho_anh"), ct))
        else:
            print("  %d đoạn hoặc bảng, %d công thức" % (len(d["khoi"]), ct))
        doi, nghi = {}, []
        for s in moi_chu(d):
            _, x, y = chuan_hoa(s)
            for k in x:
                doi[k] = doi.get(k, 0) + 1
            nghi += [k for k in y if k not in nghi]
        if doi:
            print("  Chính tả nên đổi: " + ", ".join("%s (%d)" % kv for kv in sorted(doi.items(), key=lambda kv: -kv[1])[:12]))
        for x in d["can_xem"] + ["Slide %d: %s" % (s["so"], c) for s in d.get("slide", []) for c in s["can_xem"]] + nghi:
            print("  CẦN XEM: " + x)


if __name__ == "__main__":
    main()
