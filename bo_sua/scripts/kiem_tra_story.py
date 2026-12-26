#!/usr/bin/env python3
"""Soát một file .story: vỏ gói, slide, ảnh, audio, nút, mốc thời gian, chữ. Chỉ đọc, không sửa.

    python kiem_tra_story.py bai.story                             soát một file bất kì
    python kiem_tra_story.py bai.story --goc template.story         tách riêng những gì file gốc vốn đã thế
    python kiem_tra_story.py bai.story --ke-hoach ke_hoach.json     so thêm chữ trong file với kế hoạch

Có --goc thì lỗi sẵn có của file gốc in là LỖI CŨ và không tính vào mã thoát, nhưng bài vẫn còn lỗi đó. Trước khi giao, chạy một lần không có --goc.
dung_story.py và sua_story.py tự gọi script này sau mỗi lần ghi file.
Mã thoát 1 nếu còn LỖI. Sạch lỗi ở đây chưa thay được bước mở file và Preview trong Storyline.
"""
import argparse
import contextlib
import os
import posixpath
import re
import subprocess
import unicodedata
import zipfile
from pathlib import Path

import bo_cuc
from doc_nguon import chuan_hoa
from doc_story import la_nen
from story_io import (BOM, KHONG, NS_REL, RE_GUID, STORY, SUMMARY, THEME, Goi, LoiStory, cac_con, chay, con, ds_slide, etree, ma_ngan, md5, ten_the)
from story_vat import (ban_ghi_media, chu_cua, chu_de, con_cua, dich_nhay, do_dai, ds_doan, ds_trigger, ds_vat, hop_cua, huong_nut, khoi_cua,
                       loi_giang, lop, moc, tai_lieu_cua, ten_font, ten_vat, tep_media, noi_media, noi_thua)
from ve_story import Ve

TEN_CHUNG = re.compile(r"(untitled slide|slide ?\d*|\d+\.\d+.*|ph[aầ]n ?(\.\.\.|…)?|new slide|blank)$", re.I)


class Muc:
    """Một mục kiểm tra. Mỗi phát hiện kèm khoá không chứa số slide, để biết file gốc có sẵn nó hay không."""

    def __init__(self, ten):
        self.ten, self.loi, self.canh, self.khong, self.nho = ten, [], [], [], []

    def __call__(self, dk, cau, khoa=None, canh=False):
        if dk:
            (self.canh if canh else self.loi).append((khoa or re.sub(r"slide \d+", "", cau), cau))


def noi(s, e=None):
    return "slide %s%s" % (s.so, "" if e is None else " '%s'" % ten_vat(e))


# ================================================================ vỏ gói
def kt_goi(m, g):
    k = Muc("Vỏ gói và XML")
    with zipfile.ZipFile(m.duong) as z:
        hong, ten = z.testzip(), [i.filename for i in z.infolist() if not i.is_dir()]
    k(hong, "%s hỏng trong gói" % hong)
    k(len(ten) != len(set(ten)), "có phần bị trùng tên trong gói")
    for t in m.ten_part():
        if t.endswith((".xml", ".rels")):
            try:
                goc = m.cay(t)
            except LoiStory as e:
                k(True, str(e))
                continue
            b = m.doc(t)
            k(re.match(r"ns\d+$", goc.prefix or ""), "%s bị đổi tiền tố thành %s:" % (t, goc.prefix))
            k(not b.startswith(BOM) and (not g or g.co(t) and g.doc(t).startswith(BOM) or not g.co(t)), "%s thiếu BOM" % t)
        i = m.info[t]
        k(i.date_time[0] <= 1980 and not (g and g.co(t) and g.info[t].date_time[0] <= 1980), "%s ghi ngày 1980" % t)
        k(g and g.co(t) and g.info[t].compress_type != i.compress_type, "%s đổi kiểu nén so với file gốc" % t)
    for t in ("docProps/app.xml", "docProps/featureManifest.xml"):
        k(g and g.co(t) and (not m.co(t) or m.doc(t) != g.doc(t)), "%s khác file gốc, phải giữ nguyên" % t)
    return k


def kt_lien_ket(m, g):
    k = Muc("Liên kết giữa các phần")
    for t in (t for t in m.ten_part() if t.endswith(".rels")):
        r, ma = m.cay(t), set()
        k(r.nsmap.get(None) != NS_REL, "%s sai namespace" % t)
        for x in r:
            k(x.get("Id") in ma, "%s trùng Id %s" % (t, x.get("Id")))
            ma.add(x.get("Id"))
            if x.get("TargetMode") != "External":
                d = x.get("Target") or ""
                d = d.lstrip("/") if d.startswith("/") else posixpath.normpath(posixpath.join(posixpath.dirname(posixpath.dirname(t)), d))
                k(not m.co(d), "%s trỏ tới %s không có trong gói" % (t, d))
    ct = m.cay("[Content_Types].xml")
    mac = {(x.get("Extension") or "").lower() for x in ct if ten_the(x) == "Default"}
    rieng = {(x.get("PartName") or "").lstrip("/") for x in ct if ten_the(x) == "Override"}
    for t in m.ten_part():
        k(t != "[Content_Types].xml" and t not in rieng and t.rsplit(".", 1)[-1].lower() not in mac, "%s chưa khai kiểu nội dung" % t)
    for t in rieng:
        k(not m.co(t), "khai kiểu cho %s nhưng gói không có" % t)
    return k


def mo_bang_net(p):
    """Mở gói bằng thư viện đóng gói của .NET, thứ Storyline dùng. Trả về None nếu được, chuỗi lỗi nếu hỏng, False nếu máy không thử được."""
    if os.name != "nt":
        return False
    lenh = ("$ErrorActionPreference='Stop'; [Console]::OutputEncoding=[Text.Encoding]::UTF8; Add-Type -AssemblyName WindowsBase; "
            "$g=[IO.Packaging.Package]::Open($env:TEP_STORY,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); "
            "try { foreach($p in $g.GetParts()){ if($p.Uri.OriginalString -notlike '*.rels'){ [void]@($p.GetRelationships()) } }; 'DUOC' } finally { $g.Close() }")
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", lenh], capture_output=True, timeout=60, env=dict(os.environ, TEP_STORY=str(Path(p).resolve())))
    except (OSError, subprocess.TimeoutExpired):
        return False
    return None if b"DUOC" in r.stdout else (r.stderr.decode("utf-8", "replace").strip().splitlines() or ["không rõ lỗi"])[0][:200]


# ================================================================ slide và vật
def kt_dang_ky(m, g):
    k, ds = Muc("Đăng ký slide"), ds_slide(m, True)
    st = m.cay(STORY)
    tep = {t for t in m.ten_part() if re.fullmatch(r"story/slides/[^/]+\.xml", t)}
    k(tep != {s.part for s in ds}, "file trong story/slides không khớp danh sách trong story.xml: %s" % ", ".join(sorted(tep ^ {s.part for s in ds})[:4]))
    muc = [(x.get("refG") or "").lower() for x in st.iter() if ten_the(x) == "tocSlideEntry"]
    guid = [s.g.lower() for s in ds if not s.ngan_hang]
    k(sorted(set(muc) & {s.g.lower() for s in ds}) != sorted(set(muc)), "mục lục còn dòng trỏ tới slide đã mất (Storyline bỏ qua)", canh=True)
    k(set(guid) - set(muc), "mục lục thiếu %d slide" % len(set(guid) - set(muc)), canh=True)
    for s in ds:
        k(s.rid != "R" + ma_ngan(s.g), "%s: mã quan hệ không theo quy tắc của Storyline" % noi(s), canh=True)
    if m.co(SUMMARY):
        su = m.cay(SUMMARY)
        co = [(x.get("g") or "").lower() for x in su.iter() if ten_the(x) == "slide"]
        k(sorted(co) != sorted(s.g.lower() for s in ds), "summary.xml ghi %d slide, story.xml có %d" % (len(co), len(ds)))
        n = con(su, "publish").get("slidecount") if con(su, "publish") is not None else None
        k(n and n.isdigit() and int(n) not in (len(ds), 2 * len(ds)), "slidecount trong summary.xml là %s, bài có %d slide" % (n, len(ds)))
    k.nho.append("%d slide" % len(guid))
    return k


def kt_vat(m, g):
    """Thẻ con bắt buộc lấy từ chính file gốc: cái gì mọi vật cùng loại đều có thì vật mới cũng phải có."""
    k, mau = Muc("Cấu trúc từng vật"), {}
    for nguon in [g or m]:
        for s in ds_slide(nguon, True):
            for _, chua in lop(nguon.cay(s.part)):
                for e in ds_vat(chua):
                    co = {ten_the(x) for x in e}
                    mau[ten_the(e)] = mau.get(ten_the(e), co) & co
    thay, dem, khung = {}, 0, Ve(m).khung
    for s in ds_slide(m, True):
        goc = m.cay(s.part)
        for ten, x in [("slide", goc)] + [(ten_vat(e), e) for _, c in lop(goc) for e in ds_vat(c)]:
            v = (x.get("g") or "").lower()
            k(v in thay and v != KHONG, "%s: '%s' trùng GUID với %s" % (noi(s), ten, thay.get(v)))
            thay[v] = "%s '%s'" % (noi(s), ten)
        for _, chua in lop(goc):
            ds = ds_vat(chua)
            nhom = {e.get("g").lower(): e for e in ds if ten_the(e) == "group"}
            for e in ds:
                dem += 1
                c = con(e, "sldSz")
                k(c is not None and abs(float(c.get("w") or 0) * khung[1] - float(c.get("h") or 0) * khung[0]) > khung[0] * 3,
                  "%s dựng cho khung %sx%s, bài này khung %.0fx%.0f: Storyline sẽ kéo giãn" % (noi(s, e), c.get("w") if c is not None else "", c.get("h") if c is not None else "", *khung),
                  canh=True)
                thieu = mau.get(ten_the(e), {"tmProps", "tmCtxLst", "loc"}) - {ten_the(x) for x in e} - {"text", "issues", "fmtText", "plain"}      # bốn thẻ này file thật cũng có lúc không ghi
                thieu = set(thieu) - {"extTmLst"}      # chỉ có khi vật được chọn hiện xuyên qua lớp, không bắt buộc
                k(thieu, "%s thiếu thẻ %s" % (noi(s, e), ", ".join(sorted(thieu))))
                d = con(e, "dialData")
                k(d is not None and len(d) and {"values", "rotationPoint"} - {ten_the(x) for x in d}, "%s: dialData thiếu thẻ con" % noi(s, e))
                k(con(e, "text") is not None and "<" in (con(e, "text").text or "") and tai_lieu_cua(e) is None, "%s: phần chữ hỏng XML" % noi(s, e))
            for v, e in nhom.items():
                a = {(x.text or "").strip().lower() for x in cac_con(con(e, "childLst"), "g")}
                b = {x.get("g").lower() for x in ds if (x.get("parentG") or "").lower() == v}
                k(a != b, "%s: danh sách vật trong nhóm không khớp" % noi(s, e), canh=True)
    k.nho.append("%d vật" % dem)
    return k


def kt_media(m, g):
    k = Muc("Ảnh và audio")
    kho, theme = ban_ghi_media(m), {}
    for x in con(con(m.cay(THEME), "assetLst"), "mediaLst"):
        c = con(x, "md5Checksum")
        if isinstance(x.tag, str) and x.get("g"):
            theme[x.get("g").lower()] = (con(c, "stream").text or "").strip().lower() if c is not None and con(c, "stream") is not None else ""
    dung = {}
    for s in ds_slide(m, True):
        r = {(x.get("Target") or "").lstrip("/") for x in m.cay(m.ten_rels(s.part))} if m.co(m.ten_rels(s.part)) else set()
        for x in m.cay(s.part).iter():
            for a in ("assetG", "ccG"):
                v = (x.get(a) or "").lower() if isinstance(x.tag, str) else ""
                if RE_GUID.fullmatch(v) and v != KHONG:
                    t = tep_media(m, v)
                    dung[v] = "%s <%s>" % (noi(s), ten_the(x))
                    k(v in kho and t and t not in r, "%s: chưa nối tới %s" % (noi(s), t))
    for v, o in dung.items():
        k(v not in kho or v not in theme, "%s dùng một tệp chưa đăng ký" % o)
        if v in kho:
            t = tep_media(m, v)
            k(not t, "%s: thiếu tệp %s" % (o, kho[v][0].get("displayName")))
            k(t and kho[v][1] and md5(m.doc(t)) != kho[v][1], "%s: tệp %s không đúng nội dung đã đăng ký" % (o, kho[v][0].get("displayName")))
            k(theme.get(v) != kho[v][1], "%s: story.xml và theme.xml ghi khác nhau về %s" % (o, kho[v][0].get("displayName")))
    co, goi_ten = noi_media(m), lambda v: kho[v][0].get("displayName") or v
    le = [goi_ten(v) for v in kho if tep_media(m, v) not in co]
    k(le, "%d tệp có trong danh sách media nhưng không phần nào nối tới, Storyline sẽ báo 'Some assets are causing a problem': %s" % (len(le), ", ".join(le)))
    for s in ds_slide(m, True):
        thua = [goi_ten(v) for _, v in noi_thua(m, s.part)]
        k(thua, "%s còn nối tới tệp không dùng nữa: %s" % (noi(s), ", ".join(thua)), canh=True)
    k.nho.append("%d tệp" % len(dung))
    return k


# ================================================================ nút, lời giảng, mốc
def kt_nut(m, g):
    k, ds = Muc("Nút chuyển slide"), ds_slide(m)
    tat = {s.g.lower() for s in ds_slide(m, True)}
    so, rong = {s.g.lower(): i for i, s in enumerate(ds)}, Ve(m).khung[0]
    for i, s in enumerate(ds):
        goc, di = m.cay(s.part), set()
        truoc, sau = ds[i - 1].g if i else None, ds[i + 1].g if i + 1 < len(ds) else None
        nhay = [(c, d, dich_nhay(d)) for c, _, d in ds_trigger(goc) if dich_nhay(d) and d.get("enabled") != "false"]
        menu = len({d for c, dt, d in nhay if d not in ("next", "prev") and not huong_nut(c, dt, rong)}) > 1
        for c, dt, d in nhay:
            slide = ten_the(c) in ("sld", "sldLayer")
            ten = "%s%s" % (noi(s), "" if slide else " '%s'" % ten_vat(c))
            if d not in ("next", "prev") and d not in tat:
                k(True, "%s nhảy tới một slide không còn trong bài" % ten)
                continue
            j = i + 1 if d == "next" else i - 1 if d == "prev" else so.get(d)
            if j is None:
                continue
            di.add(j)
            k(not slide and j >= len(ds), "%s là nút tới nhưng đây là slide cuối" % ten, canh=True)
            k(not slide and j < 0, "%s là nút lùi nhưng đây là slide đầu" % ten, canh=True)
            h = 0 if menu or slide else huong_nut(c, dt, rong)
            k(h and 0 <= j < len(ds) and j != i + h, "%s là nút %s nhưng nhảy tới slide %d chứ không phải slide %d (sua_story.py --nut nối lại được)" % (ten, "tới" if h == 1 else "lùi", j + 1, i + h + 1),
              "%s %s" % (ten_vat(c), d), canh=True)
        nav = con(goc, "navData")
        k(i + 1 < len(ds) and not any(j > i for j in di) and not (nav is not None and nav.get("next") == "true"),
          "%s không có nút nào đi tiếp" % noi(s), "di tiep %s" % s.ten, canh=True)
    return k


def kt_loi_giang(m, g):
    k, co, khong = Muc("Lời giảng"), 0, []
    for s in ds_slide(m):
        goc, ds = m.cay(s.part), loi_giang(m, s.part)
        het = do_dai(goc)
        for x in ds:
            co += 1
            p = con(x["vat"], "sndProps")
            k(p.get("mute") == "true", "%s: %s đang tắt tiếng" % (noi(s), x["ten"]))
            k(het < x["bat_dau"] + x["dai"] - 50, "%s hết ở giây %.1f, trước khi %s đọc xong (%.1f)" % (noi(s), het / 1000, x["ten"], (x["bat_dau"] + x["dai"]) / 1000))
            k(any(d.get("action") == "playMedia" and x["vat"].get("g").lower() in etree.tostring(t, encoding="unicode").lower() for _, t, d in ds_trigger(goc)),
              "%s: %s vừa tự phát vừa có trigger phát, dễ nghe hai lần và kéo thanh tua không khớp" % (noi(s), x["ten"]), canh=True)
        for a, b in zip(sorted(ds, key=lambda x: x["bat_dau"]), sorted(ds, key=lambda x: x["bat_dau"])[1:]):
            k(a["bat_dau"] + a["dai"] > b["bat_dau"] + 100, "%s: %s và %s phát chồng lên nhau" % (noi(s), a["ten"], b["ten"]))
        if not ds:
            khong.append(str(s.so))
    k.nho.append("%d audio" % co if co else "bài chưa có lời giảng")
    if co and khong:
        k.nho.append("slide không có lời giảng: " + ", ".join(khong))
    return k


def kt_moc(m, g):
    k = Muc("Mốc thời gian")
    for s in ds_slide(m):
        goc = m.cay(s.part)
        het = do_dai(goc)
        for e in ds_vat(goc):
            if ten_the(e) in ("sound", "group", "video", "ph", "btnPh"):
                continue
            p, dau = ds_doan(e), 0
            for x in p or [e]:
                b, d, giu = moc(x)
                k(b >= het, "%s hiện ở giây %.1f, sau khi slide đã hết (%.1f)" % (noi(s, e), b / 1000, het / 1000))
                k(het - 500 < b < het, "%s hiện ở giây %.1f, chỉ còn chưa tới nửa giây là hết slide" % (noi(s, e), b / 1000), canh=True)
                k(not giu and d < 1000 and chu_cua(e).strip(), "%s chỉ hiện %d ms" % (noi(s, e), d), canh=True)
                k(not giu and het - 2000 <= b + d < het - 50, "%s biến mất %.1f giây trước khi slide hết. Để 'Show until end' nếu không cố ý"
                  % (noi(s, e), (het - b - d) / 1000), canh=True)
            if p:
                chu = "\n".join("".join(y["chu"] for y in x["manh"]) for x in khoi_cua(e))
                for x in p:
                    a, z = int(x.get("start") or 0), int(x.get("end") or 0)
                    k(z > len(chu) or not chu[a:z].strip() or a and chu[a - 1] != "\n", "%s: mốc từng đoạn lệch so với chữ" % noi(s, e))
                    break_ = k.loi and k.loi[-1][1].endswith("lệch so với chữ")
                    if break_:
                        break
    return k


# ================================================================ chữ và bố cục
def kt_chu(m, g):
    k, ve = Muc("Chữ và bố cục"), Ve(m)
    rong, cao = ve.khung
    font, trong_anh, ten_slide = {}, [], []
    for s in ds_slide(m):
        goc = m.cay(s.part)
        cd = chu_de(m, goc)
        if TEN_CHUNG.fullmatch(s.ten.strip() or "slide"):
            ten_slide.append("%s (%s)" % (s.so, s.ten or "trống"))
        for ten_lop, chua in lop(goc):
            for e in ds_vat(chua):
                if ten_the(e) in ("sound", "group", "ph", "btnPh") or (e.get("initState") or "").lower() == "hidden":
                    continue
                o, c = hop_cua(e), chu_cua(e)
                if ten_the(e) == "pic" and not la_nen(e, ve.khung) and not e.get("parentG"):
                    k(o[2] <= 0 or o[3] <= 0 or o[0] >= rong or o[1] >= cao, "%s nằm hẳn ngoài slide" % noi(s, e), "ngoai %s" % (o,), canh=True)
                if not c.strip():
                    continue
                kq = ve.dan_chu(e, cd)
                if not kq:
                    continue
                for ds, *_ in kq["dong"]:
                    for _, q in ds:
                        font.setdefault(q["ten"], str(s.so))
                h = kq["o"][3] - kq["o"][1]
                y = {"tren": kq["o"][1], "giua": (kq["o"][1] + kq["o"][3] - kq["cao"]) / 2, "duoi": kq["o"][3] - kq["cao"]}[kq["doc"]]
                k(kq["cao"] > h + 4 and e.get("autoFit") != "resize", "%s: chữ cao %.0f px, khung chỉ có %.0f px" % (noi(s, e), kq["cao"], h), "tran %s" % c[:40], canh=True)
                k(kq["qua"] > 1, "%s có từ dài hơn khung" % noi(s, e), "dai %s" % c[:40], canh=True)
                w = max(sum(bo_cuc._f(q).rong(x, bo_cuc._co(q)) for x, q in d[0]) for d in kq["dong"])
                x0 = {"trai": kq["o"][0], "giua": (kq["o"][0] + kq["o"][2] - w) / 2, "phai": kq["o"][2] - w}[kq["dong"][0][2]]
                k(x0 < -1 or x0 + w > rong + 1 or y < -1 or y + kq["cao"] > cao + 1, "%s: chữ ra ngoài mép slide" % noi(s, e), "mep %s" % c[:40], canh=True)
                if c.strip().startswith("[Khung ảnh"):
                    trong_anh.append("slide %s: %s" % (s.so, c.strip()[1:-1].split(":", 1)[-1].strip()))
                _, doi, nghi = chuan_hoa(c.replace("\n", " "))
                k(doi, "%s: cách viết khác SGK: %s" % (noi(s, e), ", ".join(doi[:4])), "viet %s" % c[:40], canh=True)
                for d in nghi:
                    k(True, "%s: %s" % (noi(s, e), d), "nghi %s" % c[:40], canh=True)
    for t, so in font.items():
        k(bo_cuc.tim_font(t).thay, "máy này chưa cài font %s (dùng từ slide %s), Storyline sẽ thay bằng font khác" % (t, so), "font %s" % t, canh=True)
    k(trong_anh, "Còn %d khung ảnh chưa có ảnh: %s" % (len(trong_anh), "; ".join(trong_anh)), canh=True)
    k(ten_slide, "Tên slide còn chung chung: %s" % ", ".join(ten_slide), "ten slide", canh=True)
    k.nho.append("font: " + ", ".join(sorted(font)) if font else "không có chữ")
    return k


def gon(s):
    """Chỉ giữ chữ và số để so, vì công thức trong file bị chia thành nhiều mảnh."""
    return "".join(c for c in unicodedata.normalize("NFKC", s).lower() if c.isalnum())


def kt_ke_hoach(m, duong, phan=None):
    import json
    k, ds = Muc("Chữ khớp kế hoạch"), ds_slide(m)
    kh, dem = json.loads(Path(duong).read_text(encoding="utf-8-sig")), 0
    for i, s in enumerate(kh.get("slide", []), 1):
        so = s.get("sua_slide", s.get("so", i))
        if phan:                                       # dung_story.py biết chắc mục nào nằm ở slide nào
            sl = next((x for x in ds if x.part == phan[i - 1]), None)
        else:
            ten = [x for x in ds if s.get("ten") and x.ten == " ".join(s["ten"].split())]
            sl = ten[0] if len(ten) == 1 else next((x for x in ds if str(x.so) == str(so) or x.ten == so), None)
        if sl is None:
            k(True, "kế hoạch có slide %s nhưng file không có" % so)
            continue
        co = [gon(chu_cua(e)) for _, c in lop(m.cay(sl.part)) for e in ds_vat(c)]
        for v in s.get("doi_tuong", []):
            if v.get("kieu") in ("cong_thuc", "khung_anh", "anh"):
                continue
            t = v.get("text") or [c for h in v.get("hang", []) for c in h]
            for c in t if isinstance(t, list) else t.split("\n"):
                c = gon(re.sub(r"<br\s*/?>|\*\*|\$|(vec|bar|hat|cung)(?=\{)", " ", c or ""))
                dem += bool(c)
                k(c and not any(c in x for x in co), "slide %s không còn dòng '%s'" % (so, (v.get("text") if isinstance(v.get("text"), str) else c)[:60]), canh=True)
    k.nho.append("%d dòng" % dem)
    return k


# ================================================================ chạy
def kiem_tra(tep, goc=None, ke_hoach=None, day_du=False, phan=None):
    """In kết quả, trả về 1 nếu còn LỖI. Lỗi file gốc đã có sẵn thì in riêng, không tính vào mã trả về."""
    tep, muc, san, cu_loi = Path(tep), [], 0, []
    with Goi(tep) as m, (Goi(goc) if goc and Path(goc).resolve() != tep.resolve() else contextlib.nullcontext()) as g:
        for ham in (kt_goi, kt_lien_ket, kt_dang_ky, kt_vat, kt_media, kt_nut, kt_loi_giang, kt_moc, kt_chu):
            k = ham(m, g)
            if g and ham not in (kt_goi, kt_lien_ket, kt_dang_ky, kt_media):
                cu = ham(g, None)
                cu = {x for x, _ in cu.loi + cu.canh}
                cu_loi += ["%s: %s" % (k.ten, c) for c in dict.fromkeys(c for x, c in k.loi if x in cu)]
                san += len({c for x, c in k.canh if x in cu})
                k.loi, k.canh = [x for x in k.loi if x[0] not in cu], [x for x in k.canh if x[0] not in cu]
            muc.append(k)
        if ke_hoach:
            muc.append(kt_ke_hoach(m, ke_hoach, phan))
    k, sai = Muc("Mở gói bằng .NET"), mo_bang_net(tep)
    k(sai, ".NET không mở được: %s" % sai)
    if sai is False:
        k.khong.append("máy này không có PowerShell và .NET để thử")
    muc.append(k)
    dat = [k for k in muc if not (k.loi or k.canh or k.khong)]
    if dat:
        print("ĐẠT       " + "; ".join(k.ten + (" (%s)" % ", ".join(k.nho) if k.nho else "") for k in dat))
    for muc_do, lay in (("LỖI", "loi"), ("CẢNH BÁO", "canh")):
        for k in muc:
            ds = list(dict.fromkeys(c for _, c in getattr(k, lay)))
            for c in ds if day_du else ds[:12]:
                print("%-9s %s: %s" % (muc_do, k.ten, c))
            if len(ds) > 12 and not day_du:
                print("%-9s %s: ... và %d chỗ nữa (xem hết bằng --day-du)" % (muc_do, k.ten, len(ds) - 12))
    for c in cu_loi if day_du else cu_loi[:12]:
        print("LỖI CŨ    " + c)
    if len(cu_loi) > 12 and not day_du:
        print("LỖI CŨ    ... và %d chỗ nữa (xem hết bằng --day-du)" % (len(cu_loi) - 12))
    for k in muc:
        for c in k.khong:
            print("KHÔNG KIỂM ĐƯỢC  %s: %s" % (k.ten, c))
        if k.nho and k not in dat:
            print("Ghi chú   %s: %s" % (k.ten, "; ".join(k.nho)))
    loi, canh = sum(len({c for _, c in k.loi}) for k in muc), sum(len({c for _, c in k.canh}) for k in muc)
    print("%s: %d LỖI, %d CẢNH BÁO%s." % (tep.name, loi, canh, "".join([", %d LỖI CŨ có sẵn trong file gốc" % len(cu_loi) if cu_loi else "", ", %d cảnh báo cũ không in (chạy không có --goc để xem)" % san if san else ""])))
    if cu_loi:
        print("LỖI CŨ không do lần sửa này nhưng vẫn nằm trong bài: báo người dùng, hỏi có sửa luôn không.")
    if not loi:
        print("Bước cuối phải làm trong Storyline: mở file, Preview, nghe và nhìn từng slide.")
    return 1 if loi else 0


def main():
    ap = argparse.ArgumentParser(description="Soát file .story, chỉ đọc")
    ap.add_argument("story")
    ap.add_argument("--goc", help="template hoặc bản trước khi sửa")
    ap.add_argument("--ke-hoach", help="ke_hoach.json đã dùng để dựng")
    ap.add_argument("--day-du", action="store_true", help="in hết, không rút gọn")
    a = ap.parse_args()
    return kiem_tra(a.story, a.goc, a.ke_hoach, a.day_du)


if __name__ == "__main__":
    chay(main)
