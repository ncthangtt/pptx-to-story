#!/usr/bin/env python3
"""Đo chữ, dàn công thức và kiểm tra bố cục. dung_story.py gọi thư viện này trước khi ghi file.

    python bo_cuc.py cong-thuc "T = 2π√{{l|g}}" --anh ct.png     xem trước một công thức
    python bo_cuc.py font [ke_hoach.json]                        máy đã cài đủ font chưa, font nào thiếu kí tự

Ký pháp công thức: {tử|mẫu}  √{...}  √[3]{...}  vec{F}  bar{v}  hat{ABC}  cung{AB}  x^{2}  v_{0}  "m/s" (chữ đứng)
Chữ thường: $ω$ là kí hiệu (tự dùng font công thức), **từ khoá** là in đậm, \\n là xuống dòng.
"""
import argparse
import json
import os
import re
import struct
import sys
import tempfile
import unicodedata
from functools import lru_cache
from pathlib import Path

try:
    from fontTools.ttLib import TTFont
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    getattr(sys.stderr, "reconfigure", lambda **k: None)(encoding="utf-8", errors="replace")
    sys.exit("Thiếu thư viện. Cài bằng: python -m pip install fonttools pillow lxml")

from doc_nguon import chuan_hoa

PX = 96 / 72              # chữ 1 pt hiện ra 1,3333 px trên khung slide, dù slide cỡ nào
LE_NGANG, LE_DOC = 10, 5  # lề trong mặc định của khung chữ Storyline (px)
MAU = {"chu": "#000000", "hop": "#EFEBE3", "khung_anh": "#F4F1EA", "vien": "#9A948A"}
FONT_MAC_DINH = {
    "dau_muc": {"ten": "Arial", "pt": 24, "dam": True},
    "noi_dung": {"ten": "Arial", "pt": 20},
    "cong_thuc": {"ten": "Cambria Math", "pt": 20},
    "chu_thich": {"ten": "Arial", "pt": 16, "nghieng": True},
}
# Chỉ để đo tạm khi máy thiếu font. Bề rộng gần giống, không dùng cho sản phẩm.
THAY_THE = {
    "arial": ["Liberation Sans", "Arimo", "Helvetica"],
    "cambria math": ["Cong Thuc", "STIX Two Math", "STIXGeneral", "Caladea", "DejaVu Serif"],
    "times new roman": ["Liberation Serif", "Tinos"],
}
# Chiều cao dòng tự nhiên (lần cỡ chữ), chỉ dùng khi font chưa cài nên không đọc được số thật
CAO_TU_NHIEN = {"arial": 1.15, "cambria math": 1.172, "cambria": 1.172, "times new roman": 1.149, "open sans": 1.362, "calibri": 1.221}
CO_CHI_SO, NHAC_CHI_SO = 0.6, {"tren": -0.245, "duoi": 0.12}      # Superscript, Subscript: cỡ và độ nhấc (theo cỡ chữ gốc)
CAO_MUON = 1.4            # dòng có kí tự phải mượn font khác: đo trên file thật với chữ ₀ trong Arial


# ================================================================ font
def thu_muc_font():
    if os.name == "nt":
        ds = [Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts",
              Path(os.environ.get("LOCALAPPDATA", ".")) / "Microsoft/Windows/Fonts"]
    else:
        ds = [Path("/usr/share/fonts"), Path("/usr/local/share/fonts"), Path.home() / ".fonts",
              Path.home() / ".local/share/fonts", Path("/Library/Fonts"), Path("/System/Library/Fonts"),
              Path.home() / "Library/Fonts"]
    return [d for d in ds if d.is_dir()]


THEM = [Path(__file__).resolve().parents[2] / "font"]        # có font Cong Thuc: cùng bề rộng với Cambria Math


@lru_cache(None)
def danh_muc():
    """Danh sách font của máy. Quét lần đầu mất vài giây nên nhớ lại trong thư mục tạm."""
    nho, cu, moi = Path(tempfile.gettempdir()) / "storyline_font_2.json", {}, {}
    try:
        cu = json.loads(nho.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    for d in THEM + thu_muc_font():
        for f in sorted(Path(d).rglob("*")):
            if f.suffix.lower() not in (".ttf", ".otf", ".ttc"):
                continue
            try:
                khoa = "%s|%d|%d" % (f, f.stat().st_size, f.stat().st_mtime)
                moi[khoa] = cu[khoa] if khoa in cu else _doc_ten_font(f)
            except Exception:
                moi["%s|hỏng" % f] = []
    if moi != cu:
        try:
            nho.write_text(json.dumps(moi), encoding="utf-8")
        except OSError:
            pass
    return [dict(m, ho=set(m["ho"])) for ds in moi.values() for m in ds]


def _doc_ten_font(f):
    so, ttc, ra = 1, f.suffix.lower() == ".ttc", []
    if ttc:
        with open(f, "rb") as h:
            so = struct.unpack(">I", h.read(12)[8:12])[0]
    for i in range(so):
        tt = TTFont(str(f), fontNumber=i if ttc else -1, lazy=True)
        n, o = tt["name"], tt["OS/2"]
        goc_ho = {(n.getDebugName(16) or n.getDebugName(1) or "").lower()} - {""}
        ra.append({"file": str(f), "so": i, "ho": sorted({(n.getDebugName(k) or "").lower() for k in (1, 16)} - {""}),
                   "nghieng": bool(o.fsSelection & 1), "dam": o.usWeightClass, "bien": "fvar" in tt})
        if "fvar" in tt:       # Windows coi mỗi độ đậm của font biến thiên là một font riêng: "Mulish Black", "Mulish Light"
            for x in tt["fvar"].instances:
                kieu = re.sub(r"\s*(italic|oblique)$", "", (n.getDebugName(x.subfamilyNameID) or "").lower())
                if kieu not in ("", "regular", "bold") and "wght" in x.coordinates:
                    ra.append(dict(ra[-1] if "nang" not in ra[-1] else {k: v for k, v in ra[-1].items() if k != "nang"},
                                   ho=sorted({"%s %s" % (h, kieu) for h in goc_ho}), nang=x.coordinates["wght"]))
        tt.close()
    return ra


_font_da_dung = []


class Font:
    def __init__(self, muc, ten, dam, nghieng, thay=None):
        _font_da_dung.append(self)
        self.ten, self.dam, self.nghieng, self.thay = ten, dam, nghieng, thay
        self.nghieng_gia = nghieng and not muc["nghieng"]
        self.tt = TTFont(muc["file"], fontNumber=muc["so"] if muc["file"].lower().endswith(".ttc") else -1, lazy=True)
        self.cmap = self.tt.getBestCmap() or {}
        self.muc = muc
        upm = self.tt["head"].unitsPerEm
        h, o = self.tt["hhea"], self.tt["OS/2"]
        a, d, g = h.ascent, -h.descent, h.lineGap
        if (a + d) / upm > 1.6:      # font toán khai chiều cao rất lớn, lấy số đo chữ thường
            a, d, g = o.sTypoAscender, -o.sTypoDescender, o.sTypoLineGap
        self.tren, self.duoi, self.cao = a / upm, d / upm, (a + d + max(0, g)) / upm
        if thay:
            self.cao = CAO_TU_NHIEN.get(ten.lower(), 1.2)
        self.tam = (self.tren - self.duoi) / 2          # tâm dòng nằm trên đường gốc bao nhiêu em

    @lru_cache(None)
    def pil(self, co):
        f = ImageFont.truetype(self.muc["file"], co, index=self.muc["so"], layout_engine=ImageFont.Layout.BASIC)
        if self.muc["bien"]:
            try:
                f.set_variation_by_axes([(self.muc.get("nang") or (700 if self.dam else 400)) if b"eight" in (x["name"] if isinstance(x["name"], bytes) else x["name"].encode())
                                         else x["default"] for x in f.get_variation_axes()])
            except Exception:
                pass
        return f

    def rong(self, s, pt):
        return self.pil(1000).getlength(s) / 1000 * pt * PX if s else 0.0

    def muc_in(self, s, pt):
        """Mép trên và mép dưới của nét chữ so với đường gốc (âm là phía trên)."""
        b = self.pil(1000).getbbox(s, anchor="ls")
        return b[1] / 1000 * pt * PX, b[3] / 1000 * pt * PX

    def cao_dong(self, pt):
        """Chiều cao một dòng (px), khớp với số Storyline tự tính cho các khung chữ co giãn."""
        return self.cao * pt * PX

    def thieu(self, s):
        return [c for c in dict.fromkeys(s) if not c.isspace() and ord(c) not in self.cmap]


@lru_cache(None)
def tim_font(ten, dam=False, nghieng=False):
    def chon(t):
        uv = [m for m in danh_muc() if t.lower() in m["ho"]]
        if not uv:
            return None
        can = 700 if dam else 400
        return min(uv, key=lambda m: (m["nghieng"] != nghieng, 0 if m["bien"] else abs(m["dam"] - can)))
    m = chon(ten)
    if m:
        return Font(m, ten, dam, nghieng)
    for t in THAY_THE.get(ten.lower(), []) + ["DejaVu Sans", "Segoe UI", "Tahoma", "Arial", "Verdana"]:
        m = chon(t)
        if m:
            return Font(m, ten, dam, nghieng, thay=t)
    if danh_muc():
        m = danh_muc()[0]
        return Font(m, ten, dam, nghieng, thay=Path(m["file"]).name)
    sys.exit("Máy không có font nào đọc được. Chỉ thư mục font bằng --thu-muc-font")


# ================================================================ công thức
TREN = dict(zip("0123456789+-\u2212=()ni", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁼⁽⁾ⁿⁱ"))
DUOI = dict(zip("0123456789+-\u2212=()aeoxhklmnpstiruvj", "₀₁₂₃₄₅₆₇₈₉₊₋₋₌₍₎ₐₑₒₓₕₖₗₘₙₚₛₜᵢᵣᵤᵥⱼ"))
HAM = {"sin", "cos", "tan", "cot", "arcsin", "arccos", "arctan", "log", "ln", "lg", "lim", "max", "min", "const",
       "hs", "tb", "cb", "đh", "dh", "đ", "ht", "hp", "kđ", "ms", "mst", "toàn", "phần", "và", "hoặc", "khi", "với", "nếu"}
TOAN_TU = "=+\u2212±≈<>≤≥≠→≡∼⇔⇒"


class LoiKyPhap(ValueError):
    pass


def phan_tich(s):
    s = s.replace("-", "\u2212") if '"' not in s else re.sub(r'"[^"]*"|-', lambda m: m.group() if m.group() != "-" else "\u2212", s)

    def nhom(i):
        if i >= len(s) or s[i] != "{":
            raise LoiKyPhap("Thiếu dấu { ở vị trí %d trong: %s" % (i, s))
        ds, j = day(i + 1, "}")
        return ds, j + 1

    def day(i, dung):
        ra = []

        def chu(c, loai="chu"):
            if ra and ra[-1][0] == loai == "chu":
                ra[-1] = ("chu", ra[-1][1] + c)
            else:
                ra.append((loai, c))
        while i < len(s):
            c = s[i]
            if c in dung:
                return ra, i
            if c == "\\" and i + 1 < len(s):
                chu(s[i + 1])
                i += 2
            elif c == "{":
                tu, j = day(i + 1, "|}")
                if j >= len(s) or s[j] != "|":
                    ra += tu                       # {…} không có | thì chỉ là nhóm
                    i = j + 1
                    continue
                mau, k = day(j + 1, "}")
                ra.append(("ps", tu, mau))
                i = k + 1
            elif c == "√":
                bac, i = None, i + 1
                if i < len(s) and s[i] == "[":
                    k = s.index("]", i)
                    bac, i = s[i + 1:k], k + 1
                if i < len(s) and s[i] == "{":
                    trong, i = nhom(i)
                else:
                    m = re.match(r"\d+(?:,\d+)?|.", s[i:])
                    if not m:
                        raise LoiKyPhap("Dấu √ không có gì bên trong: " + s)
                    trong, i = [("chu", m.group())], i + m.end()
                ra.append(("can", bac, trong))
            elif s.startswith(("vec{", "bar{", "hat{", "cung{"), i):
                k = s.index("{", i)
                trong, j = nhom(k)
                ra.append((s[i:k], trong))
                i = j
            elif c in "^_":
                if i + 1 < len(s) and s[i + 1] == "{":
                    trong, i = nhom(i + 1)
                elif i + 1 < len(s):
                    trong, i = [("chu", s[i + 1])], i + 2
                else:
                    raise LoiKyPhap("Dấu %s đứng cuối công thức: %s" % (c, s))
                ra.append(("mu" if c == "^" else "chi", trong))
            elif c == '"':
                k = s.find('"', i + 1)
                if k < 0:
                    raise LoiKyPhap("Thiếu dấu nháy đóng: " + s)
                ra.append(("dung", s[i + 1:k]))
                i = k + 1
            else:
                chu(c)
                i += 1
        if dung:
            raise LoiKyPhap("Thiếu dấu đóng %s trong: %s" % (dung[-1], s))
        return ra, i
    return day(0, "")[0]


def gian_cach(nut):
    """Thêm khoảng trắng quanh dấu = + − như cách in của SGK; dấu trừ đứng đầu thì để sát."""
    ra, truoc = [], ""
    for i, n in enumerate(nut):
        if n[0] != "chu":
            ra.append(n)
            truoc = "x"
            continue
        o = ""
        for k, c in enumerate(n[1]):
            cuoi = (o.rstrip() or truoc)[-1:]
            if c in TOAN_TU:
                mot_ngoi = c in "+\u2212±" and (not cuoi or cuoi in "([=,;<>≤≥≈→" + TOAN_TU)
                o = (o if mot_ngoi else o.rstrip() + " ") + c + ("" if mot_ngoi else " ")
            elif c == " " and o.endswith(" "):
                continue
            else:
                o += c
        if o.strip():
            truoc = o.rstrip()
        ra.append(("chu", o))
    if ra and ra[0][0] == "chu":
        ra[0] = ("chu", ra[0][1].lstrip())
    if ra and ra[-1][0] == "chu":
        ra[-1] = ("chu", ra[-1][1].rstrip())
    return [n for n in ra if n[0] != "chu" or n[1]]


DUNG = False  # True: mọi chữ trong công thức in đứng


def tach_nghieng(s):
    """Biến số in nghiêng; tên hàm, chữ số, dấu, chữ Hy Lạp hoa in đứng."""
    if DUNG:
        return [(s, False)]
    ra = []
    for m in re.finditer(r"[^\W\d_]+|[\W\d_]+", s):
        t = m.group()
        la_chu = t[0].isalpha()
        if la_chu and t.lower() in HAM:
            ra.append((t, False))
        elif la_chu:
            for c in t:
                ra.append((c, not ("\u0391" <= c <= "\u03A9") and not re.match(r"[À-ɏẠ-ỹ]", c)))
        else:
            ra.append((t, False))
    gop = []
    for c, n in ra:
        if gop and gop[-1][1] == n:
            gop[-1] = (gop[-1][0] + c, n)
        else:
            gop.append((c, n))
    return gop


class Nut:
    """Một mảnh đã dàn: rộng w, khung cao u trên tâm và d dưới tâm, nét chữ mu và md."""

    def __init__(self, w, u, d, mu, md, ve):
        self.w, self.u, self.d, self.mu, self.md, self.ve = w, u, d, mu, md, ve


class BoDan:
    def __init__(self, font, mau=None):
        self.f = font
        self.mau = mau or MAU["chu"]

    def doan(self, s, pt, nghieng):
        return {"chu": s, "font": self.f.ten, "pt": round(pt, 2), "dam": self.f.dam, "nghieng": nghieng, "mau": self.mau}

    def chu(self, spans, pt):
        px = pt * PX
        full = "".join(c for c, _ in spans)
        w = self.f.rong(full, pt)
        lt = self.f.rong(full[:len(full) - len(full.lstrip())], pt)
        lp = self.f.rong(full[len(full.rstrip()):], pt)
        cd = self.f.cao_dong(pt)
        goc = self.f.tam * px
        if full.strip():
            y0, y1 = self.f.muc_in(full.strip(), pt)
        else:
            y0 = y1 = -goc
        sp = [list(x) for x in spans]
        if sp:
            sp[0][0] = sp[0][0].lstrip()               # hai lệnh riêng: chỉ có một mảnh thì đầu và cuối là một
            sp[-1][0] = sp[-1][0].rstrip()
        sp = [x for x in sp if x[0]]
        ho = max(6, 0.06 * w)                         # chữ dài thì Storyline đo lệch nhiều hơn

        def ve(x, cy, ra):
            if sp:
                ra.append({"the": "textBox", "l": x + lt - ho, "r": x + w - lp + ho, "t": cy - cd / 2, "b": cy + cd / 2,
                           "can_ngang": "giua", "can_doc": "giua", "le_ngang": 0, "le_doc": 0,
                           "khoi": [[self.doan(c, pt, n) for c, n in sp]]})
        return Nut(w, cd / 2, cd / 2, -(goc + y0), goc + y1, ve)

    def thanh(self, l, t, r, b):
        return {"the": "rect", "l": l, "t": t, "r": r, "b": b, "nen": self.mau}

    def phan_so(self, tu, mau, pt, sau):
        p2 = pt if sau == 0 else pt * 0.8
        a, b = self.hang(tu, p2, sau + 1), self.hang(mau, p2, sau + 1)
        day, ho = max(1.5, 0.075 * pt), 1.0
        g = day / 2 + ho
        rong = max(a.w, b.w) + 0.3 * pt

        def ve(x, cy, ra):
            cx = x + 1.5 + rong / 2
            a.ve(cx - a.w / 2, cy - g - a.d, ra)
            ra.append(self.thanh(cx - rong / 2, cy - day / 2, cx + rong / 2, cy + day / 2))
            b.ve(cx - b.w / 2, cy + g + b.u, ra)
        return Nut(rong + 3, g + a.d + a.u, g + b.u + b.d, g + a.d + a.mu, g + b.u + b.md, ve)

    def can(self, bac, trong, pt, sau):
        px = pt * PX
        a = self.hang(trong, pt, sau)
        f = self.f if ord("√") in self.f.cmap else tim_font("Cambria Math")
        y0, y1 = f.muc_in("√", 100)
        cao = a.mu + a.md + 0.3 * px
        p2 = cao / ((y1 - y0) / (100 * PX)) / PX
        w1 = f.rong("√", p2)
        q = f.pil(1000).getbbox("√", anchor="ls")
        phai = q[2] / 1000 * p2 * PX
        i0, i1 = f.muc_in("√", p2)
        cd = f.cao_dong(p2)
        day = max(1.5, min(3.0, 0.045 * p2 * PX))
        ps = 0.55 * pt
        w0 = max(0.0, f.rong(bac, ps) - 0.35 * w1) if bac else 0.0

        def ve(x, cy, ra):
            dinh = cy - a.mu - 0.25 * px                 # hở một chút dưới gạch ngang, kẻo chữ cao chạm gạch khi mở trong Storyline
            tam = dinh - i0 - f.tam * p2 * PX
            x1 = x + w0
            if bac:
                h = f.cao_dong(ps)
                ra.append({"the": "textBox", "l": x - 2, "r": x + f.rong(bac, ps) + 2, "t": cy - 0.1 * px - h, "b": cy - 0.1 * px,
                           "can_ngang": "giua", "can_doc": "giua", "le_ngang": 0, "le_doc": 0, "khoi": [[self.doan(bac, ps, False)]]})
            ra.append({"the": "textBox", "l": x1 - 3, "r": x1 + w1 + 3, "t": tam - cd / 2, "b": tam + cd / 2,
                       "can_ngang": "giua", "can_doc": "giua", "le_ngang": 0, "le_doc": 0, "khoi": [[self.doan("√", p2, False)]]})
            ra.append(self.thanh(x1 + phai - 1.2, dinh, x1 + w1 + a.w + 0.12 * px, dinh + day))
            a.ve(x1 + w1 + 0.04 * px, cy, ra)
        mu = a.mu + 0.25 * px
        return Nut(w0 + w1 + a.w + 0.2 * px, max(a.u, mu), a.d, mu, a.md + 0.05 * px, ve)

    def tren_dau(self, loai, trong, pt, sau):
        px = pt * PX
        a = self.hang(trong, pt, sau)
        if loai == "bar":
            def ve(x, cy, ra):
                y = cy - a.mu - 0.12 * px
                a.ve(x, cy, ra)
                ra.append(self.thanh(x + 0.04 * px, y - 1.5, x + a.w, y))
            return Nut(a.w, max(a.u, a.mu + 0.2 * px), a.d, a.mu + 0.18 * px, a.md, ve)
        if loai in ("hat", "cung"):
            return self.mu_goc("^" if loai == "hat" else "⌢", a, pt)
        f = self.f if ord("→") in self.f.cmap else tim_font("Cambria Math")
        p2 = pt * min(1.4, max(0.62, a.w / f.rong("→", pt)))
        i0, i1 = f.muc_in("→", p2)
        cd = f.cao_dong(p2)

        def ve(x, cy, ra):
            a.ve(x, cy, ra)
            tam_net = cy - a.mu - 0.06 * px - (i1 - i0) / 2
            tam = tam_net - (f.tam * p2 * PX + (i0 + i1) / 2)
            w = f.rong("→", p2)
            cx = x + a.w / 2 + 0.04 * px
            ra.append({"the": "textBox", "l": cx - w / 2 - 3, "r": cx + w / 2 + 3, "t": tam - cd / 2, "b": tam + cd / 2,
                       "can_ngang": "giua", "can_doc": "giua", "le_ngang": 0, "le_doc": 0, "khoi": [[self.doan("→", p2, False)]]})
        mu = a.mu + 0.06 * px + (i1 - i0)
        return Nut(max(a.w, 0.4 * px), max(a.u, mu), a.d, mu, a.md, ve)

    def mu_goc(self, c, a, pt):
        """Dấu mũ góc hoặc dấu cung đặt giữa phía trên. Kí tự không kéo giãn ngang được nên chỉ phóng tới mức nét còn mảnh."""
        px = pt * PX
        f = self.f if ord(c) in self.f.cmap else tim_font("Cambria Math")
        if ord(c) not in f.cmap:
            raise LoiKyPhap("Máy không có font nào vẽ được dấu %s. Cài Cambria Math" % c)
        g = f.pil(1000)
        q, m = g.getbbox(c, anchor="ls"), g.getmask(c).getbbox()
        net = (m[2] - m[0]) / 1000                      # nét in thật, không tính khoảng trống quanh kí tự
        p2 = pt * min(1.6 if c == "⌢" else 0.85, max(0.7, 0.95 * a.w / (net * px)))
        i0, i1 = ((q[1] + y) / 1000 * p2 * PX for y in (m[1], m[3]))
        w, cd = f.rong(c, p2), f.cao_dong(p2)

        def ve(x, cy, ra):
            a.ve(x, cy, ra)
            tam = cy - a.mu - 0.06 * px - i1 - f.tam * p2 * PX
            cx = x + a.w / 2
            ra.append({"the": "textBox", "l": cx - w / 2 - 3, "r": cx + w / 2 + 3, "t": tam - cd / 2, "b": tam + cd / 2,
                       "can_ngang": "giua", "can_doc": "giua", "le_ngang": 0, "le_doc": 0, "khoi": [[self.doan(c, p2, False)]]})
        mu = a.mu + 0.06 * px + i1 - i0
        return Nut(a.w, max(a.u, mu), a.d, mu, a.md, ve)

    def mu_chi(self, tren, duoi, truoc, pt, sau):
        px, p2 = pt * PX, pt * 0.68
        a = self.hang(tren, p2, sau + 1, False) if tren else None
        b = self.hang(duoi, p2, sau + 1, False) if duoi else None
        goc, goc2 = self.f.tam * px, self.f.tam * p2 * PX
        cao = max(0.0, truoc.mu - 0.42 * px) if truoc is not None else 0.0
        thap = max(0.0, truoc.md - 0.62 * px) if truoc is not None else 0.0
        ya = goc - 0.38 * px - cao - goc2             # tâm chỉ số trên so với tâm dòng
        yb = goc + 0.20 * px + thap - goc2
        w = max(a.w if a else 0, b.w if b else 0) + 1

        def ve(x, cy, ra):
            dau = truoc is None                        # số khối, số hiệu nguyên tử đứng trước: canh phải
            if a:
                a.ve(x + (w - 1 - a.w if dau else 0), cy + ya, ra)
            if b:
                b.ve(x + (w - 1 - b.w if dau else 0), cy + yb, ra)
        u = max([a.u - ya] if a else [0]) if a else 0
        d = b.d + yb if b else 0
        return Nut(w, u, d, a.mu - ya if a else 0, b.md + yb if b else 0, ve)

    def hang(self, nut, pt, sau=0, gian=True):
        """Dàn một dãy nút trên một hàng. Chỉ số trên dưới thì không giãn cách quanh dấu."""
        ds, i = [], 0
        nut = gian_cach(nut) if gian else [n for n in nut if n[0] != "chu" or n[1].strip()]
        cho = []                                       # chữ liền nhau gộp vào một khung

        def xa():
            if cho:
                ds.append(self.chu(list(cho), pt))
                cho.clear()
        while i < len(nut):
            n = nut[i]
            if n[0] == "chu":
                cho.extend(tach_nghieng(n[1]))
            elif n[0] == "dung":
                cho.append((n[1], False))
            elif n[0] in ("mu", "chi"):
                tren = n[1] if n[0] == "mu" else None
                duoi = n[1] if n[0] == "chi" else None
                if i + 1 < len(nut) and nut[i + 1][0] in ("mu", "chi") and nut[i + 1][0] != n[0]:
                    i += 1
                    tren, duoi = tren or (nut[i][1] if nut[i][0] == "mu" else None), duoi or (nut[i][1] if nut[i][0] == "chi" else None)
                gon = self.gon(tren, duoi)
                if gon and cho:
                    cho.append((gon, False))
                else:
                    xa()
                    ds.append(self.mu_chi(tren, duoi, ds[-1] if ds else None, pt, sau))
            else:
                xa()
                if n[0] == "ps":
                    ds.append(self.phan_so(n[1], n[2], pt, sau))
                elif n[0] == "can":
                    ds.append(self.can(n[1], n[2], pt, sau))
                else:
                    ds.append(self.tren_dau(n[0], n[1], pt, sau))
            i += 1
        xa()

        def ve(x, cy, ra):
            for d in ds:
                d.ve(x, cy, ra)
                x += d.w
        if not ds:
            return Nut(0, 0, 0, 0, 0, ve)
        return Nut(sum(d.w for d in ds), max(d.u for d in ds), max(d.d for d in ds),
                   max(d.mu for d in ds), max(d.md for d in ds), ve)

    def gon(self, tren, duoi):
        """Chỉ số viết được bằng kí tự ² ₀ thì để chung khung chữ, đỡ phải tách mảnh."""
        if tren and duoi:
            return None
        ds, bang = (tren, TREN) if tren else (duoi, DUOI)
        if len(ds) != 1 or ds[0][0] != "chu":
            return None
        s = ds[0][1].replace(" ", "")
        ra = "".join(bang.get(c, "\0") for c in s)
        return ra if "\0" not in ra and not self.f.thieu(ra) else None


def dan_cong_thuc(s, font, pt, cx=None, cy=0.0, l=None, mau=None):
    n = BoDan(font, mau).hang(phan_tich(s), pt)
    x = l if l is not None else cx - n.w / 2
    ra = []
    n.ve(x, cy, ra)
    for m in ra:
        for k in "ltrb":
            m[k] = round(m[k], 1)
    return ra, (round(x, 1), round(cy - n.u, 1), round(x + n.w, 1), round(cy + n.d, 1))


# ================================================================ chữ thường
def tach_doan(s, vai, bang_font):
    """Tách một dòng thành các đoạn (chữ, kiểu). $..$ là kí hiệu, **..** là đậm, lồng nhau được."""
    ra, loi = [], []
    k, ct = bang_font[vai], bang_font["cong_thuc"]
    for i, phan in enumerate(re.split(r"\*\*(.+?)\*\*", s, flags=re.S)):
        dam = bool(i % 2) or k.get("dam", False)
        bd = BoDan(tim_font(ct["ten"], dam, False))
        kh = lambda c, nghieng, **them: ra.append((c, dict(ten=ct["ten"], pt=k["pt"], dam=dam, nghieng=nghieng, **them)))
        for j, c in enumerate(re.split(r"\$([^$]*)\$", phan)):
            if not c:
                continue
            if j % 2 == 0:
                ra.append((c, dict(ten=k["ten"], pt=k["pt"], dam=dam, nghieng=k.get("nghieng", False))))
                continue
            try:
                nut = phan_tich(c)
            except LoiKyPhap as e:
                loi.append(str(e))
                continue
            if any(n[0] in ("ps", "can", "vec", "bar", "hat", "cung") for n in nut):
                loi.append("'$%s$' có phân số, căn, vectơ hoặc mũ góc: tách thành đối tượng kiểu cong_thuc" % c)
            for n in gian_cach(nut):
                if n[0] == "chu":
                    for x, nghieng in tach_nghieng(n[1]):
                        kh(x, nghieng)
                elif n[0] == "dung":
                    kh(n[1], False)
                elif n[0] in ("mu", "chi"):
                    g = bd.gon(n[1] if n[0] == "mu" else None, n[1] if n[0] == "chi" else None)
                    if g is not None:                 # có sẵn kí tự ² ₀ thì dùng, đỡ lệch hàng
                        kh(g, False)
                    elif all(x[0] in ("chu", "dung") for x in n[1]):       # còn lại dùng Superscript, Subscript của Storyline
                        for x in n[1]:
                            for y, nghieng in tach_nghieng(x[1]) if x[0] == "chu" else [(x[1], False)]:
                                kh(y, nghieng, chi_so="tren" if n[0] == "mu" else "duoi")
                    else:
                        loi.append("Chỉ số %s trong '$%s$' quá phức tạp: tách thành đối tượng kiểu cong_thuc" % ("trên" if n[0] == "mu" else "dưới", c))
    return ra, loi


def _f(kieu):
    return tim_font(kieu["ten"], kieu["dam"], kieu["nghieng"])


def _co(kieu):
    """Cỡ thật khi hiện: Storyline thu chữ Superscript, Subscript còn 0,6 lần (đo trên file thật)."""
    return kieu["pt"] * (CO_CHI_SO if kieu.get("chi_so") else 1)


def _nhac(kieu):
    """Đường gốc của chữ chỉ số lệch so với cả dòng bao nhiêu px (âm là lên trên)."""
    return NHAC_CHI_SO.get(kieu.get("chi_so"), 0) * kieu["pt"] * PX


MUON = ("Cambria Math", "Segoe UI", "Segoe UI Symbol", "DejaVu Sans")


def tach_muon(s, f):
    """Cắt chuỗi thành từng đoạn cùng font; kí tự font f không có thì mượn font khác, như Windows tự làm."""
    if not f.thieu(s):
        return [(s, f)]
    ra = []
    for c in s:
        g = f
        if not c.isspace() and f.thieu(c):
            g = next((x for x in (tim_font(t, f.dam) for t in MUON) if not x.thieu(c)), f)
        if ra and ra[-1][1] is g:
            ra[-1] = (ra[-1][0] + c, g)
        else:
            ra.append((c, g))
    return ra


def cao_mot_dong(ds, mac):
    """Chiều cao tự nhiên của một dòng: theo phần chữ cao nhất. Kí tự phải mượn font khác chỉ làm riêng dòng đó cao thêm.
    mac: kiểu chữ dùng cho dòng trống."""
    cao = [_f(k).cao_dong(k["pt"]) for _, k in ds] + [CAO_MUON * k["pt"] * PX for s, k in ds if _f(k).thieu(s)]
    return max(cao) if cao else _f(mac).cao_dong(mac["pt"])


def ngat_dong(doan, rong, du=1.0):
    """Ngắt dòng theo từ. Bề rộng đo được khớp Storyline (file thật có dòng 376,6 px nằm vừa khung 380 px);
    khi kiểm tra kế hoạch thì đặt du = 1,01 để chừa một chút."""
    tu, dang = [], []
    for s, k in doan:
        for p in re.findall(r"\s+|\S+", s):
            if p.isspace():
                if dang:
                    tu.append(dang)
                    dang = []
                tu.append([(" ", k)])
            else:
                dang.append((p, k))
    if dang:
        tu.append(dang)
    dong, cur, w = [], [], 0.0
    qua = 0.0
    for t in tu:
        wt = sum(_f(k).rong(s, _co(k)) for s, k in t) * du
        trang = t[0][0] == " "
        if not trang and cur and w + wt > rong:
            while cur and cur[-1][0] == " ":
                cur.pop()
            dong.append(cur)
            cur, w = [], 0.0
        if trang and not cur:
            continue
        if not trang:
            qua = max(qua, wt)
        cur += t
        w += wt
    while cur and cur[-1][0] == " ":
        cur.pop()
    dong.append(cur)
    return dong, qua


# ================================================================ khung chữ
def bang_font_cua(kh):
    b = {k: dict(v) for k, v in FONT_MAC_DINH.items()}
    for k, v in kh.get("font", {}).items():
        b[k] = dict(b.get(k, {}), **v)
    return b


def dan_chu(text, vai, bang, rong, mau=None, can="trai", gian=1.0):
    """Dàn chữ trong bề ngang `rong`. Trả về dict: khoi (ghi vào file), dong (để vẽ), cao, qua_rong, loi, canh.

    \\n là đoạn mới, <br> là xuống dòng trong cùng một đoạn."""
    k0 = bang[vai]
    mau = mau or k0.get("mau") or MAU["chu"]
    kq = {"khoi": [], "dong": [], "cao": 0.0, "qua_rong": False, "rong_that": 0.0, "loi": [], "canh": []}
    for d in text.split("\n"):
        doan, loi = tach_doan(re.sub(r"\s*<br\s*/?>\s*", "\v", d), vai, bang)
        kq["loi"] += loi
        mac = doan[-1][1] if doan else dict(ten=k0["ten"], pt=k0["pt"], dam=k0.get("dam", False), nghieng=False)
        for c, k in doan:
            f = _f(k)
            thieu = f.thieu(c.replace("\v", ""))
            if thieu and f.thay:
                kq["canh"].append("Chưa kiểm được kí tự %s vì máy chưa cài %s" % (" ".join(thieu), f.ten))
            elif thieu:
                la_chu = [x for x in thieu if unicodedata.category(x)[0] == "L"]
                kq["loi" if la_chu else "canh"].append("Font %s không có %s%s%s" % (
                    f.ten, " ".join(thieu), "" if la_chu else ", Storyline sẽ mượn font khác",
                    "" if k["ten"] == bang["cong_thuc"]["ten"] else ". Đặt trong $...$ để dùng %s" % bang["cong_thuc"]["ten"]))
        for nua in _cat_dong(doan):
            ds, q = ngat_dong(nua, rong, 1.01)
            kq["qua_rong"] |= q > rong
            for x in ds:
                cao = cao_mot_dong(x, mac) * gian
                kq["dong"].append((x, cao))
                kq["rong_that"] = max(kq["rong_that"], sum(_f(k).rong(s, _co(k)) for s, k in x) * 1.01)
                kq["cao"] += cao
        kq["khoi"].append({"can": can, "gian_dong": None if gian == 1 else round(gian * 20), "manh": [
            dict({"chu": c.replace("\v", "\n"), "font": k["ten"], "pt": k["pt"], "dam": k["dam"], "nghieng": k["nghieng"], "mau": mau, "chi_so": k.get("chi_so")})
            for c, k in doan]})
    return kq


def _cat_dong(doan):
    """Tách đoạn ở chỗ xuống dòng chủ động (kí tự \\v)."""
    ra = [[]]
    for c, k in doan:
        for i, x in enumerate(c.split("\v")):
            if i:
                ra.append([])
            if x:
                ra[-1].append((x, k))
    return ra


# ================================================================ báo cáo
class BaoCao:
    def __init__(self):
        self.ds = []

    def them(self, muc, slide, vat, noi):
        if (muc, slide, vat, noi) not in self.ds:
            self.ds.append((muc, slide, vat, noi))

    def dem(self, muc):
        return sum(x[0] == muc for x in self.ds)

    def in_ra(self):
        for m, so, v, n in sorted(self.ds, key=lambda x: x[0] != "LỖI"):
            print("%-8s slide %-3s %-14s %s" % (m, so, v or "-", n))


def danh_so(kh):
    """Slide chưa khai so: bài mới thì theo thứ tự; sửa bài có sẵn thì gọi theo số của slide đó trong bài."""
    sua_bai = any(s.get("sua_slide") is not None for s in kh["slide"])
    for i, s in enumerate(kh["slide"], 1):
        s.setdefault("so", i if not sua_bai else s["sua_slide"] if s.get("sua_slide") is not None else "mới %d" % i)


def noi_moc(s):
    """Điền bat_dau, ket_thuc theo các trường theo, trong, het_khi. Gọi sau khi đã có mốc từ lời giảng."""
    ds = s.get("doi_tuong", [])
    vat = {v.get("id"): v for v in ds if v.get("id")}
    dau = lambda v: min(v["bat_dau"]) if isinstance(v.get("bat_dau"), list) and v["bat_dau"] else v.get("bat_dau")
    for _ in range(4):
        for v in ds:
            chu = v.get("theo") or (v.get("trong") if "bat_dau" not in v and "cau_moc" not in v else None)
            if chu in vat and dau(vat[chu]) is not None:
                v["bat_dau"] = dau(vat[chu])
            if v.get("quanh") and v.get("bat_dau") is None and "cau_moc" not in v:
                b = [dau(vat[x]) for x in v["quanh"] if x in vat and dau(vat[x]) is not None]
                if b:
                    v["bat_dau"] = min(b)
            if v.get("het_khi") in vat and dau(vat[v["het_khi"]]) is not None:
                v["ket_thuc"] = dau(vat[v["het_khi"]])
        for v in ds:
            if v.get("vai") == "dau_muc" and v.get("bat_dau") is None and not v.get("cau_moc"):
                v["bat_dau"] = 0


# ================================================================ dàn một slide
KIEU = ("chu", "cong_thuc", "hop", "anh", "khung_anh", "bang", "co_san", "ban_sao")


def dan_slide(kh, s, bang_font, bc, goc, co_san=None, khung=(1080, 608)):
    """Tính vị trí và nội dung cho mọi vật của slide. Trả về [(vật trong kế hoạch, [mảnh])] theo thứ tự lớp dưới lên trên.

    co_san(v): trả về kiểu của vật template mà v trỏ tới: {"o": (l,t,r,b), "font", "le", "gian", "can", "can_doc", "co_gian"};
    nhóm thì {"o", "nhom": True, "chu_ds": [kiểu của từng khung chữ bên trong]}."""
    so, ds = s.get("so", "?"), s.get("doi_tuong", [])
    for i, v in enumerate(ds, 1):
        v.setdefault("id", "s%s_%d" % (so, i))
    trung = {v["id"] for i, v in enumerate(ds) if v["id"] in {x["id"] for x in ds[:i]}}
    for x in trung:
        bc.them("LỖI", so, x, "id này dùng cho nhiều vật, đặt lại cho khác nhau")
    o, ra = {}, {}

    def khung_cua(v, can_day=False):
        """Toạ độ khai trong kế hoạch, đã nối theo duoi, trong, canh_ben."""
        k = {x: v.get(x) for x in "ltrb"}
        if v.get("trong"):
            if v["trong"] not in o:
                bc.them("LỖI", so, v["id"], "trong '%s': không thấy vật này, hoặc hai vật trỏ vòng vào nhau" % v["trong"])
                return None
            k = {x: k[x] if k[x] is not None else y for x, y in zip("ltrb", o[v["trong"]])}
        if v.get("duoi"):
            tren = [o[x] for x in (v["duoi"] if isinstance(v["duoi"], list) else [v["duoi"]]) if x in o]
            if not tren:
                bc.them("LỖI", so, v["id"], "duoi '%s': không thấy vật này, hoặc hai vật trỏ vòng vào nhau" % v["duoi"])
                return None
            k["t"] = max(x[3] for x in tren) + v.get("cach", 10)
        return k

    def dan(v):
        loai, ten = v.get("kieu"), v["id"]
        if loai not in KIEU:
            return bc.them("LỖI", so, ten, "Không hiểu kiểu '%s'. Dùng: %s" % (loai, ", ".join(KIEU)))
        goc_vat = None
        if v.get("thay") or loai in ("co_san", "ban_sao"):
            goc_vat = co_san(v) if co_san else None
            if not goc_vat:
                return None
        if loai in ("co_san", "ban_sao") or loai == "chu" and goc_vat and goc_vat.get("nhom"):
            return _dan_san(v, goc_vat, "ban_sao" if loai == "ban_sao" else "co_san")
        k = khung_cua(v)
        if k is None:
            return None
        if goc_vat:
            k = {x: k[x] if k[x] is not None else y for x, y in zip("ltrb", goc_vat["o"])}
        if loai == "cong_thuc":
            return _dan_ct(v, k)
        if loai == "bang":
            return _dan_bang(v, k)
        if loai == "hop" and v.get("quanh"):
            q = [o[x] for x in v["quanh"] if x in o]
            if len(q) != len(v["quanh"]):
                return bc.them("LỖI", so, ten, "quanh: không thấy đủ các vật %s" % ", ".join(v["quanh"]))
            d = v.get("dem", 12)
            k = dict(zip("ltrb", (min(x[0] for x in q) - d, min(x[1] for x in q) - d, max(x[2] for x in q) + d, max(x[3] for x in q) + d)), **{
                x: y for x, y in k.items() if y is not None})
        if loai == "chu":
            m = _dan_khung_chu(v, k, goc_vat)
            return [m] if m else None
        thieu = [x for x in "ltrb" if k[x] is None]
        if loai == "anh":
            return _dan_anh(v, k, thieu)
        if thieu:
            return bc.them("LỖI", so, ten, "Thiếu toạ độ %s" % ", ".join(thieu))
        o[ten] = tuple(k[x] for x in "ltrb")
        if loai == "hop":
            return [dict(k, the="hop", nen=v.get("nen", MAU["hop"]), vien=v.get("vien"), day_vien=v.get("day_vien", 1),
                         bo_goc=0 if v.get("the") == "rect" else v.get("bo_goc", 0.08))]
        c = _chu_trong_khung(dict(v, text="[Khung ảnh: %s]" % v.get("text", "chưa có mô tả"), can="giua", can_doc="giua"),
                             {"font": bang_font["chu_thich"], "le": (LE_NGANG, LE_DOC), "gian": 1.0}, bang_font, bc, so, ten, o[ten])
        return [dict(k, the="hop", nen=MAU["khung_anh"], vien=MAU["vien"], day_vien=1, bo_goc=0), c]

    def _dan_san(v, goc_vat, the):
        """Vật của template dùng lại: dời chỗ, đổi khung, thay chữ bên trong."""
        ten, (l, t, r, b), k = v["id"], goc_vat["o"], khung_cua(v)
        if k is None:
            return None
        l2, t2 = l if k["l"] is None else k["l"], t if k["t"] is None else k["t"]
        nhom = goc_vat.get("nhom")
        o[ten] = (l2, t2, l2 + r - l if nhom or k["r"] is None else k["r"], t2 + b - t if nhom or k["b"] is None else k["b"])
        m = dict(zip("ltrb", o[ten]), the=the)
        if v.get("text") is not None:
            chu = v["text"] if isinstance(v["text"], list) else [v["text"]]
            cho = goc_vat.get("chu_ds") or []
            if len(chu) > len(cho):
                return bc.them("LỖI", so, ten, "Có %d đoạn chữ nhưng vật này chỉ có %d khung chữ%s" % (
                    len(chu), len(cho), ": " + " | ".join('"%s"' % c["cu"][:30] for c in cho) if cho else ""))
            m["chu"] = []
            for i, c in enumerate(cho):
                if i >= len(chu) or chu[i] is None:
                    m["chu"].append(None)
                    continue
                x = c["o"] if nhom else o[ten]
                m["chu"].append(_chu_trong_khung({y: v[y] for y in ("font", "mau", "can", "can_doc", "gian") if y in v} | {"text": chu[i]}, dict(c), bang_font, bc, so, ten,
                                                 (x[0] + l2 - l, x[1] + t2 - t, x[2] + l2 - l, x[3] + t2 - t) if nhom else x))
        return [m]

    def _dan_khung_chu(v, k, goc_vat):
        ten = v["id"]
        vai = v.get("vai", "noi_dung")
        if vai not in bang_font:
            return bc.them("LỖI", so, ten, "Vai '%s' chưa có trong bảng font" % vai)
        nen = goc_vat or {"font": bang_font[vai], "le": (LE_NGANG, LE_DOC), "gian": 1.0,
                          "can": "giua" if v.get("trong") else "trai", "can_doc": "giua" if v.get("trong") else "tren"}
        if k["l"] is None or k["t"] is None:
            return bc.them("LỖI", so, ten, "Thiếu toạ độ l hoặc t (t có thể thay bằng duoi: id vật phía trên)")
        if k["r"] is None:
            k["r"] = (kh.get("vung") or {}).get("r", khung[0] - 40)
        m = _chu_trong_khung(v, nen, bang_font, bc, so, ten, (k["l"], k["t"], k["r"], k["b"]))
        o[ten] = (m["l"], m["t"], m["r"], m["b"])
        if goc_vat:
            m["thay"] = True
            quy, cu = (kh.get("font") or {}).get(v.get("vai")) or {}, goc_vat["font"]
            if not v.get("font") and any(quy.get(x) and quy[x] != cu.get(x) for x in ("ten", "pt")):
                bc.them("CẢNH BÁO", so, ten, "Vật dùng lại giữ font của template (%s %g), khác bảng font của kế hoạch (%s %g). Muốn theo bảng thì khai \"font\" ngay trong vật này"
                        % (cu.get("ten"), cu.get("pt") or 0, quy.get("ten", cu.get("ten")), quy.get("pt") or cu.get("pt") or 0))
        return m

    def _dan_ct(v, k):
        ten, f0 = v["id"], dict(bang_font["cong_thuc"], **v.get("font", {}))
        f = tim_font(f0["ten"], f0.get("dam", False), False)
        cx, cy, l = v.get("cx"), v.get("cy"), v.get("l")
        if v.get("thay"):                              # thay một vật của template: nằm giữa đúng chỗ vật đó
            cx, cy = (k["l"] + k["r"]) / 2 if cx is None and l is None else cx, (k["t"] + k["b"]) / 2 if cy is None and v.get("t") is None else cy
        if v.get("trong"):
            x = o[v["trong"]]
            cx, cy, l = (x[0] + x[2]) / 2 if cx is None and l is None else cx, (x[1] + x[3]) / 2 if cy is None and not v.get("duoi") else cy, l
        if cx is None and l is None:
            cx = khung[0] / 2
        try:
            if cy is None and k["t"] is not None:
                _, x = dan_cong_thuc(v["text"], f, v.get("pt", f0["pt"]), cx, 0, l)
                cy = k["t"] - x[1]
            if cy is None:
                return bc.them("LỖI", so, ten, "Công thức thiếu cy (hoặc t, duoi, trong)")
            moi, x = dan_cong_thuc(v["text"], f, v.get("pt", f0["pt"]), cx, cy, l, v.get("mau") or f0.get("mau"))
        except (LoiKyPhap, KeyError) as e:
            return bc.them("LỖI", so, ten, "Công thức chưa dàn được: %s" % (e if isinstance(e, LoiKyPhap) else "thiếu text"))
        o[ten] = x
        thieu = f.thieu("".join(d["chu"] for m in moi for h in m.get("khoi", []) for d in h))
        if thieu:
            bc.them("CẢNH BÁO" if f.thay else "LỖI", so, ten, "Font %s %s: %s" % (
                f.ten, "chưa cài nên chưa kiểm được" if f.thay else "không có", " ".join(thieu)))
        if v.get("r") is not None and v.get("l") is not None and x[2] > v["r"] + 1:
            bc.them("LỖI", so, ten, "Công thức rộng %.0f px, vượt mép phải %s" % (x[2] - x[0], v["r"]))
        return [dict({y: m[y] for y in "ltrb"}, the="hop", nen=m["nen"], bo_goc=0) if m["the"] == "rect" else
                dict({y: m[y] for y in "ltrb"}, the="chu", can="giua", can_doc="giua", le=(0, 0), khoi=[{"can": "giua", "manh": h} for h in m["khoi"]])
                for m in moi]

    def _dan_anh(v, k, thieu):
        ten, p = v["id"], goc / (v.get("file") or "")
        if not v.get("file") or not p.is_file():
            return bc.them("LỖI", so, ten, "Không thấy ảnh %s. Đổi thành kiểu khung_anh nếu chưa có ảnh" % (v.get("file") or "(chưa khai file)"))
        try:
            with Image.open(p) as im:
                w, h = im.size
        except OSError:
            return bc.them("LỖI", so, ten, "%s không đọc được như một ảnh" % v["file"])
        if "l" in thieu and "r" not in thieu and "b" not in thieu and "t" not in thieu:
            k["l"] = k["r"] - (k["b"] - k["t"]) * w / h
        elif k["l"] is None or k["t"] is None:
            return bc.them("LỖI", so, ten, "Thiếu toạ độ l hoặc t")
        elif k["r"] is None and k["b"] is None:
            k["r"], k["b"] = k["l"] + w, k["t"] + h
        elif k["r"] is None:
            k["r"] = k["l"] + (k["b"] - k["t"]) * w / h
        elif k["b"] is None:
            k["b"] = k["t"] + (k["r"] - k["l"]) * h / w
        rong, cao = k["r"] - k["l"], k["b"] - k["t"]
        ti = min(rong / w, cao / h)                    # luôn giữ tỉ lệ gốc, nằm gọn giữa khung đã khai
        x, y = k["l"] + (rong - w * ti) / 2, k["t"] + (cao - h * ti) / 2
        o[ten] = (x, y, x + w * ti, y + h * ti)
        if ti > 1.6:
            bc.them("CẢNH BÁO", so, ten, "Ảnh %d x %d phóng to %.1f lần, sẽ mờ" % (w, h, ti))
        m = dict(zip("ltrb", o[ten]), the="anh", duong=str(p))
        if v.get("thay"):
            m["thay"] = True
        return [m]

    def _dan_bang(v, k):
        """Bảng ghép từ các ô: mỗi ô là một hộp và một khung chữ. Cao mỗi hàng tính theo ô nhiều chữ nhất."""
        ten, hang = v["id"], v.get("hang") or []
        if k["l"] is None or k["t"] is None or k["r"] is None or not hang or len({len(h) for h in hang}) != 1:
            return bc.them("LỖI", so, ten, "Bảng cần l, t (hoặc duoi), r và hang là danh sách các hàng bằng số cột")
        ti = v.get("cot") or [1] * len(hang[0])
        ve, y, vai = [], k["t"], v.get("vai", "noi_dung")
        mep = [k["l"] + (k["r"] - k["l"]) * sum(ti[:i]) / sum(ti) for i in range(len(ti) + 1)]
        for i, h in enumerate(hang):
            dau = i == 0 and v.get("dong_dau", True)
            o_chu = [_chu_trong_khung({"text": ("**%s**" % c if dau and c and "**" not in c else c), "can": "giua" if dau else v.get("can", "trai"), "can_doc": "giua",
                                       "mau": v.get("mau_dau") if dau else v.get("mau")}, {"font": bang_font[vai], "le": (8, 5), "gian": 1.0},
                                      bang_font, bc, so, ten, (mep[j], y, mep[j + 1], None)) for j, c in enumerate(h)]
            cao = max([m["b"] - m["t"] for m in o_chu] + [v.get("cao_hang", 0)])
            for j, m in enumerate(o_chu):
                m["b"] = y + cao
                ve.append({"l": mep[j], "t": y, "r": mep[j + 1], "b": y + cao, "the": "hop", "nen": v.get("nen_dau", "#D9EAF7") if dau else v.get("nen", "#FFFFFF"),
                           "vien": v.get("vien", MAU["vien"]), "day_vien": 1, "bo_goc": 0, "hang": i})
                if h[j]:
                    ve.append(dict(m, hang=i))
            y += cao
        if k["b"] is not None and y > k["b"] + 1:
            bc.them("LỖI", so, ten, "Bảng cần cao %.0f px, khung chỉ có %.0f px" % (y - k["t"], k["b"] - k["t"]))
        o[ten] = (k["l"], k["t"], k["r"], y)
        return ve

    # vật trỏ tới vật khác (quanh, duoi, trong) phải chờ các vật đó có toạ độ, khai trước hay sau đều được
    def cho(v):
        ten = []
        for x in ("quanh", "duoi", "trong"):
            ten += v[x] if isinstance(v.get(x), list) else [v[x]] if v.get(x) else []
        return set(ten)

    con = list(ds)
    while con:
        chua = {v["id"] for v in con}
        v = next((v for v in con if not cho(v) & chua), con[0])     # trỏ vòng thì cứ dàn, dan() sẽ báo lỗi
        con = [x for x in con if x is not v]
        ra[id(v)] = dan(v)
    xong = []
    for v in ds:
        manh = ra[id(v)]
        if not manh:
            continue
        v["_o"] = tuple(round(x, 1) for x in o[v["id"]]) if v["id"] in o else None
        b, e = v.get("bat_dau"), v.get("ket_thuc")
        for j, m in enumerate(manh, 1):
            for x in "ltrb":
                m[x] = round(m[x], 1)
            m["id"] = v["id"] if len(manh) == 1 else "%s_%d" % (v["id"], j)
            if isinstance(b, list) and v["kieu"] == "bang":
                m["bat_dau"] = b[min(m["hang"], len(b) - 1)] if b else 0
            elif isinstance(b, list):
                m["moc_doan"], m["bat_dau"] = b, min(b) if b else 0
                can = sum(1 for h in m.get("khoi", []) if "".join(x["chu"] for x in h["manh"]).strip())
                if can != len(b):
                    bc.them("LỖI", so, v["id"], "Có %d đoạn chữ nhưng %d mốc" % (can, len(b)))
            else:
                m["bat_dau"] = b
            m["ket_thuc"] = e
        xong.append((v, manh))
    return xong


def _chu_trong_khung(v, nen, bang_font, bc, so, ten, o):
    """Một khung chữ hoàn chỉnh. o[3] là None thì khung tự cao theo chữ."""
    rieng = {"ten": v["font"]} if isinstance(v.get("font"), str) else v.get("font") or {}
    bang = dict(bang_font, _vat=dict(nen["font"], **rieng))
    text = v.get("text") or ""
    text = "\n".join(text) if isinstance(text, list) else str(text)
    _, doi, nghi = chuan_hoa(re.sub(r"<br\s*/?>", " ", text))
    if doi:
        bc.them("CẢNH BÁO", so, ten, "Cách viết khác SGK: %s (chữ chép nguyên từ kịch bản thì giữ, chỉ ghi vào báo cáo)" % ", ".join(doi[:4]))
    for d in nghi:
        bc.them("CẢNH BÁO", so, ten, d)
    ln, ld = v.get("le_ngang", nen["le"][0]), v.get("le_doc", nen["le"][1])
    can = v.get("can") or nen.get("can") or "trai"
    kq = dan_chu(text, "_vat", bang, o[2] - o[0] - 2 * ln, v.get("mau") or (nen.get("mau") if not nen.get("kieu") else None), can, v.get("gian", nen["gian"]))
    for x in dict.fromkeys(kq["loi"]):
        bc.them("LỖI", so, ten, x)
    for x in dict.fromkeys(kq["canh"]):
        bc.them("CẢNH BÁO", so, ten, x)
    cao, tren, can_doc = kq["cao"] + 2 * ld, o[1], v.get("can_doc") or nen.get("can_doc") or "tren"
    day = tren + cao if o[3] is None else o[3]
    ngan_hon = kq["cao"] < nen.get("_cao", 0) - 2 and not v.get("can_doc")     # chữ cũ kín thẻ nên trông như canh giữa, chữ mới ít dòng hơn
    if nen.get("co_gian") and v.get("b") is None:      # khung co giãn thì cao thấp theo chữ như Storyline tự làm
        if ngan_hon:
            tren = (o[1] + day - cao) / 2
        day = tren + cao
    elif ngan_hon:
        can_doc = "giua"
    if cao > day - tren + 1:
        bc.them("LỖI", so, ten, "Tràn chữ: cần cao %.0f px (%d dòng), khung chỉ có %.0f px" % (cao, len(kq["dong"]), day - tren))
    if kq["qua_rong"]:
        bc.them("LỖI", so, ten, "Có từ rộng hơn khung")
    return {"the": "chu", "l": o[0], "t": tren, "r": o[2], "b": day, "khoi": kq["khoi"], "le": (ln, ld), "can": can,
            "can_doc": can_doc, "_dong": kq["dong"], "_rong": kq["rong_that"], "_cao": kq["cao"]}


# ================================================================ kiểm tra bố cục
def giao(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])


def chua(to, nho, lech=1.5):
    return to[0] <= nho[0] + lech and to[1] <= nho[1] + lech and to[2] >= nho[2] - lech and to[3] >= nho[3] - lech


def _khoang(v):
    b = v.get("bat_dau")
    return min(b) if isinstance(b, list) and b else (b or 0) if not isinstance(b, list) else 0, v.get("ket_thuc") or 10 ** 9


def _o_net(v, manh):
    """Ô chữ thật sự chiếm chỗ, bỏ phần khung còn trống (khung rộng 900 nhưng chữ chỉ dài 300)."""
    if v["kieu"] != "chu" or len(manh) != 1 or "_rong" not in manh[0]:
        return v["_o"]
    m = manh[0]
    w, h = min(m["_rong"], m["r"] - m["l"]), min(m["_cao"], m["b"] - m["t"])
    x = {"trai": m["l"] + m["le"][0], "giua": (m["l"] + m["r"] - w) / 2, "phai": m["r"] - m["le"][0] - w}[m["can"]]
    y = {"tren": m["t"] + m["le"][1], "giua": (m["t"] + m["b"] - h) / 2, "duoi": m["b"] - m["le"][1] - h}[m["can_doc"]]
    return x, y, x + w, y + h


def kiem_tra_slide(kh, s, xong, bc, vat_can=(), khung=(1080, 608)):
    """vat_can: [(tên, (l,t,r,b), bắt đầu, kết thúc)] của những vật template còn lại trên slide."""
    so, (rong, cao) = s.get("so", "?"), khung
    vung = dict(kh.get("vung") or {}, **(s.get("vung") or {}))
    ds = [(v, _o_net(v, m), m) for v, m in xong if v.get("_o") and v["kieu"] != "co_san"]
    for v, net, m in ds:
        ten, x = v["id"], v["_o"]
        if x[2] <= x[0] or x[3] <= x[1]:
            bc.them("LỖI", so, ten, "Toạ độ ngược")
        if net[0] < -0.5 or net[1] < -0.5 or net[2] > rong + 0.5 or net[3] > cao + 0.5:
            bc.them("LỖI", so, ten, "Ra ngoài slide %d x %d: (%.0f,%.0f)-(%.0f,%.0f)" % ((rong, cao) + tuple(net)))
        elif vung and v.get("vai") != "dau_muc" and not v.get("thay"):
            for k, sai in (("l", net[0] < vung.get("l", -9e9) - 0.5), ("t", net[1] < vung.get("t", -9e9) - 0.5),
                           ("r", net[2] > vung.get("r", 9e9) + 0.5), ("b", net[3] > vung.get("b", 9e9) + 0.5)):
                if sai:
                    bc.them("LỖI", so, ten, "Vượt mép %s của vùng nội dung (%s = %s)" % (dict(l="trái", t="trên", r="phải", b="dưới")[k], k, vung[k]))
        for t2, o2, b2, e2 in vat_can:
            gx, gy = giao(net, o2)
            b1, e1 = _khoang(v)
            if v.get("_khung_goc"):                    # vật cũ của template vốn đã chờm lên chừng ấy: người làm template cố ý
                hx, hy = giao(v["_khung_goc"], o2)
                if gx <= hx + 2 and gy <= hy + 2:
                    continue
            if gx > 2 and gy > 2 and min(e1, e2) - max(b1, b2) > 0 and not chua(o2, net):
                bc.them("LỖI", so, ten, "Đè lên '%s' của template %.0f x %.0f px (vật đó ở %.0f,%.0f-%.0f,%.0f)" % ((t2, gx, gy) + tuple(o2)))
    noi = [x for x in ds if x[0]["kieu"] != "hop"]
    for i, (a, na, _) in enumerate(noi):
        for b, nb, _ in noi[i + 1:]:
            gx, gy = giao(na, nb)
            (a0, a1), (b0, b1) = _khoang(a), _khoang(b)
            if gx > 2 and gy > 2 and min(a1, b1) - max(a0, b0) > 0:
                bc.them("LỖI", so, a["id"] + "+" + b["id"], "Đè lên nhau %.0f x %.0f px" % (gx, gy))
        for h, nh, _ in (x for x in ds if x[0]["kieu"] == "hop"):
            gx, gy = giao(na, nh)
            if gx > 0 and gy > 0 and gx * gy > 0.4 * (na[2] - na[0]) * (na[3] - na[1]) and not chua(nh, na, 1):
                bc.them("LỖI", so, a["id"], "Lòi ra khỏi hộp " + h["id"])
    if kh.get("can_giua"):
        _can_giua(so, ds, bc, rong)
    # thời gian
    for v in s.get("doi_tuong", []):
        ms, e = v.get("bat_dau"), v.get("ket_thuc")
        for b in ms if isinstance(ms, list) else [ms]:
            if b is None:
                if s.get("audio") and v["kieu"] != "co_san" and not v.get("thay"):
                    bc.them("CẢNH BÁO", so, v["id"], "Chưa có mốc bat_dau, đang để hiện từ đầu slide")
            elif s.get("audio_ms") and b > s["audio_ms"] - 500:
                bc.them("LỖI", so, v["id"], "Hiện ở %d ms, gần như sau khi lời giảng đã hết (%d ms)" % (b, s["audio_ms"]))
            if e is not None and e - (b or 0) < 1500:
                bc.them("LỖI", so, v["id"], "Chỉ hiện %d ms, không kịp đọc" % (e - (b or 0)))


def _can_giua(so, ds, bc, rong):
    """Quy tắc riêng của một số nhóm: mỗi hàng phải cân quanh trục giữa slide."""
    for luot in sorted({_khoang(v)[0] for v, _, _ in ds if v.get("ket_thuc")} | {None}, key=lambda x: (x is None, x)):
        hang, goi = [], {}
        for v, net, _ in ds:
            if (v.get("ket_thuc") is not None and _khoang(v)[0] == luot) if luot is not None else v.get("ket_thuc") is None:
                x = v["_o"]
                g = goi.setdefault(v.get("nhom") or id(v), [9e9, 9e9, -9e9, -9e9, v.get("nhom") or v["id"]])
                g[:4] = [min(g[0], x[0]), min(g[1], x[1]), max(g[2], x[2]), max(g[3], x[3])]
        for g in sorted(goi.values(), key=lambda g: g[1]):
            if hang and g[1] < hang[-1][3] - 1:
                h = hang[-1]
                h[:4] = [min(h[0], g[0]), h[1], max(h[2], g[2]), max(h[3], g[3])]
                h[4] += "+" + g[4]
            else:
                hang.append(list(g))
        for h in hang:
            lech = (h[0] + h[2]) / 2 - rong / 2
            if abs(lech) > 4:
                bc.them("LỖI", so, h[4][:40], "Hàng lệch %s %.0f px so với trục giữa x = %d" % ("phải" if lech > 0 else "trái", abs(lech), rong / 2))


# ================================================================ lệnh
def ve_chu(d, m, S, dong=None):
    """Vẽ một khung chữ đã dàn lên ảnh (S: tỉ lệ phóng)."""
    cao = sum(c for _, c in dong)
    y = {"tren": m["t"] + m["le"][1], "giua": (m["t"] + m["b"] - cao) / 2, "duoi": m["b"] - m["le"][1] - cao}[m["can_doc"]]
    for ds, cd in dong:
        w = sum(_f(k).rong(s, _co(k)) for s, k in ds)
        x = {"trai": m["l"] + m["le"][0], "giua": (m["l"] + m["r"] - w) / 2, "phai": m["r"] - m["le"][0] - w}[m["can"]]
        for s, k in ds:
            f = _f(k)
            goc = y + cd / 2 + f.tam * k["pt"] * PX + _nhac(k)
            d.text((x * S, goc * S), s, font=f.pil(max(1, round(_co(k) * PX * S))), fill=k.get("mau") or MAU["chu"], anchor="ls")
            x += f.rong(s, _co(k))
        y += cd


def lenh_cong_thuc(a):
    f = tim_font(a.font)
    try:
        manh, o = dan_cong_thuc(a.text, f, a.pt, a.cx, a.cy)
    except LoiKyPhap as e:
        print("LỖI ký pháp: %s" % e)
        return 1
    if f.thay:
        print("Máy chưa cài %s, đo tạm bằng %s" % (a.font, f.thay))
    print("Cả công thức: l=%s t=%s r=%s b=%s" % o)
    for m in manh:
        print("%-8s l=%-7s t=%-7s r=%-7s b=%-7s %s" % (m["the"], m["l"], m["t"], m["r"], m["b"],
              " ".join("%s(%spt%s)" % (d["chu"], d["pt"], " nghiêng" if d["nghieng"] else "") for h in m.get("khoi", []) for d in h)))
    if a.anh:
        S, le = 4, 12
        im = Image.new("RGB", (int((o[2] - o[0] + 2 * le) * S), int((o[3] - o[1] + 2 * le) * S)), "white")
        d = ImageDraw.Draw(im)
        for m in manh:
            m = dict(m, **{k: m[k] - (o[0] if k in "lr" else o[1]) + le for k in "ltrb"})
            if m["the"] == "rect":
                d.rectangle([m[k] * S for k in "ltrb"], fill=m["nen"])
                continue
            for h in m["khoi"]:
                ds = [(x["chu"], dict(ten=x["font"], pt=x["pt"], dam=x["dam"], nghieng=x["nghieng"], mau=x["mau"])) for x in h]
                ve_chu(d, dict(m, le=(0, 0), can="giua", can_doc="giua"), S, [(ds, _f(ds[0][1]).cao_dong(ds[0][1]["pt"]))])
        im.save(a.anh)
        print("Ảnh: %s" % a.anh)
    return 0


def lenh_font(a):
    kh = json.loads(Path(a.ke_hoach).read_text(encoding="utf-8-sig")) if a.ke_hoach else {}
    loi = 0
    for vai, k in bang_font_cua(kh).items():
        f = tim_font(k["ten"], k.get("dam", False), k.get("nghieng", False))
        if f.thay:
            loi = 1
            print("%-10s %s: CHƯA CÀI trên máy này" % (vai, k["ten"]))
            continue
        nhom = {"tiếng Việt": "ăâđêôơưẠậệộợựỹ", "Hy Lạp": "αβγθλμπρφωΔΩ", "toán": "√→≤≥≠≈±×°²₀"}
        thieu = {t: "".join(f.thieu(s)) for t, s in nhom.items()}
        print("%-10s %s: đã cài%s" % (vai, k["ten"], "".join(", thiếu %s: %s" % (t, s) for t, s in thieu.items() if s) or ", đủ kí tự"))
    return loi


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Xem trước công thức và kiểm font")
    ap.add_argument("--thu-muc-font", action="append", default=[], help="thêm thư mục chứa font")
    sp = ap.add_subparsers(dest="lenh", required=True)
    x = sp.add_parser("cong-thuc")
    x.add_argument("text")
    x.add_argument("--cx", type=float, default=540)
    x.add_argument("--cy", type=float, default=300)
    x.add_argument("--pt", type=float, default=20)
    x.add_argument("--font", default="Cambria Math")
    x.add_argument("--anh")
    x = sp.add_parser("font")
    x.add_argument("ke_hoach", nargs="?")
    a = ap.parse_args()
    THEM.extend(Path(d) for d in a.thu_muc_font)
    return {"cong-thuc": lenh_cong_thuc, "font": lenh_font}[a.lenh](a)


if __name__ == "__main__":
    sys.exit(main())
