#!/usr/bin/env python3
"""Đọc và tạo các vật trên slide Storyline: khung chữ, hộp, ảnh, lời giảng, mốc thời gian, nút chuyển slide.

Thư viện dùng chung, không chạy trực tiếp. Mọi mẫu XML ở đây chép theo file thật do Storyline 360 bản 3.130 ghi ra.
"""
import datetime
import html
import os
import random
import re
import unicodedata
from pathlib import Path

from lxml import etree

from story_io import KHONG, RE_GUID, STORY, THEME, LoiStory, cac_con, con, doi_guid, ds_slide, guid_moi, ma_ngan, md5, ten_the

NS_DOC = {"xsi": "http://www.w3.org/2001/XMLSchema-instance", "xsd": "http://www.w3.org/2001/XMLSchema"}
CO_CHU = {"textBox", "rect", "roundRect", "oval", "pentagonArrow", "roundDiagCorner", "btn", "ph", "arrow", "freeForm"}
TIM_CTX = ("tmCtx", "txtTmCtx", "sndTmCtx", "vidTmCtx", "paraTmCtx")


def _so(v):
    """Số viết như Storyline: tối đa 5 chữ số lẻ, không đuôi .0"""
    return ("%.5f" % float(v)).rstrip("0").rstrip(".") or "0"


def _g(s):
    return re.sub("@G", lambda _: guid_moi(), s)


# ================================================================ đọc vật
def ten_vat(e):
    """Tên hiện trên Timeline của Storyline: tên người dùng đặt, nếu không thì 'Text Box 3'."""
    if (e.get("typeName") or "").strip():
        return e.get("typeName").strip()
    so = e.get("id") or ""
    return "%s %s" % (e.get("name") or ten_the(e), so) if so not in ("", "-1") else (e.get("name") or ten_the(e))


def lop(goc):
    """[(tên lớp, phần tử chứa shapeLst)]; lớp gốc của slide có tên rỗng."""
    ra = [("", goc)]
    ds = con(goc, "sldLayerLst")
    for i, x in enumerate(ds if ds is not None else [], 1):
        if ten_the(x) == "sldLayer":
            ra.append((x.get("name") or "Lớp %d" % i, x))
    return ra


def ds_vat(chua):
    """Các vật trong một lớp, theo thứ tự ghi trong file."""
    x = con(chua, "shapeLst")
    return [e for e in x if isinstance(e.tag, str)] if x is not None else []


def tim_ctx(e):
    c = con(e, "tmCtxLst")
    return next((x for x in c if ten_the(x) in TIM_CTX), None) if c is not None else None


def moc(e):
    """(bắt đầu, độ dài, giữ tới hết slide), tính bằng mili giây."""
    c = tim_ctx(e)
    if c is None:
        return 0, 0, True
    return int(float(c.get("start") or 0)), int(float(c.get("dur") or 0)), c.get("untilEnd") == "true"


def do_dai(goc):
    """Độ dài slide (ms) đang hiện trên Timeline."""
    t = con(goc, "tmProps")
    return int(float(t.get("min") or 0)) if t is not None else 0


def ds_doan(e):
    """Các đoạn có mốc riêng (hiệu ứng By Paragraph), xếp theo thứ tự trên khung chữ."""
    p = con(e, "parLst")
    return sorted((x for x in p if ten_the(x) == "p"), key=lambda x: int(x.get("start") or 0)) if p is not None else []


def chu_cua(e):
    p = con(e, "plain")
    if (p is None or not p.text) and con(e, "stateLst") is not None:       # vật có trạng thái: chữ nằm ở trạng thái Normal
        p = next((q for x in hinh_trang_thai(e) for q in [con(x, "plain")] if q is not None and q.text), None)
    return (p.text or "").replace("\r\n", "\n").replace("\r", "\n") if p is not None else ""


def hinh_trang_thai(e):
    """Các hình có chữ riêng nằm trong những trạng thái (Normal, Hover,...) của một vật."""
    d = con(e, "stateLst")
    return [x for s in (d if d is not None else []) if isinstance(s.tag, str) for x in (con(s, "shapeLst") if con(s, "shapeLst") is not None else [])
            if isinstance(x.tag, str) and con(x, "text") is not None and con(x, "text").text]


def o_bang(e):
    """[(hàng, cột, ô)] của một bảng, đếm từ 1. Chữ của ô nằm trong thuộc tính text chứ không phải thẻ <text>."""
    ra = []
    for t in e.iter() if ten_the(e) == "table" else []:
        if ten_the(t) == "rows":
            for i, h in enumerate([x for x in t if isinstance(x.tag, str)], 1):
                for j, c in enumerate([x for x in con(h, "cells") if isinstance(x.tag, str)], 1):
                    ra.append((i, j, c))
    return ra


def khoi_o(c):
    """Chữ của một ô bảng, cùng dạng với khoi_cua."""
    v = etree.Element("textBox")
    etree.SubElement(v, "text").text = c.get("text")
    return khoi_cua(v)


def chu_o(c):
    return "\n".join("".join(m["chu"] for m in k["manh"]) for k in khoi_o(c))


def dat_chu_o(c, khoi, he_so):
    s = tai_lieu(khoi, he_so)[0]
    c.set("text", s.replace("\r\n", "\n").replace("\n", "\r\n") if "\r\n" in (c.get("text") or "") else s)


def hop_cua(e):
    x = con(e, "loc")
    return tuple(float(x.get(k)) for k in "ltrb") if x is not None else (0.0, 0.0, 0.0, 0.0)


def hieu_ung(e):
    """[(vào hoặc ra, loại, giây, từng đoạn hay cả khối, hướng)]"""
    ra, a = [], con(e, "animEffect")
    for x in a if a is not None else []:
        for y in x:
            if isinstance(y.tag, str):
                m = re.search(r"([\d.]+)S", y.get("dur") or "")
                ra.append(("vào" if ten_the(x) == "entr" else "ra", ten_the(y), float(m.group(1)) if m else 0.0,
                           y.get("lvl") == "txt1", y.get("dir") or "none"))
    return ra


def tai_lieu_cua(e):
    """Cây <Document> chứa chữ có định dạng, hoặc None."""
    t = con(e, "text")
    if t is None or "<" not in (t.text or ""):
        return None
    try:
        return etree.fromstring(t.text.strip().lstrip("\ufeff").encode("utf-8"))
    except etree.XMLSyntaxError:
        return None


def doan_chu(e):
    """[(chữ, kiểu)] của từng mảnh chữ; kiểu là dict thuộc tính gốc (FontFamily, FontSize...)."""
    d = tai_lieu_cua(e)
    return [(x.get("Text") or "", dict(con(x, "Style").attrib) if con(x, "Style") is not None else {})
            for x in (d.iter() if d is not None else []) if ten_the(x) == "Span"]


def khoi_cua(e):
    """Chữ của một vật dưới dạng khoi (xem tai_lieu) với kiểu gốc giữ nguyên, để sửa rồi ghi lại bằng dat_chu."""
    d, ra = tai_lieu_cua(e), []
    for b in (x for x in (d.iter() if d is not None else []) if ten_the(x) == "Block"):
        s = con(b, "Style")
        manh = [{"chu": (x.get("Text") or "").replace("\n", "").replace("\r", "\n"), "kieu": dict(con(x, "Style").attrib) if con(x, "Style") is not None else {}}
                for x in b if ten_the(x) == "Span"]
        ra.append({"kieu": dict(s.attrib) if s is not None else {}, "manh": manh})
    return ra


def so_doan(e):
    """Số đoạn có chữ (Enter); xuống dòng bằng Shift+Enter vẫn là một đoạn. Bằng số mốc phải khai khi cho hiện từng đoạn."""
    return sum(1 for b in khoi_cua(e) if "".join(m["chu"] for m in b["manh"]).strip())


def tim_vat(goc, khoa):
    """Tìm vật theo '#5' (số thứ tự mà doc_story.py in ra), tên trên Timeline, hoặc chính dòng chữ trong vật.
    Vật nằm trên lớp thì viết 'Tên lớp>#0'. Trả về (phần tử, lỗi)."""
    ten_lop, _, k = str(khoa).rpartition(">")
    chua = next((c for t, c in lop(goc) if t.strip().lower() == ten_lop.strip().lower()), None)
    if chua is None:
        return None, "không có lớp '%s'. Có: %s" % (ten_lop, ", ".join(t for t, _ in lop(goc)[1:]) or "(slide không có lớp nào)")
    ds, k = ds_vat(chua), k.strip()
    if re.fullmatch(r"#\d+", k):
        i = int(k[1:])
        return (ds[i], None) if i < len(ds) else (None, "không có vật %s, slide chỉ có #0 tới #%d" % (k, len(ds) - 1))
    gon = lambda s: re.sub(r"\s+", " ", unicodedata.normalize("NFC", s or "")).strip().lower()
    for cach in (ten_vat, chu_cua):
        trung = [e for e in ds if gon(cach(e)) == gon(k)]
        if len(trung) == 1:
            return trung[0], None
        if trung:
            return None, "có %d vật cùng là '%s' (%s), hãy dùng số #" % (len(trung), k, ", ".join("#%d" % ds.index(e) for e in trung))
    return None, "không thấy vật '%s'. Chạy doc_story.py --slide để xem tên và số #" % k


def con_cua(goc, e):
    """Mọi vật bên trong một nhóm, kể cả nhóm lồng nhau."""
    ra, g = [], (e.get("g") or "").lower()
    for x in e.getparent():
        if isinstance(x.tag, str) and (x.get("parentG") or "").lower() == g:
            ra += [x] + (con_cua(goc, x) if ten_the(x) == "group" else [])
    return ra


def kieu_chu(goi, e, cd, he_so):
    """Cách trình bày chữ của một vật: lấy theo mảnh chữ dài nhất, để chữ thay vào trông như chữ cũ."""
    khoi, mac = khoi_cua(e), chu_mac_dinh(goi, e, cd, he_so)
    manh = [(len(m["chu"].strip()), -i, m["kieu"]) for i, m in enumerate(m for k in khoi for m in k["manh"])]
    q = max(manh, key=lambda x: x[:2])[2] if manh else {}
    dau = khoi[0]["kieu"] if khoi else {}
    hinh = ten_the(e) != "textBox"
    tm, o = con(e, "textMargin"), hop_cua(e)
    le = [float(tm.get(k) or -1) if tm is not None else -1 for k in "ltrb"]
    le = [m if v < 0 else v for v, m in zip(le, (10, 5, 10, 5))]
    f = kieu_manh(q, mac, cd, he_so)
    return {"font": {k: f[k] for k in ("ten", "pt", "dam", "nghieng")}, "mau": f["mau"], "kieu": dict(q), "kieu_doan": dict(dau),
            "le": (round((le[0] + le[2]) / 2, 2), round((le[1] + le[3]) / 2, 2)), "gian": float(dau.get("LineSpacing") or 20) / 20, "can": can_cua(e, dau, mac),
            "can_doc": can_doc_cua(e, mac),
            "co_gian": e.get("autoFit") == "resize" or not hinh and e.get("autoFit") == "def", "o": o}


# ================================================================ khung slide, font và màu của chủ đề
def khung_slide(goi):
    """(rộng, cao) của slide. Dự án mới tạo còn layout cỡ 720x540 nên đọc cỡ khai trong story.xml trước, không có mới đoán từ vật trên slide."""
    for x in goi.cay(STORY).iter():
        if isinstance(x.tag, str) and ten_the(x) == "prop" and x.get("id") == "15":
            c = con(x, "sz")
            if c is not None and float(c.get("w") or 0) > 0 and float(c.get("h") or 0) > 0:
                return float(c.get("w")), float(c.get("h"))
    for t in sorted(goi.ten_part(), key=lambda t: "/slides/" not in t):
        if re.match(r"story/slide(s|Layouts|Masters)/[^/]+\.xml$", t):
            for x in goi.cay(t).iter():
                if ten_the(x) == "sldSz" and float(x.get("w") or 0) > 0:
                    return float(x.get("w")), float(x.get("h"))
    return 1080.0, 608.0


def chu_de(goi, goc):
    """{"layout": đường dẫn, "master": đường dẫn, "major", "minor", "mau": {"dk1": "000000", ...}} của slide."""
    if not hasattr(goi, "_chu_de"):
        goi._chu_de, cha = {}, {}
        for t in goi.ten_part():
            if re.match(r"story/slideMasters/_rels/", t):
                for x in goi.cay(t):
                    cha[(x.get("Target") or "").lstrip("/")] = t.replace("/_rels", "")[:-5]
        for t in goi.ten_part():
            if re.match(r"story/slideLayouts/[^/]+\.xml$", t):
                goi._chu_de[goi.cay(t).get("internalG")] = (t, cha.get(t))
    lay, mas = goi._chu_de.get(goc.get("layoutG"), (None, None))
    ra = {"layout": lay, "master": mas, "major": "Arial", "minor": "Arial", "mau": {}}
    if mas and goi.co(mas):
        m = goi.cay(mas)
        f = con(m, "fonts")
        if f is not None:
            ra.update(major=f.get("major") or "Arial", minor=f.get("minor") or "Arial")
        for c in con(m, "clrLst") if con(m, "clrLst") is not None else []:
            if con(c, "srgbClr") is not None:
                ra["mau"][ten_the(c)] = con(c, "srgbClr").get("val")
    for nguon in (goi.cay(lay) if lay and goi.co(lay) else None, goc):      # layout rồi slide có thể khai bảng màu riêng, đè lên master
        for c in con(nguon, "clrLst") if nguon is not None and con(nguon, "clrLst") is not None else []:
            x = next((y for y in c.iter() if ten_the(y) == "srgbClr"), None) if isinstance(c.tag, str) else None
            if x is not None:
                ra["mau"][ten_the(c)] = x.get("val")
    return ra


def sac_do(h, g):
    """Ô sáng, tối trong bảng màu của Storyline: số sau dấu phẩy của 'custom2,0a' hoặc thẻ <grad>."""
    r = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    if h.upper() == "FFFFFF" and g:
        r = [{6: .95, 7: .85, 8: .75, 9: .65, 10: .5}.get(g, 1)] * 3
    elif g in (6, 7, 8):
        r = [c + (1 - c) * {6: .8, 7: .6, 8: .4}[g] for c in r]
    elif g in (9, 10):
        r = [c * {9: .75, 10: .5}[g] for c in r]
    return "".join("%02X" % round(c * 255) for c in r)


def ten_font(v, cd):
    """'+major' là font tiêu đề của chủ đề, '+minor' là font nội dung."""
    v = (v or "+minor").split(",")[0].strip()
    return cd["major"] if v == "+major" else cd["minor"] if v == "+minor" else v


def mau_the(c, cd):
    """Màu từ thẻ <clr>: (r, g, b, độ đục 0-255), hoặc None."""
    x, s = con(c, "srgbClr"), con(c, "schemeClr")
    v = x.get("val") if x is not None else cd["mau"].get(s.get("val")) if s is not None else None
    if not v:
        return None
    if x is None and con(c, "grad") is not None:
        v = sac_do(v, int(con(c, "grad").get("val") or 0))
    r, g, b = (int(v[i:i + 2], 16) for i in (0, 2, 4))
    for k in ("lumMod", "shade"):
        m = con(c, k)
        if m is not None:
            r, g, b = (int(t * float(m.get("val")) / 100000) for t in (r, g, b))
    a = con(c, "alpha")
    return r, g, b, round(255 * float(a.get("val")) / 100000) if a is not None else 255


def mau_chu(v, cd):
    """'#1F497D' giữ nguyên, 'dk2,00' đổi theo bảng màu của chủ đề."""
    if (v or "").startswith("#"):
        return v
    ten, _, g = (v or "dk1").partition(",")
    return "#" + sac_do(cd["mau"].get(ten, "000000"), int(g or "0", 16))


def chu_mac_dinh(goi, e, cd, he_so):
    """Kiểu của phần chữ không ghi gì riêng. Storyline lấy từ khung chữ, không có thì từ khung cùng loại trên layout,
    rồi trên slide master (khung chữ thường theo khung 'body' của master)."""
    p = con(e, "ph")
    loai, nguon = p.get("type") if p is not None else "body", []
    for t in (cd["master"], cd["layout"]):
        for x in ds_vat(goi.cay(t)) if t and goi.co(t) else []:
            l = con(x, "ph").get("type") if con(x, "ph") is not None else None
            if l and (l == loai or l == "body" and loai != "title"):
                nguon.append(x)
    ra = {"ten": cd["major" if loai == "title" else "minor"], "pt": 18 / he_so, "dam": False, "nghieng": False, "mau": mau_chu("dk1", cd),
          "can": "giua" if loai == "title" else None, "doc": None}
    for x in nguon + [e]:
        f = con(con(x, "bG"), "defaultFont")
        if x is not e and x.get("vertAlign") in ("t", "m", "b"):
            ra["doc"] = x.get("vertAlign")
        if f is None:
            continue
        if f.get("name"):
            ra["ten"] = ten_font(f.get("name"), cd)
        if f.get("sz"):
            ra["pt"] = float(f.get("sz")) / he_so
        if f.get("style"):
            ra["dam"], ra["nghieng"] = "Bold" in f.get("style"), "Italic" in f.get("style")
        if mau_the(con(f, "clr"), cd):
            ra["mau"] = "#%02X%02X%02X" % mau_the(con(f, "clr"), cd)[:3]
    return ra


def kieu_manh(q, mac, cd, he_so):
    """Kiểu thật của một mảnh chữ: thuộc tính ghi riêng, thiếu cái nào lấy mặc định cái đó."""
    co = lambda k, m: q[k] == "True" if k in q else m
    return dict(ten=ten_font(q["FontFamily"], cd) if q.get("FontFamily") else mac["ten"], pt=round(float(q["FontSize"]) / he_so, 2) if q.get("FontSize") else round(mac["pt"], 2),
                dam=co("FontIsBold", mac["dam"]), nghieng=co("FontIsItalic", mac["nghieng"]),
                mau=mau_chu(q["ForegroundColor"], cd) if q.get("ForegroundColor") else mac["mau"],
                chi_so={"Superscript": "tren", "Subscript": "duoi"}.get(q.get("Elevation")))


def can_cua(e, kieu_doan, mac):
    """Căn ngang của một đoạn: trai, giua hoặc phai."""
    hinh, b = ten_the(e) != "textBox", {"l": "trai", "c": "giua", "r": "phai"}
    return {"Left": "trai", "Center": "giua", "Right": "phai", "Justify": "trai"}.get(kieu_doan.get("Justification")) or mac["can"] or (
        b.get(e.get("defHorzOvr"), "giua") if hinh else b.get(e.get("defHorzAlign"), "trai"))


def can_doc_cua(e, mac):
    v = e.get("vertAlign")
    return {"t": "tren", "m": "giua", "b": "duoi"}.get(v if v in ("t", "m", "b") else mac["doc"], "tren" if ten_the(e) == "textBox" else "giua")


# ================================================================ tiêu đề khung phát
PLAYER = "story/playerProps.xml"


def _o_tieu_de(goi, sua=False):
    if not goi.co(PLAYER):
        return None
    return next((x for x in (goi.sua if sua else goi.cay)(PLAYER).iter() if isinstance(x.tag, str) and x.get("name") == "title_text"), None)


def tieu_de_player(goi):
    """Tên bài hiện phía trên khung phát khi xem (Player > Title). Không đặt thì trả về ''."""
    x = _o_tieu_de(goi)
    return html.unescape(x.get("value") or "").strip() if x is not None else ""


def dat_tieu_de_player(goi, chu):
    x = _o_tieu_de(goi, True)
    if x is None:
        return False
    # Storyline ghi như HtmlEncode của .NET: kí tự 160 tới 255 thành &#192;
    x.set("value", "".join("&#%d;" % ord(c) if 160 <= ord(c) <= 255 else c for c in html.escape(chu.strip(), quote=True).replace("&#x27;", "&#39;")))
    return True


# ================================================================ mốc thời gian
def dat_moc(e, bat_dau=None, dai=None, den_het=None):
    c = tim_ctx(e)
    if c is None:
        raise LoiStory("Vật '%s' không có thông tin thời gian" % ten_vat(e))
    if bat_dau is not None:
        c.set("start", str(max(0, int(round(bat_dau)))))
    if dai is not None:
        c.set("dur", str(max(250, int(round(dai)))))
    if den_het is not None:
        c.set("untilEnd", "true" if den_het else "false")


def giu_den_het(goc):
    """Vật (hoặc đoạn) đang tắt đúng lúc slide hết thì đổi thành 'Show until end', để khi slide dài ra nó không biến mất sớm."""
    het = do_dai(goc)
    for e in ds_vat(goc):
        for x in [e] + ds_doan(e) if ten_the(e) not in ("sound", "video") else []:
            b, d, h = moc(x)
            if not h and tim_ctx(x) is not None and b + d >= het - 100:
                dat_moc(x, dai=het - b, den_het=True)


def dat_do_dai(goc, ms):
    """Đặt độ dài slide và kéo theo mọi vật đang để 'Show until end'. Trả về vật bị hụt mốc."""
    ms = int(round(ms))
    con(goc, "tmProps").set("min", str(ms))
    con(goc, "tmProps").set("cur", "0")
    hut = []
    for e in ds_vat(goc):
        for x in [e] + ds_doan(e):
            b, d, h = moc(x)
            if h:
                dat_moc(x, dai=ms - b)
            elif ten_the(e) != "sound" and b + d > ms:
                dat_moc(x, dai=ms - b)
            if b >= ms and ten_the(e) != "sound":
                hut.append(ten_vat(e))
    return hut


# ================================================================ chữ
def tai_lieu(khoi, he_so):
    """Đổi danh sách đoạn thành chuỗi <Document> và chữ thường.

    khoi: [{"can": "trai|giua|phai", "gian_dong": None, "manh": [{"chu", "font", "pt", "dam", "nghieng", "gach", "mau", "kieu"}]}]
    'kieu' (tuỳ chọn) là dict thuộc tính Storyline có sẵn, dùng khi thay chữ mà giữ định dạng của template."""
    d = etree.Element("Document", nsmap=NS_DOC)
    noi = etree.SubElement(d, "Content")
    dong = []
    for i, k in enumerate(khoi):
        b = etree.SubElement(noi, "Block")
        cuoi = i == len(khoi) - 1
        _kieu_khoi(etree.SubElement(b, "Style"), k)
        manh = [m for m in k["manh"] if m["chu"]] or [dict((k["manh"] or [{}])[0], chu="")]
        for j, m in enumerate(manh):
            x = etree.SubElement(b, "Span")
            x.set("Text", m["chu"].replace("\n", "\r") + ("\n" if j == len(manh) - 1 and not cuoi else ""))
            f = etree.SubElement(x, "Style")
            for a, v in kieu_xml(m, he_so).items():
                f.set(a, v)
        dong.append("".join(m["chu"] for m in manh))
    return etree.tostring(d, encoding="unicode", pretty_print=True).rstrip("\n"), "\n".join(dong)


def kieu_xml(m, he_so):
    k = dict(m.get("kieu") or {})
    if m.get("font"):
        k["FontFamily"] = m["font"]
    if m.get("pt"):
        k["FontSize"] = ("%.6f" % (m["pt"] * he_so)).rstrip("0").rstrip(".")
    for a, t in (("dam", "FontIsBold"), ("nghieng", "FontIsItalic"), ("gach", "FontIsUnderline")):
        if m.get(a) is not None and (m[a] or t in k or a == "dam"):
            k[t] = "True" if m[a] else "False"
    if m.get("mau"):
        k["ForegroundColor"] = k["LinkColor"] = m["mau"].upper() if m["mau"].startswith("#") else m["mau"]
    if m.get("chi_so"):
        k["Elevation"] = {"tren": "Superscript", "duoi": "Subscript"}[m["chi_so"]]
    return k


def _kieu_khoi(s, k):
    for a, v in (k.get("kieu") or {}).items():
        s.set(a, v)
    if k.get("can"):
        s.set("Justification", {"trai": "Left", "giua": "Center", "phai": "Right"}[k["can"]])
    if k.get("gian_dong"):
        if k["gian_dong"] == 30:
            s.set("LineSpacingRule", "SinglePt5")
        s.set("LineSpacing", str(k["gian_dong"]))


def _noi_dung_doan(khoi, he_so, cuoi):
    c, manh = etree.Element("Content"), khoi["manh"]
    b = etree.SubElement(c, "Block")
    _kieu_khoi(etree.SubElement(b, "Style"), khoi)
    for j, m in enumerate(manh):
        x = etree.SubElement(b, "Span")
        x.set("Text", m["chu"].replace("\n", "\r") + ("\n" if j == len(manh) - 1 and not cuoi else ""))
        k = kieu_xml(m, he_so)
        if k.get("FontSize"):                       # ở đây Storyline ghi cỡ chữ thật, không nhân hệ số
            k["FontSize"] = ("%.4f" % (float(k["FontSize"]) / he_so)).rstrip("0").rstrip(".")
        f = etree.SubElement(x, "Style")
        for a, v in k.items():
            f.set(a, v)
    if not cuoi:                                    # Storyline luôn thêm một đoạn trống cùng kiểu ở cuối
        b = etree.SubElement(c, "Block")
        _kieu_khoi(etree.SubElement(b, "Style"), khoi)
        x = etree.SubElement(b, "Span")
        x.set("Text", "")
        x.append(etree.fromstring(etree.tostring(f)))
    return etree.tostring(c, encoding="unicode", pretty_print=True).rstrip("\n")


def _doan_xml(khoi, moc_doan, slide_ms, he_so):
    """<parLst> cho hiệu ứng By Paragraph: mỗi đoạn không trống một <p>, ghi theo thứ tự ngược như Storyline."""
    ds, vi, k = [], 0, 0
    for i, d in enumerate(khoi):
        c = "".join(m["chu"] for m in d["manh"])
        if c.strip():
            b = int(moc_doan[k] if k < len(moc_doan) else moc_doan[-1] if moc_doan else 0)
            k += 1
            p = etree.fromstring(_g('<p g="@G" verG="@G" timeManagerVisibilityLocked="false" typeName="" start="%d" end="%d" hide="false" lock="false">'
                                    '<tmProps g="@G" verG="@G" cur="0" min="5000" visible="true" hideAll="false"/><tmCtxLst version="2">'
                                    '<paraTmCtx g="@G" verG="@G" start="%d" dur="%d" min="250" max="0" hasMax="false" alwysShw="false" untilEnd="true" '
                                    'assetStart="0" name="" tmStartCustom="false" tmDurCustom="false" tmAlwaysCustom="false" tmUntilEndCustom="false"/>'
                                    '</tmCtxLst><text/><fmtText/></p>' % (vi, vi + len(c.rstrip()), b, max(250, slide_ms - b))))
            con(p, "text").text = c
            con(p, "fmtText").text = _noi_dung_doan(d, he_so, i == len(khoi) - 1)
            ds.append(p)
        vi += len(c) + 1
    return list(reversed(ds))


def dat_chu(e, khoi, he_so, moc_doan=None, slide_ms=None):
    """Thay toàn bộ chữ của một vật. moc_doan: mốc hiện từng đoạn (hiệu ứng By Paragraph).
    Không truyền moc_doan mà vật đang hiện từng đoạn thì giữ các mốc cũ."""
    if moc_doan is None and ds_doan(e):
        moc_doan = [moc(x)[0] for x in ds_doan(e)]
        so = sum(1 for k in khoi if "".join(m["chu"] for m in k["manh"]).strip())
        moc_doan = (moc_doan + moc_doan[-1:] * so)[:so]
    if moc_doan and not slide_ms:
        slide_ms = do_dai(e.getparent().getparent())
    s, thuong = tai_lieu(khoi, he_so)
    t = con(e, "text")
    if t is None:                                       # hộp chưa có chữ thì chưa có thẻ text
        t = etree.Element("text")
        con(e, "hLink").addnext(t)
    t.text = s
    con(e, "plain").text = thuong
    p = con(e, "parLst")
    if p is not None:
        for x in list(p):
            p.remove(x)
        if moc_doan:
            p.extend(_doan_xml(khoi, moc_doan, slide_ms or 0, he_so))
            dat_moc(e, min(moc_doan), (slide_ms or 0) - min(moc_doan), True)
    for ten in ("localizedPlainText", "issues"):
        x = con(e, ten)
        if x is not None:
            x.text = None
            for y in list(x):
                x.remove(y)


# ================================================================ tạo vật mới
_THOI = ('<tmProps g="@G" verG="@G" cur="0" min="5000" visible="true" hideAll="false"/><tmCtxLst version="2"><{the} g="@G" verG="@G" '
         'start="{b}" dur="{d}" min="250" max="0" hasMax="false" alwysShw="false" untilEnd="{h}" assetStart="0" name=""{them}/></tmCtxLst>'
         '<childLst/><trigLst/><stateLst/>')
_NET = ('<lineStyle w="{w}" scale="1" cap="def" join="def" dash="cstm" cmpnd="cstm"><arrow scale="1"><begin type="def" sz="def"/>'
        '<end type="def" sz="def"/></arrow></lineStyle><gradOvrlyFill type="def" style="def" rot="none" angle="3.4028235E+38" blendMode="def" '
        'alpha="-1" scale="-1" reverse="none" adjustY="-2147483648" overlayFillType="{phu}"><centerPt x="-1" y="-1"/><fillRect l="0" t="0" r="0" b="0"/>'
        '<stops>' + "".join('<stop g="@G" verG="@G" pos="%s"><clr><schemeClr val="accent1"/><tint val="%s"/><satMod val="160000"/></clr></stop>' % x
                            for x in ((0, 66000), (50, 44500), (100, 23500))) + '</stops></gradOvrlyFill>'
        '<shdw sz="-3.4028235E+38" blur="-3.4028235E+38" angle="-3.4028235E+38" dist="-3.4028235E+38"><preset val="cstm" mode="cstm"/><clr/></shdw>')
_LK = '<hLink enabled="false" trigG="%s"/>' % KHONG
_QUAY = ('<dialData dialType="None" varG="%s" defVarG="%s" updateAction="drag" increment="1" rotation="180" rotationIndicatorOffsetDegrees="0" '
         'indicatorPaintMode="Always"><values start="0" end="12"/><rotationPoint xOffset="0" yOffset="0"/></dialData><langText/><langAltText/>' % (KHONG, KHONG))
_DUOI_CHU = ('<textMargin l="{0}" t="{1}" r="{0}" b="{1}"/><bounds l="{2}" t="{3}" r="{4}" b="{5}"/><resize fontNm="" fontSz="0"/>'
             '<margins l="0" t="0" r="0" b="0"/><parLst/><plain/><localizedPlainText/><issues/><hLinkLst/>')
_GOC = ('g="@G" verG="@G" timeManagerVisibilityLocked="false" typeName="" id="-1" name="{ten}" state="{st}" zOrder="0" editCtx="Normal" initState="" '
        'handCur="true" rot="-1" acc="true"')
_GOC_CHU = ' autoFit="{co}" shdw="none" wrap="true" scrollOverflow="none" rtl="false" defHorzAlign="l" horzAlign="not" vertAlign="{doc}" textDir="{huong}"'
_KHONG_BONG = ('<shdw sz="100" blur="5" angle="90" dist="5"><preset val="noShdw" mode="noShdw"/><clr><srgbClr val="000000"/><alpha val="43137"/></clr></shdw>')


def _duoi_chu(w, h, le):
    """Lề và vùng chữ. Lề mặc định 10 và 5 thì Storyline ghi là -1."""
    a, b = (-1, -1) if tuple(le) == (10, 5) else le
    return _DUOI_CHU.format(_so(a), _so(b), _so(le[0]), _so(le[1]), _so(w - le[0]), _so(h - le[1]))


def _morph():
    return '<propBag><prop><key>morphKey</key><val><str>%s</str></val></prop></propBag>' % ma_ngan(guid_moi())


def _vi_tri(o, khung):
    return '<sldSz w="%s" h="%s"/><loc l="%s" t="%s" r="%s" b="%s"/>' % (_so(khung[0]), _so(khung[1]), *(_so(v) for v in o))


def _hu(kieu):
    """kieu: {"loai": "fade", "ms": 500, "huong": "l|r|t|b|none", "tung_doan": False, "ra": False} hoặc None"""
    if not kieu:
        return "<animEffect/>"
    m = '<{0} dur="PT{1}S" lvl="{2}" easingDir="none" easingType="lin" dir="{3}"/>'
    s = "<animEffect><entr>" + m.format(kieu.get("loai", "fade"), _so(kieu.get("ms", 500) / 1000), "txt1" if kieu.get("tung_doan") else "none", kieu.get("huong", "none")) + "</entr>"
    if kieu.get("ra"):
        s += "<exit>" + m.format("fade", _so(kieu.get("ms", 500) / 1000), "none", "none") + "</exit>"
    return s + "</animEffect>"


def dat_hieu_ung(e, kieu):
    a = con(e, "animEffect")
    a.getparent().replace(a, etree.fromstring(_hu(kieu)))


def _dung(s, ten):
    e = etree.fromstring(_g(s))
    e.set("typeName", ten or "")
    return e


def _tm(the, bat_dau, dai, den_het, them=""):
    return _THOI.format(the=the, b=int(bat_dau), d=max(250, int(dai)), h="true" if den_het else "false", them=them)


def tao_chu(ten, o, khung, khoi, he_so, bat_dau, dai, den_het, le=(10, 5), can_doc="tren", hu=None, moc_doan=None, slide_ms=None):
    w, h = o[2] - o[0], o[3] - o[1]
    le = (min(le[0], w / 2), min(le[1], h / 2))
    goc = next((m for k in khoi for m in k["manh"] if m["chu"].strip()), {})
    e = _dung('<textBox ' + _GOC.format(ten="Text Box", st="107271") + _GOC_CHU.format(co="none", doc={"tren": "t", "giua": "m", "duoi": "b"}[can_doc], huong="horz") + '>'
              + _tm("txtTmCtx", bat_dau, dai, den_het) + "<bG>" + _NET.format(w=0, phu="Default")
              + '<defaultFont name="+minor" sz="12" style="Regular" cap="none">%s</defaultFont></bG>' % _mau(goc.get("mau") if (goc.get("mau") or "").startswith("#") else None)
              + _vi_tri(o, khung) + _hu(dict(hu, tung_doan=bool(moc_doan)) if hu else None) + _LK + "<text/>" + _morph() + _QUAY
              + _duoi_chu(w, h, le) + "</textBox>", ten)
    # kiểu mặc định của khung lấy theo chữ đầu tiên, để sau này người dùng gõ thêm vẫn đúng font, đúng cỡ
    ten_f, co = goc.get("font") or "+minor", _so((goc.get("pt") or 18) * he_so)
    f = con(con(e, "bG"), "defaultFont")
    f.set("name", ten_f)
    f.set("sz", co)
    f.set("style", "Bold" if goc.get("dam") else "Regular")
    con(e, "resize").set("fontNm", ten_f)
    con(e, "resize").set("fontSz", co)
    dat_chu(e, khoi, he_so, moc_doan, slide_ms)
    return e


def _mau(v, mac_dinh="#000000"):
    v = (v or mac_dinh).lstrip("#")
    return '<clr><srgbClr val="%s"/>%s</clr>' % (v[:6].upper(), '<alpha val="%d"/>' % round(int(v[6:8], 16) / 255 * 100000) if len(v) == 8 else "")


def tao_hop(ten, o, khung, bat_dau, dai, den_het, nen=None, vien=None, do_day=1, bo_goc=0.0, hu=None):
    """Hình chữ nhật. bo_goc: 0 là vuông, 0,5 là bo tròn hết; tính theo cạnh ngắn."""
    the = "roundRect" if bo_goc else "rect"
    s = ('<%s ' % the + _GOC.format(ten="Rectangle", st="107271") + _GOC_CHU.format(co="def", doc="not", huong="not").replace('wrap="true"', 'wrap="none"') + '>'
         + _tm("txtTmCtx", bat_dau, dai, den_het)
         + "<bG>" + ("<solidFill>%s</solidFill>" % _mau(nen) if nen else "<noFill/>") + ("<solidLine>%s</solidLine>" % _mau(vien) if vien else "<noLine/>")
         + _NET.format(w=_so(do_day if vien else 1), phu="None").split("<shdw")[0] + _KHONG_BONG + '<foreClr><schemeClr val="dk1"/></foreClr></bG>'
         + _vi_tri(o, khung) + _hu(hu) + _LK + _morph())
    if bo_goc:
        s += '<prstGeom><roundedCorners vertexSet="false"/></prstGeom>' + _QUAY + '<rndC rTL="{0}" rTR="{0}" rBL="{0}" rBR="{0}" DefAll="0.16666667" usePc="true"/>'.format(_so(bo_goc))
    else:
        s += _QUAY
    return _dung(s + _DUOI_CHU.format(-1, -1, 0, 0, 0, 0) + "</%s>" % the, ten)


def tao_anh(ten, o, khung, bat_dau, dai, den_het, asset, hu=None):
    s = ('<pic ' + _GOC.format(ten="Picture", st="107335") + ' assetG="%s" imgSet="true" blend="srcCpy" useFileName="true" freeForm="false">' % asset
         + _tm("tmCtx", bat_dau, dai, den_het) + "<bG>" + _NET.format(w=0, phu="Default") + "</bG>" + _vi_tri(o, khung) + _hu(hu) + _LK + _morph() + '<altTextGenerationData originalText=""/>' + _QUAY
         + '<picFormat><offset/><tile/><sourceRect l="0" t="0" r="0" b="0"/><pic><brightness/><contrast/><recolor><clr/></recolor><blend><clr/></blend></pic></picFormat></pic>')
    return _dung(s, ten)


def tao_am(ten, khung, dai, asset, phu_de=None, am_luong=50, bat_dau=0):
    """Lời giảng: tự phát, nằm trên timeline nên kéo thanh tua là lời chạy theo."""
    o = (-38, khung[1] - 29, -8, khung[1])
    s = ('<sound ' + _GOC.format(ten="Audio", st="106503") + ' assetG="%s">' % asset
         + _tm("sndTmCtx", bat_dau, dai, False, ' audioStart="0"') + "<bG>" + _NET.format(w=0, phu="Default") + "</bG>" + _vi_tri(o, khung) + "<animEffect/>" + _LK + _morph() + _QUAY
         + '<sndProps volume="%d" mute="false" loop="false" playAll="false" advMode="auto"%s/></sound>' % (am_luong, ' ccG="%s"' % phu_de if phu_de else ""))
    return _dung(s, ten)


def them_vat(goc, e):
    """Đặt vật lên trên cùng của lớp gốc, đánh số thứ tự lớp tiếp theo."""
    ds = con(goc, "shapeLst")
    z = [int(x.get("zOrder")) for x in ds if isinstance(x.tag, str) and (x.get("zOrder") or "").isdigit() and not x.get("parentG")]
    e.set("zOrder", str(max(z, default=-1) + 1))
    ds.append(e)
    return e


def xoa_vat(goc, e):
    """Bỏ một vật khỏi slide. Nhóm thì bỏ cả các vật con; vật con thì nhóm cũng quên nó đi."""
    g, ds = (e.get("g") or "").lower(), e.getparent()
    if ds is None:
        return
    for x in [x for x in ds if isinstance(x.tag, str) and (x.get("parentG") or "").lower() == g]:
        xoa_vat(goc, x)
    for x in ds:
        for y in cac_con(con(x, "childLst"), "g") if ten_the(x) == "group" else []:
            if (y.text or "").strip().lower() == g:
                y.getparent().remove(y)
    ds.remove(e)


def tao_nhom(goc, ten, vat, khung, bat_dau, dai, den_het, hu=None):
    """Gom các vật mới tạo (đã nằm trên slide) thành một nhóm, để người dùng kéo cả công thức như một vật.
    Theo file thật: mốc thời gian nằm ở từng vật con, còn hiệu ứng nằm ở nhóm."""
    o = [hop_cua(x) for x in vat]
    o = (min(x[0] for x in o), min(x[1] for x in o), max(x[2] for x in o), max(x[3] for x in o))
    e = _dung('<group ' + _GOC.format(ten="Group", st="107015") + ">" + _tm("tmCtx", bat_dau, dai, den_het) + "<bG>" + _NET.format(w=0, phu="Default") + "</bG>"
              + _vi_tri(o, khung) + _hu(hu) + _LK + _morph() + _QUAY + "</group>", ten)
    them_vat(goc, e)
    e.set("zOrder", min((x.get("zOrder") for x in vat), key=int))
    for i, x in enumerate(vat):
        x.set("parentG", e.get("g"))
        x.set("zOrder", str(i))
        dat_hieu_ung(x, None)
        etree.SubElement(con(e, "childLst"), "g").text = x.get("g")
    return e


def dat_khung(goc, e, o):
    """Đưa vật tới khung mới. Nhóm thì chỉ dời chỗ, kéo theo các vật con."""
    cu = hop_cua(e)
    if ten_the(e) == "group":
        dx, dy = o[0] - cu[0], o[1] - cu[1]
        for x in con_cua(goc, e):
            c = hop_cua(x)
            for k, v in zip("ltrb", (c[0] + dx, c[1] + dy, c[2] + dx, c[3] + dy)):
                con(x, "loc").set(k, _so(v))
        o = (o[0], o[1], cu[2] + dx, cu[3] + dy)
    for k, v in zip("ltrb", o):
        con(e, "loc").set(k, _so(v))
    b = con(e, "bounds")                                # vùng chữ bên trong lớn nhỏ theo khung
    if b is not None and b.get("r"):
        b.set("r", _so(float(b.get("r")) + (o[2] - o[0]) - (cu[2] - cu[0])))
        b.set("b", _so(float(b.get("b")) + (o[3] - o[1]) - (cu[3] - cu[1])))


def dat_moc_doan(e, ms, he_so, slide_ms, hu=None):
    """Cho từng đoạn của khung chữ có sẵn hiện ở một mốc riêng (By Paragraph), chữ và định dạng giữ nguyên."""
    dat_chu(e, khoi_cua(e), he_so, list(ms), slide_ms)
    if not any(x[3] for x in hieu_ung(e) if x[0] == "vào"):
        dat_hieu_ung(e, dict(hu or {"loai": "fade", "ms": 500}, tung_doan=True))


def doi_anh(goi, part, e, tep, o=None):
    """Thay ảnh trong một khung ảnh có sẵn; mốc và hiệu ứng giữ nguyên."""
    tep = Path(tep)
    g, _ = them_media(goi, tep.read_bytes(), tep.name)
    e.set("assetG", g)
    for x in cac_con(e, "crop"):                        # vùng cắt tính theo điểm ảnh của ảnh cũ
        e.remove(x)
    if o:
        for k, v in zip("ltrb", o):
            con(e, "loc").set(k, _so(v))
    gan_media(goi, part, g)


def dat_ghi_chu(goc, s):
    """Ghi phần Notes của slide."""
    d = etree.Element("Document", nsmap=NS_DOC)
    noi, dong = etree.SubElement(d, "Content"), (s or "").strip().replace("\r", "").split("\n")
    for i, c in enumerate(dong):
        b = etree.SubElement(noi, "Block")
        etree.SubElement(b, "Style")
        etree.SubElement(b, "Span").set("Text", c + ("\n" if i < len(dong) - 1 else ""))
    x = con(goc, "note")
    if x is None:
        x = etree.Element("note")
        (con(goc, "propBag") if con(goc, "propBag") is not None else con(goc, "shapeLst")).addnext(x)
    x.text = etree.tostring(d, encoding="unicode", pretty_print=True).rstrip("\n")


# ================================================================ ảnh, audio, phụ đề
LOAI = {".png": ("media", "Png", "image/png"), ".jpg": ("media", "Jpeg", "image/jpeg"), ".jpeg": ("media", "Jpeg", "image/jpeg"),
        ".gif": ("media", "Gif", "image/gif"), ".bmp": ("media", "Bmp", "image/bmp"), ".vtt": ("media", "Vtt", "text/vtt"), ".mp3": ("audio", "Mp3", "audio/mp3")}
_BR = {1: (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0), 2: (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160, 0)}
_SR = {3: (44100, 48000, 32000), 2: (22050, 24000, 16000), 0: (11025, 12000, 8000)}


def do_mp3(b):
    """{"kenh", "tan", "mau", "ms"} của file MP3, đã trừ phần đệm đầu cuối do bộ mã hoá thêm vào.

    Đối chiếu với 18 audio do Storyline tự nhập: 16 file khớp từng mẫu, 2 file còn lại Storyline đổi tần số
    lấy mẫu nhưng độ dài vẫn trùng. Vì vậy không cần ffprobe."""
    i, n, khung, mau, tan, kenh, dem = 0, len(b), 0, 0, None, None, 0
    while b[i:i + 3] == b"ID3":
        i += 10 + ((b[i + 6] & 127) << 21 | (b[i + 7] & 127) << 14 | (b[i + 8] & 127) << 7 | b[i + 9] & 127) + (10 if b[i + 5] & 16 else 0)
    while i + 4 <= n:
        h = int.from_bytes(b[i:i + 4], "big")
        v, lop_am, br, sf = h >> 19 & 3, h >> 17 & 3, h >> 12 & 15, h >> 10 & 3
        if h >> 21 != 0x7FF or v == 1 or lop_am != 1 or br in (0, 15) or sf == 3:
            i += 1
            continue
        s, k = _SR[v][sf], 1 if h >> 6 & 3 == 3 else 2
        dai = (144 if v == 3 else 72) * _BR[1 if v == 3 else 2][br] * 1000 // s + (h >> 9 & 1)
        if tan is None:
            tan, kenh = s, k
            o = i + 4 + ((17 if k == 1 else 32) if v == 3 else (9 if k == 1 else 17))
            if b[o:o + 4] in (b"Xing", b"Info"):
                f = int.from_bytes(b[o + 4:o + 8], "big")
                p = o + 8 + 4 * bool(f & 1) + 4 * bool(f & 2) + 100 * bool(f & 4) + 4 * bool(f & 8)
                x = int.from_bytes(b[p + 21:p + 24], "big")
                dem = (x >> 12) + (x & 0xFFF)
                i += dai
                continue
        khung += 1
        mau += 1152 if v == 3 else 576
        i += dai
    if not khung:
        raise LoiStory("không đọc được file MP3 (hỏng, hoặc chỉ đổi đuôi chứ không phải MP3)")
    mau = max(mau - dem, 0)
    return {"kenh": kenh, "tan": tan, "mau": mau, "ms": round(mau * 1000 / tan)}


def _gio(t=None):
    t = datetime.datetime.fromtimestamp(t).astimezone() if t else datetime.datetime.now().astimezone()
    return t.isoformat(timespec="microseconds")


def _kho(goi, ten):
    """Danh sách media trong story.xml hoặc theme.xml (hai lớp mediaLst lồng nhau)."""
    goc = goi.sua(ten)
    cha = con(goc, "mediaLst") if ten == STORY else con(goc, "assetLst")
    x = con(cha, "mediaLst")
    if x is None:
        raise LoiStory("%s không có mediaLst như mong đợi, bản Storyline này khác bản đã biết" % ten)
    return x


def ban_ghi_media(goi):
    """{GUID viết thường: (phần tử, md5 của tệp)}"""
    ra = {}
    for x in con(con(goi.cay(STORY), "mediaLst"), "mediaLst"):
        c = con(x, "md5Checksum")
        if isinstance(x.tag, str) and x.get("g"):
            ra[x.get("g").lower()] = (x, (con(c, "stream").text or "").strip().lower() if c is not None and con(c, "stream") is not None else "")
    return ra


def tep_media(goi, g):
    """Đường dẫn trong gói của một media theo GUID, hoặc None."""
    if not g or not RE_GUID.fullmatch(g):       # khai nền ảnh nhưng chưa chọn ảnh
        return None
    dau = "story/media/R%s." % ma_ngan(g)
    return next((t for t in goi.ten_part() if t.startswith(dau)), None)


def them_media(goi, b, ten, tu=None, thuoc=None):
    """Đăng ký một tệp ảnh, MP3 hoặc VTT vào story.xml và theme.xml. Trả về (GUID, bản ghi). Tệp trùng nội dung thì dùng lại."""
    duoi = os.path.splitext(ten)[1].lower()
    if duoi not in LOAI:
        raise LoiStory("%s: Storyline chưa nhận đuôi %s qua script này. Đổi sang PNG, JPG, GIF hoặc MP3" % (ten, duoi or "(trống)"))
    the, loai, kieu = LOAI[duoi]
    ma = md5(b)
    for g, (x, m) in ban_ghi_media(goi).items():
        if m == ma and ten_the(x) == the and tep_media(goi, g):
            return x.get("g"), x
    g, duong = guid_moi(), str(tu or ten)
    x = etree.Element(the)
    for k, v in (("g", g), ("verG", guid_moi()), ("type", loai), ("displayName", os.path.basename(ten)), ("origFile", duong), ("source", duong), ("useCnt", "0"),
                 ("bytes", str(len(b))), ("modDT", _gio(os.path.getmtime(tu)) if tu and os.path.exists(tu) else _gio()), ("addDT", _gio())):
        x.set(k, v)
    if loai == "Vtt":
        etree.SubElement(x, "aiCaptions").attrib.update({"modified": "false", "needsApproval": "false"})
    else:
        etree.SubElement(x, "langAltText")
    c = etree.SubElement(x, "md5Checksum")
    etree.SubElement(c, "stream").text = etree.SubElement(c, "source").text = ma
    if the == "audio":
        m = do_mp3(b)
        bit = m["mau"] * m["kenh"] * 2
        x.set("hasClosedCaptions", "false")
        x.set("origBytes", str(len(b)))
        x.set("origModDT", x.get("modDT"))
        p = etree.SubElement(x, "props")
        for k, v in (("valid", "true"), ("file", ""), ("bytes", bit + 78), ("channels", m["kenh"]), ("samples", m["tan"]), ("bits", bit),
                     ("sampleCnt", m["mau"]), ("startPt", 78), ("mp3", "false"), ("origFile", duong)):
            p.set(k, str(v))
    for k, v in (thuoc or {}).items():
        x.set(k, v)
    goi.khai_duoi(duoi[1:], kieu)
    goi.ghi("story/media/R%s%s" % (ma_ngan(g), ".jpg" if duoi == ".jpeg" else duoi), b)
    goi.khai_duoi("jpg", "image/jpeg") if duoi == ".jpeg" else None
    _dong_bo_media(goi, x)
    if loai == "Vtt":
        for t in (STORY, THEME):
            goi.them_quan_he(t, "media", "/story/media/R%s.vtt" % ma_ngan(g))
    return g, x


def _dong_bo_media(goi, x):
    """Bản ghi media phải giống hệt nhau ở story.xml và theme.xml."""
    for t in (STORY, THEME):
        kho = _kho(goi, t)
        cu = next((y for y in kho if isinstance(y.tag, str) and y.get("g") == x.get("g")), None)
        moi = etree.fromstring(etree.tostring(x, with_tail=False))
        if cu is not None:
            kho.replace(cu, moi)
        else:
            truoc = next((y for y in kho if ten_the(y) in ("audio", "video")), None) if ten_the(moi) in ("media", "svgasset") else None
            if truoc is None:                               # Storyline xếp ảnh và phụ đề trước, video và âm thanh sau
                kho.append(moi)
            else:
                truoc.addprevious(moi)


def media_dang_dung(goi):
    """GUID của mọi media mà slide, layout, player... đang trỏ tới (bỏ qua chính hai danh sách media)."""
    ra = set()
    for t in goi.ten_part():
        if not t.endswith(".xml") or t == "docProps/summary.xml":
            continue
        if t in (STORY, THEME):
            kho = _kho(goi, t)
            for x in goi.cay(t).iter():
                # thẻ prop giữ bảng "<GUID>.CreatedVersion" của mọi vật từng tạo, không phải chỗ dùng
                if isinstance(x.tag, str) and ten_the(x) != "prop" and not any(y is kho for y in x.iterancestors()):
                    ra.update(m.lower() for v in list(x.attrib.values()) + [x.text or ""] for m in RE_GUID.findall(v))
        else:
            ra.update(m.lower() for m in RE_GUID.findall(goi.doc(t).decode("utf-8", "replace")))
    for g, (x, _) in ban_ghi_media(goi).items():
        if g in ra and x.get("ClosedCaptionsAssetGuid"):
            ra.add(x.get("ClosedCaptionsAssetGuid").lower())
    return ra


def noi_media(goi):
    """{tệp media trong gói: [các phần đang nối tới nó]}"""
    ra = {}
    for r in goi.ten_part():
        if r.endswith(".rels"):
            for x in goi.cay(r):
                t = (x.get("Target") or "").lstrip("/") if isinstance(x.tag, str) else ""
                if t.startswith("story/media/"):
                    ra.setdefault(t, []).append(r)
    return ra


def noi_thua(goi, part):
    """Quan hệ media của một slide mà nội dung slide không còn nhắc tới: [(phần tử, GUID)]. File thật không bao giờ có."""
    r = goi.ten_rels(part)
    if not goi.co(r):
        return []
    co = {m.lower() for m in RE_GUID.findall(goi.doc(part).decode("utf-8", "replace"))}
    theo = {tep_media(goi, g): g for g in ban_ghi_media(goi)}
    ra = []
    for x in goi.cay(r):
        g = theo.get((x.get("Target") or "").lstrip("/")) if isinstance(x.tag, str) else None
        if g and g not in co:
            ra.append((x, g))
    return ra


def don_media(goi, truoc):
    """Gỡ những audio và ảnh vừa hết chỗ dùng. Trả về (số tệp, số byte).
    Storyline tìm tệp qua quan hệ (.rels) của slide: một bản ghi mà không phần nào nối tới sẽ làm nó báo
    'Some assets are causing a problem' lúc mở, nên phải gỡ cả quan hệ cũ lẫn bản ghi."""
    for s in ds_slide(goi, True):
        if noi_thua(goi, s.part):
            goi.sua(goi.ten_rels(s.part))
            for x, _ in noi_thua(goi, s.part):
                x.getparent().remove(x)
    con_noi = noi_media(goi)
    thua, n, byte = truoc - media_dang_dung(goi), 0, 0
    thua |= {g for g in ban_ghi_media(goi) if tep_media(goi, g) not in con_noi}
    for g in [g for g in ban_ghi_media(goi) if g in thua]:
        t = tep_media(goi, g)
        for p in (STORY, THEME):
            for x in [x for x in _kho(goi, p) if isinstance(x.tag, str) and (x.get("g") or "").lower() == g]:
                x.getparent().remove(x)
        for r in [r for r in goi.ten_part() if r.endswith(".rels")] if t else []:
            if ("/" + t).encode() in goi.doc(r):
                goc = goi.sua(r)
                for x in [x for x in goc if (x.get("Target") or "").lstrip("/") == t]:
                    goc.remove(x)
        if t:
            byte += len(goi.doc(t))
            goi.xoa(t)
            n += 1
    return n, byte


def gan_media(goi, part, g):
    """Khai quan hệ từ slide tới tệp media (mỗi tệp một lần)."""
    t = tep_media(goi, g)
    if not t:
        raise LoiStory("Gói thiếu tệp của media %s" % g)
    if not any((x.get("Target") or "").lstrip("/") == t for x in goi.rels(part)):
        goi.them_quan_he(part, "media", "/" + t)


def them_loi_giang(goi, part, mp3, phu_de=None, tu=None, am_luong=50, khung=(1080, 608)):
    """Gắn lời giảng vào lớp gốc của slide. phu_de: nội dung VTT; tu: [(từ, bắt đầu, kết thúc)] giây. Trả về độ dài (ms)."""
    mp3 = Path(mp3)
    b = mp3.read_bytes()
    try:
        m = do_mp3(b)
    except LoiStory as e:
        raise LoiStory("%s: %s" % (mp3.name, e))
    g, x = them_media(goi, b, mp3.name)
    v = x.get("ClosedCaptionsAssetGuid")
    if phu_de and not v:
        v, _ = them_media(goi, phu_de.encode("utf-8"), mp3.stem + ".vtt")
        x.set("ClosedCaptionsAssetGuid", v)
        x.set("hasClosedCaptions", "true")
    if tu and con(x, "wordTimings") is None:
        w = etree.Element("wordTimings")
        for c, a, z in tu:
            etree.SubElement(w, "wordTiming").attrib.update({"word": c, "start": str(round(a * 1000)), "end": str(round(z * 1000))})
        con(x, "md5Checksum").addnext(w)
    _dong_bo_media(goi, x)
    goc = goi.sua(part)
    gan_media(goi, part, g)
    if v:
        gan_media(goi, part, v)
    them_vat(goc, tao_am("", khung, m["ms"], g, v, am_luong))
    nav = con(goc, "navData")
    if nav is not None:
        nav.set("seek", "true")
    return m["ms"]


# ================================================================ lời giảng đã có trong slide
def _giay(s):
    p = s.strip().replace(",", ".").split(":")
    return sum(float(x) * 60 ** i for i, x in enumerate(reversed(p)))


def doc_phu_de(s):
    """Đọc VTT hoặc SRT thành [(bắt đầu, kết thúc, chữ)], tính bằng giây."""
    ra = []
    for khoi in re.split(r"\n\s*\n", s.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")):
        m = re.search(r"((?:\d+:)?\d+:\d+[.,]\d+)\s*-->\s*((?:\d+:)?\d+:\d+[.,]\d+)[^\n]*\n(.*)", khoi, re.S)
        if m and m.group(3).strip():
            ra.append((_giay(m.group(1)), _giay(m.group(2)), re.sub(r"<[^>]+>", "", " ".join(m.group(3).split()))))
    return ra


def tu_trong_cau(cau):
    """Chia đều thời gian mỗi câu phụ đề cho các từ trong câu; sai số chừng 0,3 giây."""
    ra = []
    for a, b, s in cau:
        w = [x for x in s.split() if re.search(r"\w", x)]
        dai = [len(x) + 1.5 for x in w]
        t, tong = a, sum(dai) or 1
        for x, d in zip(w, dai):
            ra.append((x.strip(".,;:!?…\"'()[]"), t, t + (b - a) * d / tong))
            t += (b - a) * d / tong
    return ra


def loi_cua_audio(goi, x, cc=""):
    """Lời đọc của một bản ghi audio, thời gian tính từ đầu file: ([(từ, bắt đầu, kết thúc)], [(bắt đầu, kết thúc, câu)], mốc từng từ có chính xác không)."""
    cc = cc if cc and cc != KHONG else x.get("ClosedCaptionsAssetGuid") or ""
    tep = tep_media(goi, cc) if cc and cc != KHONG else None
    cau = doc_phu_de(goi.doc(tep).decode("utf-8-sig", "replace")) if tep else []
    w = con(x, "wordTimings")
    tu = [(y.get("word") or "", int(y.get("start")) / 1000, int(y.get("end")) / 1000) for y in w if ten_the(y) == "wordTiming"] if w is not None else []
    return tu or tu_trong_cau(cau), cau, bool(tu)


def loi_giang(goi, part):
    """Lời giảng tự phát trên lớp gốc: [{"ten", "bat_dau", "dai", "tu", "cau", "chinh_xac", "vat"}], thời gian tính theo timeline của slide (giây).

    chinh_xac: True khi có mốc từng từ do Storyline tạo, False khi nội suy từ phụ đề."""
    goc, kho, ra = goi.cay(part), None, []
    for e in ds_vat(goc):
        p = con(e, "sndProps")
        if ten_the(e) != "sound" or p is None or p.get("advMode") != "auto" or "true" in (p.get("loop"), p.get("playAll")):
            continue                                    # lặp hoặc phát xuyên slide là nhạc nền, không phải lời giảng
        kho = kho or ban_ghi_media(goi)
        x = kho.get((e.get("assetG") or "").lower(), (None, ""))[0]
        if x is None:
            continue
        b, d, _ = moc(e)
        cat = int(float(tim_ctx(e).get("audioStart") or tim_ctx(e).get("assetStart") or 0)) / 1000
        tu, cau, chinh = loi_cua_audio(goi, x, p.get("ccG"))
        doi = lambda t: t - cat + b / 1000
        ra.append({"ten": x.get("displayName") or "", "bat_dau": b, "dai": d, "chinh_xac": chinh, "vat": e,
                   "tu": [(c, doi(a), doi(z)) for c, a, z in tu], "cau": [(doi(a), doi(z), c) for a, z, c in cau]})
    return ra


# ================================================================ trigger và nút chuyển slide
def ds_trigger(goc):
    """[(vật hoặc slide sở hữu, thẻ trig, thẻ data)] trên mọi lớp."""
    ra = []
    for t in goc.iter():
        if ten_the(t) == "trig" and con(t, "data") is not None and ten_the(t.getparent()) == "trigLst":
            ra.append((t.getparent().getparent(), t, con(t, "data")))
    return ra


def _khong_dau(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
    return "".join(c for c in s if not unicodedata.combining(c)).replace("đ", "d")


def dich_nhay(data):
    """Trigger chuyển slide này đi đâu: 'next', 'prev', GUID của slide, hoặc None nếu không phải trigger chuyển slide."""
    if data.get("action") != "jumpToSlide":
        return None
    s = con(data, "slide")
    return s.get("jumpG").lower() if s is not None and s.get("jumpG") else {"next": "next", "prev": "prev"}.get(data.get("actSubType"))


def huong_nut(e, data, rong, truoc=None, sau=None):
    """Nút có trigger chuyển slide là nút tới (1), nút lùi (-1) hay liên kết tới một slide cụ thể (0).

    Xét lần lượt: tên đặt trong Storyline, đích hiện tại có đúng là slide liền sau hoặc liền trước không, rồi vị trí sát mép.
    truoc, sau: GUID của slide liền trước và liền sau."""
    d = dich_nhay(data)
    if d in ("next", "prev"):
        return 1 if d == "next" else -1
    t = _khong_dau(e.get("typeName") or "")
    c = _khong_dau(chu_cua(e) or " ".join(chu_cua(x) for x in e.iter() if ten_the(x) in CO_CHU and x is not e)[:60])
    t = re.sub(r"[\W_]+", " ", t + " " + c if len(c.split()) <= 3 else t)      # chữ trên nút: "Tiếp tục", "Quay lại"
    if re.search(r"next|tiep|\bphai\b|right|forward", t):
        return 1
    if re.search(r"back|prev|\blui\b|\btrai\b|left|truoc|quay lai", t):
        return -1
    if d and d == (sau or "").lower():
        return 1
    if d and d == (truoc or "").lower():
        return -1
    l, _, r, _ = hop_cua(e)
    if 0 < r - l < 0.12 * rong:
        return 1 if (l + r) / 2 > 0.9 * rong else -1 if (l + r) / 2 < 0.1 * rong else 0
    return 0


def them_nhay(goi, e, dich):
    """Gắn cho vật một trigger bấm vào thì chuyển slide, chép theo trigger thật có sẵn trong bài. Trả về False nếu bài chưa có trigger nào để chép."""
    for s in ds_slide(goi, True):
        for chu, t, d in ds_trigger(goi.cay(s.part)):
            if d.get("action") == "jumpToSlide" and d.get("event") == "OnClick" and ten_the(chu) not in ("sld", "sldLayer"):
                m = etree.fromstring(etree.tostring(t, with_tail=False))
                doi_guid(m)
                con(e, "trigLst").append(m)
                dat_nhay(con(m, "data"), dich)
                return True
    return False


def dat_nhay(data, dich=None):
    """dich: 'next', 'prev' hoặc GUID của slide cần tới."""
    data.set("action", "jumpToSlide")
    s = con(data, "slide")
    if s is None:
        s = etree.SubElement(data, "slide")
        s.set("showNav", "false")
    if dich in ("next", "prev"):
        data.set("actSubType", dich)
        s.attrib.pop("jumpG", None)
    else:
        data.set("actSubType", "spec")
        s.set("jumpG", dich)
