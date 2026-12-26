#!/usr/bin/env python3
"""Vẽ slide thẳng từ file .story ra ảnh PNG, để xem kết quả mà chưa cần mở Storyline.

    python ve_story.py bai.story --ra xem_truoc                 mọi slide, kèm ảnh ghép tong_quan.png
    python ve_story.py bai.story --ra xem_truoc --slide 5,7      chỉ vài slide
    python ve_story.py bai.story --ra xem_truoc --slide 5 --luc 12.5    slide 5 ở giây 12,5

Ảnh gần đúng: vị trí, chữ, ngắt dòng và thứ tự lớp đáng tin; hiệu ứng, đổ bóng, hình vẽ tự do thì không.
"""
import argparse
import base64
import copy
import io
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:
    getattr(sys.stderr, "reconfigure", lambda **k: None)(encoding="utf-8", errors="replace")
    sys.exit("Thiếu thư viện Pillow. Cài bằng: python -m pip install pillow")

import bo_cuc
from story_io import LoiStory, Goi, chay, con, ds_slide, ten_the, tim_slide
from story_vat import (can_cua, can_doc_cua, chu_de, chu_mac_dinh, do_dai, ds_doan, ds_vat, hop_cua, khoi_cua, khung_slide, kieu_manh, lop,
                       mau_the, moc, tep_media)


class Ve:
    def __init__(self, goi, S=1.0):
        self.goi, self.S, self.anh, self.khung = goi, S, {}, khung_slide(goi)

    def media(self, g):
        if g not in self.anh:
            t = tep_media(self.goi, g)
            try:
                self.anh[g] = Image.open(io.BytesIO(self.goi.doc(t))).convert("RGBA") if t else None
            except OSError:
                self.anh[g] = None
        return self.anh[g]

    def dan_anh(self, im, a, o, rot=0):
        S = self.S
        w, h = max(1, round((o[2] - o[0]) * S)), max(1, round((o[3] - o[1]) * S))
        a = a.resize((w, h), Image.LANCZOS)
        x, y = round(o[0] * S), round(o[1] * S)
        if rot > 0:
            b = a.rotate(-rot, expand=True, resample=Image.BICUBIC)
            x, y, a = x - (b.width - w) // 2, y - (b.height - h) // 2, b
        im.alpha_composite(a.crop((max(0, -x), max(0, -y), a.width, a.height)), (max(0, x), max(0, y))) if x < im.width and y < im.height and x + a.width > 0 and y + a.height > 0 else None

    def nen(self, im, goc, cd):
        """Tô nền slide, layout hoặc master. Trả về True nếu phần này có nền riêng."""
        b = con(goc, "bg")
        if b is None:
            return False
        if con(b, "picFill") is not None:
            a = self.media(con(b, "picFill").get("assetG"))
            if a:
                self.dan_anh(im, a, (0, 0) + self.khung)
                return True
            return False                             # chưa chọn ảnh: để nền của layout hiện ra
        s = con(b, "solidFill")
        if s is not None and mau_the(con(s, "clr"), cd):
            im.alpha_composite(Image.new("RGBA", im.size, mau_the(con(s, "clr"), cd)))
            return True
        return False

    def hinh(self, im, e, cd):
        """Nền và viền của một hình."""
        S, o, b = self.S, hop_cua(e), con(e, "bG")
        the = ten_the(e)
        if b is None:
            return
        f, l, ls = con(b, "solidFill"), con(b, "solidLine"), con(b, "lineStyle")
        g = con(b, "gradFill")
        to = mau_the(con(f, "clr"), cd) if f is not None else None
        if g is not None and to is None:
            m = [x for x in (mau_the(con(s, "clr"), cd) for s in g.iter() if ten_the(s) == "stop") if x]
            to = m[len(m) // 2] if m else None
        vien = mau_the(con(l, "clr"), cd) if l is not None else None
        if l is not None and vien is None:
            vien = (0, 0, 0, 255)
        day = max(1, round(float(ls.get("w") or 1) * S)) if ls is not None and vien else 0
        if the == "btn" and to is None:
            to, vien, day = (230, 230, 230, 255), (120, 120, 120, 255), 1
        if to is None and not vien:
            return
        lop_ve = Image.new("RGBA", im.size)
        d = ImageDraw.Draw(lop_ve)
        k = [o[0] * S, o[1] * S, o[2] * S, o[3] * S]
        w, h = k[2] - k[0], k[3] - k[1]
        ph = con(e, "prstGeom")
        ph = next((x for x in ph if isinstance(x.tag, str)), None) if ph is not None else None
        if the in ("line", "arrow", "linePath"):
            d.line(k, fill=vien or to, width=max(1, day))
            if the == "arrow":
                d.polygon([(k[2], k[3]), (k[2] - 9 * S, k[3] - 5 * S), (k[2] - 9 * S, k[3] + 5 * S)], fill=vien or to)
        elif w > 0 and h > 0:
            if the == "oval":
                d.ellipse(k, fill=to, outline=vien, width=day)
            elif the == "pentagonArrow":
                cx = float(ph.get("cx") or 0.25) if ph is not None else 0.25
                m = max(k[0], k[2] - cx * h)
                d.polygon([(k[0], k[1]), (m, k[1]), (k[2], k[1] + h / 2), (m, k[3]), (k[0], k[3])], fill=to, outline=vien, width=day)
            elif the in ("roundRect", "roundDiagCorner", "btn"):
                nc = con(e, "rndC")
                r = float(nc.get("rTL") if nc is not None else (ph.get("radius") or ph.get("l") or 0.1) if ph is not None else 0.1) * min(w, h)
                r = 0 if the == "btn" and "round" not in (e.get("style") or "") and "pill" not in (e.get("style") or "") else r
                d.rounded_rectangle(k, radius=min(r, min(w, h) / 2), fill=to, outline=vien, width=day)
            elif the in ("freeForm", "shapePath", "importedVector"):
                d.rounded_rectangle(k, radius=3 * S, outline=vien or to, width=max(1, day))
            else:
                d.rectangle(k, fill=to, outline=vien, width=day)
        im.alpha_composite(lop_ve)

    def dan_chu(self, e, cd, an_doan=()):
        """Ngắt dòng chữ trong một vật: {"o": vùng chữ, "dong": [(mảnh, cao, căn, hiện, giãn)], "cao", "qua", "doc"}, hoặc None nếu không có chữ."""
        khoi = khoi_cua(e)
        if not any(m["chu"].strip() for k in khoi for m in k["manh"]):
            return None
        o, bo, he_so = hop_cua(e), con(e, "bounds"), 540 / self.khung[1]
        mac = chu_mac_dinh(self.goi, e, cd, he_so)
        v = [float(bo.get(k) or 0) for k in "ltrb"] if bo is not None else [0] * 4
        if v[2] <= v[0] or v[3] <= v[1]:
            v = [10, 5, o[2] - o[0] - 10, o[3] - o[1] - 5]
        o = (o[0] + v[0], o[1] + v[1], o[0] + v[2], o[1] + v[3])
        dong, vi, qua = [], 0, 0
        for k in khoi:
            can = can_cua(e, k["kieu"], mac)
            doan = [(m["chu"].replace("\n", "\v"), kieu_manh(m["kieu"], mac, cd, he_so)) for m in k["manh"]]
            gian = float(k["kieu"].get("LineSpacing") or 20) / 20
            hien = vi not in an_doan
            vi += len("".join(m["chu"] for m in k["manh"])) + 1
            for nua in bo_cuc._cat_dong(doan):
                rong = o[2] - o[0] if e.get("wrap") != "false" else 9e9
                cac, w = bo_cuc.ngat_dong(nua, rong)
                qua = max(qua, w - rong)
                for x in cac:
                    dong.append((x, bo_cuc.cao_mot_dong(x, doan[-1][1] if doan else mac) * gian, can, hien, gian))
        return {"o": o, "dong": dong, "cao": sum(x[1] for x in dong), "qua": qua, "doc": can_doc_cua(e, mac)}

    def chu(self, im, e, cd, an_doan=()):
        kq = self.dan_chu(e, cd, an_doan)
        if not kq:
            return
        S, o, tong = self.S, kq["o"], kq["cao"]
        y = {"tren": o[1], "giua": (o[1] + o[3] - tong) / 2, "duoi": o[3] - tong}[kq["doc"]]
        d = ImageDraw.Draw(im)
        for ds, cd_, can, hien, gian in kq["dong"]:
            w = sum(bo_cuc._f(k).rong(s, bo_cuc._co(k)) for s, k in ds)
            x = {"trai": o[0], "giua": (o[0] + o[2] - w) / 2, "phai": o[2] - w}[can]
            for s, k in ds if hien else []:
                f = bo_cuc._f(k)
                goc = (y + (cd_ * 0.8 if gian > 1 else cd_ / 2 + f.tam * k["pt"] * bo_cuc.PX) + bo_cuc._nhac(k)) * S
                for c, g in bo_cuc.tach_muon(s, f):
                    viet(im, d, (x * S, goc), c, g, bo_cuc._co(k) * bo_cuc.PX * S, k["mau"])
                    x += g.rong(c, bo_cuc._co(k))
            y += cd_

    def vat(self, im, ds, cd, luc, cha=""):
        """Vẽ các vật cùng cấp theo thứ tự lớp; nhóm thì vẽ tiếp các vật con."""
        for e in sorted((e for e in ds if (e.get("parentG") or "") == cha), key=lambda e: int(e.get("zOrder") or 0)):
            the = ten_the(e)
            if the == "group":
                self.vat(im, ds, cd, luc, e.get("g"))
                continue
            if the in ("sound", "ph", "btnPh") or (e.get("initState") or "").lower() == "hidden":
                continue
            an = ()
            if luc is not None:
                p = ds_doan(e)
                if p:
                    an = {int(x.get("start") or 0) for x in p if not _hien(x, luc)}
                    if len(an) == len(p):
                        continue
                elif not _hien(e, luc):
                    continue
            if the == "pic":
                a, cat = self.media(e.get("assetG")), con(con(e, "crop"), "rect")
                if a and cat is not None:              # vùng giữ lại sau khi cắt, tính theo điểm ảnh gốc
                    a = a.crop(tuple(round(float(cat.get(k))) for k in "ltrb"))
                if a:
                    self.dan_anh(im, a, hop_cua(e), float(e.get("rot") or 0))
                else:
                    ImageDraw.Draw(im).rectangle([v * self.S for v in hop_cua(e)], outline="#C62828", width=2)
                continue
            if the == "btn" and con(e, "stateLst") is not None and len(con(e, "stateLst")):
                tt = {s.get("name"): s for s in con(e, "stateLst")}      # nút vẽ theo hình của trạng thái Normal
                for x in ds_vat(tt.get(e.get("initState") or "Normal", con(e, "stateLst")[0])):
                    x, o = copy.deepcopy(x), hop_cua(e)
                    for a, b in zip("ltrb", (o[0], o[1], o[0], o[1])):
                        con(x, "loc").set(a, str(float(con(x, "loc").get(a)) + b))
                    self.hinh(im, x, cd)
                    self.chu(im, x, cd)
                continue
            if the == "video":
                ImageDraw.Draw(im).rectangle([v * self.S for v in hop_cua(e)], fill="#333333")
                continue
            self.hinh(im, e, cd)
            self.chu(im, e, cd, an)

    def slide(self, part, luc=None, ten_lop="", danh_dau=()):
        """Ảnh một slide. luc: mili giây, None là hiện hết mọi vật. danh_dau: các ô cần khoanh đỏ."""
        goc = self.goi.cay(part)
        cd = chu_de(self.goi, goc)
        im = Image.new("RGBA", (round(self.khung[0] * self.S), round(self.khung[1] * self.S)), "white")
        lay, mas = (self.goi.cay(cd[k]) if cd[k] and self.goi.co(cd[k]) else None for k in ("layout", "master"))
        rieng = con(goc, "bg") is not None and any(con(con(goc, "bg"), x) is not None for x in ("picFill", "solidFill"))
        if not rieng:
            if not (lay is not None and self.nen(im, lay, cd)) and mas is not None:
                self.nen(im, mas, cd)
        self.nen(im, goc, cd)
        if lay is not None:
            self.vat(im, ds_vat(lay), cd, None)
        for ten, chua in lop(goc):
            if ten in ("", ten_lop):
                self.vat(im, ds_vat(chua), cd, luc if ten == "" else None)
        d = ImageDraw.Draw(im)
        for o in danh_dau:
            d.rectangle([v * self.S for v in o], outline="#E53935", width=max(2, round(3 * self.S)))
        return im.convert("RGB")


def _hien(x, luc):
    b, dai, het = moc(x)
    return b <= luc and (het or luc < b + dai)


def viet(im, d, xy, s, f, px, mau):
    """Viết chữ; font không có kiểu nghiêng thì nghiêng giả 12 độ như Storyline."""
    co = max(1, round(px))
    if not f.nghieng_gia or not s.strip():
        d.text(xy, s, font=f.pil(co), fill=mau, anchor="ls")
        return
    x0, y0, x1, y1 = f.pil(co).getbbox(s, anchor="ls")
    le = co
    w, h = int(x1 - min(0, x0) + 2 * le), int(y1 - y0 + 2)
    m = Image.new("L", (w, h))
    ImageDraw.Draw(m).text((le, -y0 + 1), s, font=f.pil(co), fill=255, anchor="ls")
    m = m.transform(m.size, Image.AFFINE, (1, 0.21, -0.21 * (-y0 + 1), 0, 1, 0), Image.BICUBIC)
    im.paste(mau, (round(xy[0] - le), round(xy[1] + y0 - 1)), m)


def cac_luc(goc):
    """Những lúc nên chụp: ngay trước mỗi lần có vật biến mất, và lúc cuối slide."""
    het, ra = do_dai(goc), set()
    for e in ds_vat(goc):
        if ten_the(e) in ("sound", "group") or not isinstance(e.tag, str):
            continue
        b, d, giu = moc(e)
        if not giu and b + d < het - 900:
            ra.add(b + d - 1)
    gon = []
    for x in sorted(ra):
        if not gon or x - gon[-1] > 400:
            gon.append(x)
    return gon + [max(0, het - 1)]


def thu_nho(im):
    """Ảnh thu nhỏ 300 px như Storyline lưu: (PNG base64 cho summary.xml, JPG cho story/media)."""
    a, png, jpg = im.convert("RGB").resize((300, round(300 * im.height / im.width)), Image.LANCZOS), io.BytesIO(), io.BytesIO()
    a.save(png, "PNG")
    a.save(jpg, "JPEG", quality=88)
    return base64.b64encode(png.getvalue()).decode(), jpg.getvalue()


def ghep(ds, file, cot=3, w=540):
    """Ghép nhiều ảnh thành một tấm để xem một lượt. ds: [(nhãn, ảnh)]"""
    if not ds:
        return
    h = round(w * ds[0][1].height / ds[0][1].width)
    cot = min(cot, len(ds))
    to = Image.new("RGB", (cot * (w + 10) + 10, ((len(ds) - 1) // cot + 1) * (h + 32) + 10), "#4A4A4A")
    d, f = ImageDraw.Draw(to), bo_cuc.tim_font("Arial").pil(16)
    for i, (nhan, im) in enumerate(ds):
        x, y = 10 + i % cot * (w + 10), 10 + i // cot * (h + 32)
        d.text((x, y), nhan[:64], fill="white", font=f)
        to.paste(im.resize((w, h), Image.LANCZOS), (x, y + 22))
    to.save(file)


def ve_bai(goi, ra, chon=None, luc=None, S=1.0, danh_dau=None):
    """Vẽ các slide vào thư mục ra. chon: danh sách Slide; danh_dau: {part: [ô]}. Trả về đường dẫn ảnh ghép."""
    ra = Path(ra)
    ra.mkdir(parents=True, exist_ok=True)
    kho = ra / "_anh.txt"                              # ảnh của lần vẽ trước thì bỏ, kẻo xem nhầm ảnh cũ
    for x in kho.read_text(encoding="utf-8").split("\n") if kho.is_file() else []:
        if x and (ra / x).is_file():
            (ra / x).unlink()
    v, ds, ten_anh = Ve(goi, S), [], ["tong_quan.png"]
    for s in chon or ds_slide(goi):
        goc = goi.cay(s.part)
        cac = [luc] if luc is not None else cac_luc(goc)
        for i, t in enumerate(cac, 1):
            cuoi = i == len(cac)
            im = v.slide(s.part, t, danh_dau=(danh_dau or {}).get(s.part, ()) if cuoi else ())
            ten = "slide%02d%s" % (s.so or 0, "" if cuoi else "_luot%d" % i)
            im.save(ra / (ten + ".png"))
            ten_anh.append(ten + ".png")
            ds.append(("%s. %s%s" % (s.so, s.ten or s.file, "" if len(cac) == 1 else "  (%.1f giây)" % (t / 1000)), im))
        for ten, chua in lop(goc)[1:]:
            if all(ten_the(e) == "sound" for e in ds_vat(chua)):
                continue
            im = v.slide(s.part, None, ten_lop=ten)
            ten_anh.append("slide%02d_lop_%s.png" % (s.so or 0, "".join(c if c.isalnum() else "_" for c in ten)))
            im.save(ra / ten_anh[-1])
            ds.append(("%s. lớp %s" % (s.so, ten), im))
    ghep(ds, ra / "tong_quan.png")
    kho.write_text("\n".join(ten_anh), encoding="utf-8")
    return ra / "tong_quan.png"


def main():
    ap = argparse.ArgumentParser(description="Vẽ slide trong file .story ra ảnh PNG")
    ap.add_argument("story")
    ap.add_argument("--ra", default="xem_truoc", help="thư mục ghi ảnh")
    ap.add_argument("--slide", help="số thứ tự hoặc tên slide, cách nhau dấu phẩy; bỏ trống là tất cả")
    ap.add_argument("--luc", type=float, help="vẽ ở giây thứ mấy; bỏ trống là lúc cuối slide")
    ap.add_argument("--phong", type=float, default=1.0, help="tỉ lệ phóng ảnh, ví dụ 1.5")
    a = ap.parse_args()
    with Goi(a.story) as goi:
        tat = ds_slide(goi)
        chon = [tim_slide(tat, x) for x in a.slide.split(",")] if a.slide else tat
        f = ve_bai(goi, a.ra, chon, None if a.luc is None else a.luc * 1000, a.phong)
        thay = sorted({t.ten + " (đo tạm bằng %s)" % t.thay for t in bo_cuc._font_da_dung if t.thay})
    if thay:
        print("Máy chưa cài font: " + ", ".join(thay) + ". Ảnh vẽ bằng font thay thế nên ngắt dòng có thể lệch.")
    print("Đã vẽ %d slide. Ảnh ghép: %s" % (len(chon), f))
    return 0


if __name__ == "__main__":
    chay(main)
