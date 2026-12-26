#!/usr/bin/env python3
"""So lúc chữ hiện ra với lúc giọng giảng nhắc tới, để biết slide nào chữ chạy nhanh hoặc chậm hơn lời.

    python khop_loi.py bai.story                          soát cả bài, đọc thẳng từ file .story
    python khop_loi.py bai.story --slide 5,10             chỉ vài slide
    python khop_loi.py bai.story --sua bai_da_khop.story   ghi một bản mới đã dời các mốc bị lệch
    python khop_loi.py --preview                          soát đúng bản mà Storyline đang Preview (chạy khi cửa sổ Preview còn mở)
    python khop_loi.py --preview "THU_MUC\\Preview"        một thư mục Preview cụ thể

Cột "lệch" = lúc hiện trừ lúc nhắc: âm là hiện trước lời, dương là hiện sau lời.
Đạt khi chữ hiện trong khoảng từ 0,5 giây trước tới 1,5 giây sau lúc giọng nói tới nó. "xem lại" là lệch nhẹ mà thường vẫn chấp nhận được
(hiện từ đầu câu có nhắc tới nó, hoặc lặp lại chữ đã hiện đúng lúc): đọc ghi chú rồi quyết. "tự xét" là thứ script không so được, như tranh ảnh:
in kèm câu đang nói lúc nó hiện để người đọc tự xét.
Mốc từng từ có sẵn trong file .story khi Storyline tự tạo phụ đề; phụ đề nhập từ ngoài thì mốc từng từ là nội suy, sai số chừng 0,3 giây.
--sua chỉ dời dòng nào khớp chắc với lời. Dòng chỉ khớp một phần thì in ra ở mục CHƯA DỜI để người dùng nghe lại rồi quyết.
Chữ trên lớp (layer) không soát được, vì lớp hiện lúc người học bấm; slide nào có thì in tên.
Mã thoát 1 nếu còn chỗ SỚM hoặc MUỘN.
"""
import argparse
import json
import os
import re
import sys
import tempfile
import urllib.parse
from pathlib import Path

from moc_audio import SOM as LUI, giong, tach_tu
from story_io import Goi, LoiStory, chay, ds_slide, ten_the

SOM, MUON, CUNG = 0.5, 1.5, 0.1          # giây


def g2(x):
    return ("%.2f" % x).replace(".", ",")


class Muc:
    """Một thứ hiện ra trên slide. vat: các phần tử XML phải dời cùng nhau (chỉ có khi đọc từ .story)."""

    def __init__(self, luc, chu, o, khoa, ten, vat=None):
        self.luc, self.chu, self.o, self.khoa, self.ten, self.vat = luc, " ".join(chu.split()), o, khoa, ten, vat


class Trang:
    def __init__(self, so, ten, dai, cao, muc, tu, cau, chinh):
        self.so, self.ten, self.dai, self.cao, self.muc, self.cau, self.chinh = so, ten, dai, cao, sorted(muc, key=lambda m: (m.luc, m.o[1])), cau, chinh
        self.tu = [(t, a, z) for c, a, z in tu for t in tach_tu(c)]


# ================================================================ đọc từ .story
def tu_story(tep, chon):
    from story_vat import chu_cua, con_cua, do_dai, ds_doan, ds_vat, hop_cua, khung_slide, loi_giang, lop, moc, ten_vat
    goi = Goi(tep)
    ra = []
    for s in ds_slide(goi):
        if chon and s.so not in chon:
            continue
        goc = goi.cay(s.part)
        ds, muc = ds_vat(goc), []
        for i, e in enumerate(ds):
            the = ten_the(e)
            if the in ("sound", "video") or e.get("initState") == "Hidden" or e.get("parentG") and any((x.get("g") or "").lower() == e.get("parentG").lower() for x in ds):
                continue
            nhom = [x for x in con_cua(goc, e) if ten_the(x) != "group"] if the == "group" else [e]
            luc = sorted({moc(y)[0] for x in nhom for y in ds_doan(x) or [x]})
            if the == "group" and len(luc) == 1:       # cả nhóm hiện cùng lúc: coi như một vật, chữ gộp lại
                chu = " ".join(chu_cua(x) for x in sorted(nhom, key=lambda x: (round(hop_cua(x)[1] / 12), hop_cua(x)[0])))
                muc.append(Muc(luc[0] / 1000, chu, hop_cua(e), "#%d" % i, ten_vat(e), [e] + nhom))
                continue
            for x in nhom:
                k = "#%d" % ds.index(x)
                if ds_doan(x):
                    muc += [Muc(moc(p)[0] / 1000, next((c.text or "" for c in p if ten_the(c) == "text"), ""), hop_cua(x), "%s đoạn %d" % (k, j), ten_vat(x), [p])
                            for j, p in enumerate(ds_doan(x), 1)]
                else:
                    muc.append(Muc(moc(x)[0] / 1000, chu_cua(x), hop_cua(x), k, ten_vat(x), [x]))
        gg = loi_giang(goi, s.part)
        ra.append(Trang(s.so, s.ten, do_dai(goc) / 1000, khung_slide(goi)[1], muc, sorted((t for x in gg for t in x["tu"]), key=lambda t: t[1]),
                        sorted(c for x in gg for c in x["cau"]), all(x["chinh_xac"] for x in gg if x["tu"])))
        ra[-1].goc, ra[-1].part, ra[-1].co_am = goc, s.part, bool(gg)
        ra[-1].lop = [t for t, c in lop(goc)[1:] if any(chu_cua(e).strip() for e in ds_vat(c))]
    return goi, ra


# ================================================================ đọc từ bản Preview
def tim_preview():
    goc = Path(tempfile.gettempdir()) / "Articulate" / "Storyline"
    ds = [p.parents[3] for p in goc.glob("*/Preview/html5/data/js/data.js")]
    if not ds:
        raise LoiStory("Không thấy bản Preview nào trong %s. Mở bài trong Storyline, bấm F12 (Preview toàn bài) rồi chạy lại khi cửa sổ Preview còn mở" % goc)
    return max(ds, key=lambda p: (p / "html5/data/js/data.js").stat().st_mtime)


def _bo_js(s):
    """Nội dung chuỗi nháy đơn trong JavaScript."""
    return re.sub(r"\\(u[0-9a-fA-F]{4}|x[0-9a-fA-F]{2}|.)", lambda m: chr(int(m[1][1:], 16)) if len(m[1]) > 1 else {"n": "\n", "r": "\r", "t": "\t"}.get(m[1], m[1]), s, flags=re.S)


def phu_de_preview(tep):
    from story_vat import doc_phu_de
    m = re.search(r"globalLoadJsAsset\('[^']*',\s*(.*)\)", tep.read_text(encoding="utf-8-sig"), re.S)
    ds = json.loads(m[1])["captions"] if m else []
    return doc_phu_de(urllib.parse.unquote(ds[0]["data"])) if ds else []


def tu_preview(d, chon):
    from story_vat import tu_trong_cau
    d = Path(d)
    if not (d / "html5/data/js").is_dir():
        raise LoiStory("%s không phải thư mục Preview (thiếu html5/data/js)" % d)
    trang = []
    for p in (d / "html5/data/js").glob("*.js"):
        m = re.search(r"globalProvideData\('slide',\s*'(.*)'\)", p.read_text(encoding="utf-8-sig"), re.S)
        if m:
            trang.append(json.loads(_bo_js(m[1])))
    canh = {}
    try:                                               # thứ tự cảnh lấy trong data.js, để số slide chạy liền qua các cảnh
        m = re.search(r"globalProvideData\('data',\s*'(.*)'\)", (d / "html5/data/js/data.js").read_text(encoding="utf-8-sig"), re.S)
        for i, s in enumerate(json.loads(_bo_js(m[1]))["scenes"]):
            for j, x in enumerate(s["slides"]):
                canh[x["id"]] = (i, j)
    except (KeyError, TypeError, ValueError):
        pass
    trang.sort(key=lambda s: canh.get(s["id"], (99, s["slideNumberInScene"])))
    ra = []
    for so, s in enumerate(trang, 1):
        if chon and so not in chon:
            continue
        L = s["slideLayers"][0]
        muc, am = [], []

        def chu(o):
            t = o.get("textLib") or []
            if t and t[0].get("type") == "hiddentext":
                return None                             # khung cha của các đoạn hiện lần lượt
            v = ((o.get("data") or {}).get("vectorData") or {}).get("altText") or ""
            return v if t else ""

        tat = {}

        def duyet(ds, cha, x0, y0):
            for o in ds or []:
                x, y = x0 + (o.get("xPos") or 0), y0 + (o.get("yPos") or 0)
                tat[(cha + "." if cha else "") + o["id"]] = (o, (x, y, x + (o.get("width") or 0), y + (o.get("height") or 0)))
                if o.get("kind") == "objgroup":
                    duyet(o.get("objects"), o["id"], x, y)

        duyet(L["objects"], "", 0, 0)
        for e in L["timeline"]["events"]:
            if e["kind"] != "ontimelinetick":
                continue
            hien = [a["objRef"]["value"] for a in e["actions"] if a["kind"] == "show" and a.get("objRef")]
            am += [(e["time"] / 1000, a["objRef"]["value"]) for a in e["actions"] if a["kind"] == "media_play"]
            for k in hien:
                o, vi = tat.get(k, (None, None))
                cha = k.split(".")[0] if "." in k else None
                if o is None or cha and cha in hien and tat.get(cha, ({},))[0].get("kind") == "objgroup":
                    continue
                if o.get("kind") == "objgroup":
                    con = [tat[c] for c in hien if c.startswith(k + ".") and c in tat]
                    t = " ".join(chu(c) or "" for c, _ in sorted(con, key=lambda c: (round(c[1][1] / 12), c[1][0])))
                else:
                    t = chu(o)
                if t is not None:
                    v = ((o.get("data") or {}).get("vectorData") or {}).get("altText") or o.get("kind") or ""
                    muc.append(Muc(e["time"] / 1000, t, vi, k, v if not t else ""))
        tu, cau = [], []
        for t0, k in am:
            p = d / "story_content" / (k + "_captions.js")
            for a, z, c in phu_de_preview(p) if p.is_file() else []:
                cau.append((t0 + a, t0 + z, c))
        tu = tu_trong_cau(sorted(cau))
        ra.append(Trang(so, s.get("title") or "", L["timeline"]["duration"] / 1000, s["height"], muc, tu, sorted(cau), False))
        ra[-1].co_am = bool(am)
        ra[-1].lop = ["Lớp %d" % i for i, x in enumerate(s["slideLayers"][1:], 1) if '"textLib"' in json.dumps(x)]
    return ra


# ================================================================ đối chiếu
def canh_cuc_bo(T, N, nguong=0.8, toi_da=5):
    """Những chỗ trong lời giảng N nói tới chữ T, mỗi chỗ là danh sách [(từ thứ i của T, từ thứ j của N)] theo thứ tự lời."""
    n, m, ho = len(T), len(N), -0.35
    H = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            H[i][j] = max(0.0, H[i - 1][j - 1] + 2 * giong(T[i - 1], N[j - 1]) - 0.9, H[i - 1][j] + ho, H[i][j - 1] + ho)
    o = sorted(((H[i][j], i, j) for i in range(1, n + 1) for j in range(1, m + 1) if H[i][j] > 1), reverse=True)
    ra, dung = [], set()
    for d, i, j in o:
        if d < nguong * o[0][0] or len(ra) >= toi_da:
            break
        cap = []
        while i and j and H[i][j] > 0:
            if abs(H[i][j] - (H[i - 1][j - 1] + 2 * giong(T[i - 1], N[j - 1]) - 0.9)) < 1e-9:
                i, j = i - 1, j - 1
                cap.append((i, j))
            elif abs(H[i][j] - (H[i - 1][j] + ho)) < 1e-9:
                i -= 1
            else:
                j -= 1
        cap = [(x, y) for x, y in reversed(cap) if giong(T[x], N[y]) >= 0.6]
        if cap and not dung & {y for _, y in cap}:
            dung |= {y for _, y in cap}
            ra.append(cap)
    return ra


def noi_nhac(T, tu):
    """[(giây nhắc, từ đầu tiên khớp trong T, số từ khớp, {các từ của lời})]: mọi lúc mà lời giảng bắt đầu nói tới chữ này."""
    N, ra = [t for t, _, _ in tu], []
    for phan, toi_thieu in ((T, max(2, 0.5 * len(T)) if len(T) < 10 else 5), (T[:8], 4)) if len(T) > 10 else ((T, max(2, 0.5 * len(T))),):
        for cap in canh_cuc_bo(phan, N, 0.8 if phan is T else 0.65):
            if len(cap) < toi_thieu:
                continue
            cum = [[cap[0]]]                           # nghỉ hơn 1 giây giữa hai từ khớp thì coi là hai lần nhắc
            for x, y in zip(cap, cap[1:]):
                if tu[y[1]][1] - tu[x[1]][2] > 1:
                    cum.append([])
                cum[-1].append(y)
            qua = 0
            for c in cum:                              # tên khái niệm nhắc trước, nội dung nói sau: lấy cả hai mốc
                if qua <= len(cap) / 3:
                    ra.append((tu[c[0][1]][1], c[0][0], len(cap), {y for _, y in cap}))
                qua += len(c)
    return ra


def cau_luc(t, cau):
    """Câu đang nói ở giây t; đang lặng thì lấy câu kế tiếp."""
    for a, z, c in cau:
        if t <= z:
            return c if t >= a - 0.05 else "(lặng) rồi " + c
    return "(đã hết lời)"


def dau_cau(t, cau):
    """Giây bắt đầu của trọn câu chứa giây t (phụ đề hay ngắt câu ở dấu phẩy nên phải lùi về sau dấu chấm gần nhất)."""
    dau = None
    for i, (a, z, c) in enumerate(cau):
        if i == 0 or cau[i - 1][2].rstrip()[-1:] in ".!?…:" or a - cau[i - 1][1] > 0.9:
            dau = a
        if t <= z:
            return dau
    return dau if dau is not None else t


def soi(tr):
    """[(mục, kết luận, lúc nhắc, lệch, ghi chú)] của một slide."""
    ra, truoc, da_co = [], None, []
    co_chu = [m.luc for m in tr.muc if len(tach_tu(m.chu)) >= 2]
    for m in tr.muc:
        T = tach_tu(m.chu)
        noi_tiep = truoc is not None and m.khoa.partition(" ")[0] == truoc.khoa.partition(" ")[0] and " " in m.khoa and abs(m.luc - truoc.luc) <= CUNG \
            and m.chu[:1].islower() and truoc.chu.rstrip()[-1:] not in ".:;!?"
        truoc = m
        if m.luc <= 0.3:
            if len(T) >= 2 and m.o[1] > 0.2 * tr.cao and tr.tu:
                k = [x[0] for x in noi_nhac(T, tr.tu) if x[2] >= 0.6 * len(T)]
                if k and min(k) > 3:
                    ra.append((m, "có sẵn", min(k), None, "có từ đầu slide, lời nhắc tới lúc %s" % g2(min(k))))
            continue
        if noi_tiep:                                   # một câu bị xuống dòng thành hai đoạn thì hiện cùng nhau là đúng
            continue
        if len(T) < 2:
            if not any(abs(m.luc - t) <= CUNG for t in co_chu):
                ra.append((m, "tự xét", None, None, "đang nói: " + cau_luc(m.luc, tr.cau)))
            continue
        k = noi_nhac(T, tr.tu)
        if not k:
            ra.append((m, "tự xét", None, None, "lời giảng không có câu này; đang nói: " + cau_luc(m.luc, tr.cau)))
            continue
        t, i0, sl, cho = min(k, key=lambda x: abs(m.luc - x[0]))
        lech = round(m.luc - t, 2)
        khac = ", ".join(sorted({g2(x[0]) for x in k if abs(x[0] - t) > 2 and not x[3] & cho}, key=lambda x: float(x.replace(",", "."))))
        gc = ["chỉ khớp %d/%d từ" % (sl, len(T))] if sl < 0.6 * len(T) else []
        if lech > MUON:
            if any(len(c & cho) >= 0.7 * len(cho) for c in da_co):
                kl = "xem lại"
                gc.append("đã có chữ khác hiện đúng lúc nhắc")
            else:
                kl = "MUỘN"
        elif lech >= -SOM - 0.25 * min(i0, 4):
            kl = "đạt"
            da_co.append(cho)
        elif m.luc >= dau_cau(t, tr.cau) - SOM and (lech >= -2 or i0 >= 3 or sl < 0.8 * len(T)):
            kl = "xem lại"
            gc.append("hiện từ đầu câu có nhắc tới nó")
        else:
            kl = "SỚM"
        if khac:
            gc.append("còn nhắc lúc " + khac)
        ra.append((m, kl, t, lech, "; ".join(gc)))
    return ra


def in_trang(tr, kq):
    print("\nSlide %s \"%s\", dài %s giây%s" % (tr.so, tr.ten, g2(tr.dai), "" if tr.tu else ", " + ("lời giảng chưa có phụ đề nên không soát được" if tr.co_am else "không có lời giảng")))
    if not tr.tu:
        return
    if not kq:
        print("  không có vật nào hiện giữa chừng")
    for m, kl, t, lech, gc in kq:
        print("  %7s  %7s  %6s  %-8s %-12s %s%s" % (g2(m.luc), g2(t) if t is not None else "", ("%+.2f" % lech).replace(".", ",") if lech is not None else "", kl, m.khoa if m.khoa[:1] == "#" else "",
              "\u201c%s\u201d" % (m.chu if len(m.chu) <= 60 else m.chu[:57] + "...") if m.chu else "[%s]" % (m.ten or "hình"), "  (%s)" % gc if gc else ""))


# ================================================================ sửa
def sua(goi, trang, kq_ds, ra, ghi_de=False):
    """Dời các mốc SỚM, MUỘN về trước lời nhắc 0,25 giây; vật hiện cùng lúc đi theo, vật tắt đúng lúc đó cũng tắt theo mốc mới."""
    from story_vat import dat_moc, do_dai, ds_doan, ds_vat, moc
    n = 0
    for tr, kq in zip(trang, kq_ds):
        cu = {}
        for m, kl, t, lech, gc in kq:
            if kl in ("SỚM", "MUỘN") and "chỉ khớp" not in gc:
                cu.setdefault(round(m.luc * 1000), []).append(t)
        if not cu:
            continue
        doi = {b: max(0, round(min(ts) * 1000) - LUI) for b, ts in cu.items()}
        dat_roi = {round(m.luc * 1000) for m, kl, *_ in kq if kl in ("đạt", "xem lại")}
        het = do_dai(tr.goc)
        for e in ds_vat(tr.goc):
            if ten_the(e) in ("sound", "video"):
                continue
            for x in ds_doan(e) or [e]:
                b, d, cuoi = moc(x)
                m1 = next((moi for b0, moi in doi.items() if abs(b - b0) <= CUNG * 1000 and b0 not in dat_roi or abs(b - b0) <= 1 and
                           any(x in (m.vat or []) for m, kl, *_ in kq if kl in ("SỚM", "MUỘN"))), None)
                k1 = next((moi for b0, moi in doi.items() if not cuoi and abs(b + d - b0) <= CUNG * 1000), None)
                if m1 is None and k1 is None:
                    continue
                bd = b if m1 is None else m1
                kt = het if cuoi else b + d if k1 is None else k1
                dat_moc(x, bd, max(500, kt - bd), cuoi)
                n += 1
        for b0, moi in sorted(doi.items()):
            print("  slide %s: mốc %s -> %s giây" % (tr.so, g2(b0 / 1000), g2(moi / 1000)))
        goi.sua(tr.part)
    if n:
        goi.luu(ra, ghi_de)
    return n


def main():
    ap = argparse.ArgumentParser(description="So lúc chữ hiện với lời giảng", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("\n", 1)[1])
    ap.add_argument("bai", nargs="?")
    ap.add_argument("--slide", help="ví dụ 5,7 hoặc 3-6")
    ap.add_argument("--preview", nargs="?", const="", metavar="THU_MUC")
    ap.add_argument("--sua", metavar="FILE_MOI", help="ghi bản mới đã dời các mốc SỚM, MUỘN")
    ap.add_argument("--ghi-de", action="store_true", help="cho phép --sua ghi đè file gốc hoặc file đã có người chỉnh tay (có sao lưu)")
    ap.add_argument("--chi-loi", action="store_true", help="chỉ in chỗ cần xem")
    a = ap.parse_args()
    chon = set()
    for x in (a.slide or "").replace(" ", "").split(",") if a.slide else []:
        d, _, c = x.partition("-")
        chon |= set(range(int(d), int(c or d) + 1))
    if a.preview is None and not a.bai:
        ap.error("cần file .story hoặc --preview")
    goi = None
    if a.preview is not None:
        d = Path(a.preview) if a.preview else tim_preview()
        print("Bản Preview: %s" % d)
        trang = tu_preview(d, chon)
    else:
        goi, trang = tu_story(a.bai, chon)
    print("%7s  %7s  %6s" % ("hiện", "nhắc", "lệch"))
    kq_ds, dem = [soi(t) for t in trang], {}
    for t, kq in zip(trang, kq_ds):
        for x in kq:
            dem[x[1]] = dem.get(x[1], 0) + 1
        loc = [x for x in kq if x[1] != "đạt"] if a.chi_loi else kq
        if not a.chi_loi or loc:
            in_trang(t, loc)
    print("\n" + ", ".join("%d %s" % (v, k) for k, v in sorted(dem.items())) + "." if dem else "\nKhông có gì để đối chiếu.")
    khong = [t.so for t in trang if t.co_am and not t.tu]
    if khong:
        print("Chưa soát được slide %s: lời giảng chưa có phụ đề. Mở bài trong Storyline cho nó tự tạo phụ đề (hoặc chạy moc_audio.py), lưu, rồi chạy lại." % ", ".join(map(str, khong)))
    co_lop = ["%s (%s)" % (t.so, ", ".join(t.lop)) for t in trang if t.lop]
    if co_lop:
        print("CHƯA SOÁT chữ trên lớp của slide %s: lớp hiện lúc người học bấm nên không so được, tự mở Preview xem." % "; ".join(co_lop))
    if any(not t.chinh and t.tu for t in trang):
        print("Mốc từng từ là nội suy từ phụ đề từng câu, sai số chừng 0,3 giây.")
    xau = dem.get("SỚM", 0) + dem.get("MUỘN", 0)
    if a.sua:
        if goi is None:
            raise LoiStory("--sua cần file .story, không sửa được bản Preview")
        con_lai = [(t, m, kl, nhac, gc) for t, kq in zip(trang, kq_ds) for m, kl, nhac, _, gc in kq if kl in ("SỚM", "MUỘN") and "chỉ khớp" in gc]
        ma = 0
        if xau and sua(goi, trang, kq_ds, a.sua, a.ghi_de):
            import kiem_tra_story
            ma = kiem_tra_story.kiem_tra(a.sua, a.bai)
        else:
            print("Không dời mốc nào, chưa ghi file %s." % a.sua)
        for t, m, kl, nhac, gc in con_lai:
            print("CHƯA DỜI  slide %s %s \u201c%s\u201d: %s, hiện %s, có thể nhắc lúc %s (%s). Nghe lại rồi dời bằng việc moc của sua_story.py" % (
                t.so, m.khoa, m.chu if len(m.chu) <= 60 else m.chu[:57] + "...", kl, g2(m.luc), g2(nhac), gc))
        return 1 if con_lai else ma
    return 1 if xau else 0


if __name__ == "__main__":
    chay(main)
