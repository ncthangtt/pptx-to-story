#!/usr/bin/env python3
"""Dựng bài .story từ ke_hoach.json: nhân bản slide của template, thay chữ, thêm khung, công thức, ảnh, lời giảng, nối nút.

    python dung_story.py ke_hoach.json --chi-kiem-tra        kiểm tra và vẽ ảnh xem trước, không ghi file .story
    python dung_story.py ke_hoach.json --ra Bai1.story        như trên, rồi ghi file mới nếu không còn LỖI

Template chỉ được đọc. Ảnh xem trước nằm trong xem_truoc/ cạnh ke_hoach.json; vật có LỖI bị khoanh đỏ.
Cú pháp ke_hoach.json: references/ke-hoach.md. Mẫu chạy được: assets/bai_mau/ke_hoach.json.
"""
import argparse
import copy
import difflib
import json
import re
from pathlib import Path

from bo_cuc import BaoCao, _font_da_dung, bang_font_cua, dan_chu, danh_so, dan_slide, kiem_tra_slide, noi_moc
from doc_story import la_cau_hoi, la_nen
from story_io import LoiStory, Goi, chay, con, doi_guid, dong_bo_summary, ds_slide, etree, guid_moi, ma_ngan, nhan_ban, sap_xep, ten_the, tim_slide, xoa_slide
from story_vat import (chu_cua, chu_de, con_cua, dat_chu, dat_do_dai, dat_ghi_chu, dat_hieu_ung, dat_khung, dat_moc, dat_moc_doan, dat_nhay,
                       dat_tieu_de_player, dich_nhay,
                       do_dai, do_mp3, doc_phu_de, doi_anh, don_media, ds_doan, ds_trigger, ds_vat, gan_media, giu_den_het, hop_cua, huong_nut, khung_slide, kieu_chu,
                       loi_giang, media_dang_dung, moc, ban_ghi_media, tao_anh, tao_chu, tao_hop, tao_nhom, so_doan, ten_vat, them_loi_giang, them_media, them_nhay, them_vat,
                       tieu_de_player, tim_ctx, tim_vat, xoa_vat)
from ve_story import Ve, thu_nho, ve_bai

DU_CUOI = 800             # slide dài hơn lời giảng 0,8 giây để người học kịp nhìn ý cuối
SO_THUC = {"l", "t", "r", "b", "cx", "cy", "pt", "cach", "dem", "gian", "day_vien", "bo_goc", "cao_hang", "le_ngang", "le_doc", "ket_thuc", "thoi_luong", "audio_ms"}
TRUONG = {
    "kế hoạch": {"template", "audio", "font", "hieu_ung", "vung", "can_giua", "du_cuoi", "phu_de", "am_luong", "giu_slide_khac", "slide", "khung", "mon", "chuong",
                 "bai", "ghi_chu", "tieu_de"},
    "slide": {"so", "ten", "sau", "slide_mau", "sua_slide", "audio", "audio_ms", "phu_de", "tu", "loi_thoai", "ghi_chu", "xoa", "cho_de", "nut", "vung", "thoi_luong",
              "doi_tuong", "pptx", "loai", "mascot"},
    "vật": {"id", "ten", "kieu", "text", "vai", "l", "t", "r", "b", "cx", "cy", "pt", "duoi", "cach", "trong", "quanh", "dem", "can", "can_doc", "gian", "mau", "font",
            "thay", "cua", "bat_dau", "ket_thuc", "cau_moc", "theo", "het_khi", "nhom", "hieu_ung", "nen", "vien", "day_vien", "bo_goc", "file", "hang", "cot", "dong_dau",
            "nen_dau", "mau_dau", "cao_hang", "le_ngang", "le_doc", "the", "do_khop", "ghi_chu"},
}


# ================================================================ đọc kế hoạch
def doc_ke_hoach(p, bc):
    p = Path(p)
    if not p.is_file():
        raise LoiStory("Không thấy %s" % p)
    try:
        kh = json.loads(p.read_text(encoding="utf-8-sig"))
    except ValueError as e:
        raise LoiStory("%s sai cú pháp JSON: %s" % (p.name, e))
    if not isinstance(kh, dict) or not isinstance(kh.get("slide"), list) or not kh["slide"]:
        raise LoiStory("%s phải có danh sách 'slide'" % p.name)

    def soi(d, loai, so, ten):
        for k in d:
            if k not in TRUONG[loai] and not k.startswith("_"):
                gan = difflib.get_close_matches(k, TRUONG[loai], 1, 0.6)
                bc.them("CẢNH BÁO", so, ten, "Trường '%s' của %s không có tác dụng%s" % (k, loai, ", ý là '%s'?" % gan[0] if gan else ""))
        for k in SO_THUC & set(d):
            if isinstance(d[k], str):
                try:
                    d[k] = float(d[k].replace(",", "."))
                except ValueError:
                    bc.them("LỖI", so, ten, "%s phải là số, đang là '%s'" % (k, d.pop(k)))
    soi(kh, "kế hoạch", "-", None)
    khung = kh.get("khung") or {}                      # cách viết của bản cũ
    v = kh.setdefault("vung", {})
    for cu, moi in (("dinh_noi_dung", "t"), ("day_noi_dung", "b")):
        if khung.get(cu) is not None:
            v.setdefault(moi, khung[cu])
    danh_so(kh)
    for s in kh["slide"]:
        soi(s, "slide", s["so"], None)
        for x in s.setdefault("doi_tuong", []):
            soi(x, "vật", s["so"], x.get("id"))
            if x.pop("san_co", None) and not x.get("thay"):
                bc.them("LỖI", s["so"], x.get("id"), "san_co: khai thêm thay là số # hoặc tên của khung có sẵn (xem doc_story.py)")
    return kh, p.resolve().parent


# ================================================================ dựng
class Dung:
    def __init__(self, kh, goc, goi, bc, giu_khac=False):
        self.kh, self.goc, self.goi, self.bc = kh, goc, goi, bc
        self.khung = khung_slide(goi)
        self.he_so = 540 / self.khung[1]
        self.giu_khac = giu_khac or bool(kh.get("giu_slide_khac")) or any(s.get("sua_slide") is not None for s in kh["slide"])
        self.ds_goc = ds_slide(goi)
        self.so_goc = {x.part: x.so for x in self.ds_goc}
        self.ket = []
        k = kh.get("khung") or {}
        if k.get("rong") and (abs(k["rong"] - self.khung[0]) > 1 or abs(k.get("cao", self.khung[1]) - self.khung[1]) > 1):
            bc.them("LỖI", "-", None, "Kế hoạch ghi khung %g x %g nhưng template là %g x %g. Toạ độ phải theo template" % (k["rong"], k.get("cao", 0), *self.khung))

    def loi(self, s, ten, noi):
        self.bc.them("LỖI", s["so"], ten, noi)

    def nhac(self, s, ten, noi):
        self.bc.them("CẢNH BÁO", s["so"], ten, noi)

    # ---- slide nào lấy từ đâu
    def chon_slide(self):
        """Nhân bản hết trước khi sửa, để bản sao luôn chép từ slide mẫu còn nguyên."""
        ds, dung = self.kh["slide"], {}
        for s in ds:
            k = s.get("sua_slide", s.get("slide_mau"))
            if k is None or s.get("sua_slide") is not None and s.get("slide_mau") is not None:
                raise LoiStory("slide %s: khai đúng một trong hai trường slide_mau (nhân bản từ slide mẫu) hoặc sua_slide (sửa thẳng slide có sẵn)" % s["so"])
            s["_nguon"] = tim_slide(self.ds_goc, k)
            s["_so_mau"] = s["_nguon"].so
            if s.get("sua_slide") is not None:
                if s["_nguon"].part in dung:
                    raise LoiStory("Hai mục trong kế hoạch cùng sửa slide %s" % k)
                dung[s["_nguon"].part] = s
                s["_sl"] = s["_nguon"]
        for s in ds:                                   # lần dùng đầu lấy luôn slide gốc, để mục lục và menu vẫn trỏ đúng
            if "_sl" not in s and not self.giu_khac and s["_nguon"].part not in dung:
                dung[s["_nguon"].part] = s
                s["_sl"] = s["_nguon"]
        truoc = None
        for s in ds:
            if "_sl" not in s:
                sau = tim_slide(self.ds_goc, s["sau"]) if s.get("sau") is not None else truoc or ds_slide(self.goi)[-1]
                s["_sl"] = nhan_ban(self.goi, s["_nguon"], sau)
            truoc = s["_sl"]

    # ---- một slide
    def slide(self, s):
        goi, part = self.goi, s["_sl"].part
        goc = goi.sua(part)
        cd, sua = chu_de(goi, goc), s.get("sua_slide") is not None
        hoi, vat = la_cau_hoi(goc), s["doi_tuong"]

        def lay(k, ten):
            e, sai = tim_vat(goc, k)
            if sai:
                self.loi(s, ten, sai)
            return e
        for i, v in enumerate(vat, 1):
            v.setdefault("id", "s%s_%d" % (s["so"], i))
        xoa = [e for e in (lay(k, "xoa") for k in s.get("xoa") or []) if e is not None]
        if hoi and any(ten_the(e) != "sound" for e in xoa):
            self.loi(s, "xoa", "Slide câu hỏi chấm điểm: vật bị xoá có thể thuộc phần câu hỏi, phần chấm điểm vẫn còn trỏ tới nó. Bỏ khỏi xoa rồi xoá tay trong Storyline")
        goc_vat = {}
        for v in vat:
            k = v.get("thay", v.get("cua"))
            if k is not None:
                goc_vat[id(v)] = lay(k, v["id"])
            elif v.get("kieu") in ("co_san", "ban_sao"):
                self.loi(s, v["id"], "Kiểu %s cần khai %s: số # hoặc tên của vật trên template" % (v["kieu"], "cua" if v["kieu"] == "ban_sao" else "thay"))
        nut = [(k, lay(k, "nut"), d) for k, d in (s.get("nut") or {}).items() if k not in {v["id"] for v in vat}]
        cho_de = {e for e in (lay(k, "cho_de") for k in s.get("cho_de") or []) if e is not None}

        def ca_cum(e):
            return [e] + con_cua(goc, e)
        dung_toi = {x for v in vat if goc_vat.get(id(v)) is not None and v.get("kieu") != "ban_sao" for x in ca_cum(goc_vat[id(v)])}
        bi_xoa = {x for e in xoa for x in ca_cum(e)}

        # kiểu chữ của vật template mà kế hoạch trỏ tới
        kho = {}

        def kieu(v):
            e = goc_vat.get(id(v))
            if e is None:
                return None
            if id(v) not in kho:
                if ten_the(e) == "group":
                    ds = thu_tu_doc([x for x in con_cua(goc, e) if ten_the(x) != "group" and chu_cua(x).strip()])
                    kho[id(v)] = {"o": hop_cua(e), "nhom": True, "chu_ds": [dict(self.kieu_cu(goc, x, cd), cu=chu_cua(x), _e=x) for x in ds]}
                else:
                    d = self.kieu_cu(goc, e, cd)
                    kho[id(v)] = dict(d, chu_ds=[dict(d, cu=chu_cua(e), _e=e)] if con(e, "plain") is not None else [])
            if hoi and v.get("text") is not None:
                self.loi(s, v["id"], "Slide câu hỏi chấm điểm: chữ của câu hỏi và đáp án phải sửa trong Storyline (Form View), nếu sửa ở đây thì phần chấm điểm vẫn là chữ cũ")
            return kho[id(v)]

        # lời giảng và độ dài
        am = self.am_thanh(s, goc)
        noi_moc(s)
        for v in vat:
            if v.get("cau_moc") and v.get("bat_dau") is None:
                self.loi(s, v["id"], "cau_moc chưa đổi thành giây. Chạy moc_audio.py trước, hoặc khai bat_dau")
        moc_kh = [x for v in vat for x in (v["bat_dau"] if isinstance(v.get("bat_dau"), list) else [v.get("bat_dau")]) if x is not None]
        cuoi, co_video, cu_dai = max(moc_kh, default=0), any(ten_the(e) == "video" for e in ds_vat(goc)), do_dai(goc)
        if am:
            dai = s["audio_ms"] + self.kh.get("du_cuoi", DU_CUOI)
        elif s.get("thoi_luong"):
            dai = s["thoi_luong"]
        elif sua or s.get("_am_cu") or co_video or not s.get("_co_am"):
            dai = max(cu_dai, cuoi + 3000 if cuoi else 0)
        else:                                          # lời giảng cũ đã bỏ: độ dài cũ không còn nghĩa
            dai = max(5000, cuoi + 3000 if cuoi else 0)
        if cuoi and cuoi > dai - 500:
            self.loi(s, None, "Có vật hiện ở %d ms, quá sát hoặc sau lúc slide kết thúc (%d ms)" % (cuoi, dai))

        if abs(dai - cu_dai) > 1:
            giu_den_het(goc)

        # vật của template còn lại: đặt lại mốc của bài cũ, ghi nhận chỗ chiếm
        can, chu_cu = [], []
        for i, e in enumerate(ds_vat(goc)):
            if e in bi_xoa or e in dung_toi or ten_the(e) in ("sound", "ph", "btnPh"):
                continue
            ten = "#%d %s" % (i, ten_vat(e))
            if not sua and not s.get("_am_cu") and ten_the(e) not in ("video", "group"):
                b = min([moc(x)[0] for x in ds_doan(e)] or [moc(e)[0]])
                if b > 1000 and cu_dai - b <= 3000:    # template cho hiện lúc hết lời giảng, ví dụ nút Bắt đầu
                    self.dat_gio(goc, e, max(0, dai - cu_dai + b), None, dai)
                elif b > min(5000, 0.4 * dai):
                    self.dat_gio(goc, e, 0, None, dai)
                    self.nhac(s, ten, "Template để vật này hiện ở giây %.1f theo bài cũ, đã đưa về giây 0. Cần khác thì khai kiểu co_san kèm mốc" % (b / 1000))
            if not sua and chu_cua(e).strip():
                chu_cu.append(re.sub(r"\s+", " ", chu_cua(e)).strip())
            o = hop_cua(e)
            if e.get("parentG") or e in cho_de or la_nen(e, self.khung) or (e.get("initState") or "").lower() == "hidden" or o[2] - o[0] < 1 or o[3] - o[1] < 1:
                continue
            if o[2] <= 0 or o[3] <= 0 or o[0] >= self.khung[0] or o[1] >= self.khung[1] or ten_the(e) == "textBox" and not chu_cua(e).strip():
                continue
            ds = [x for x in ca_cum(e) if ten_the(x) != "group"]
            can.append((ten, o, min(moc(x)[0] for x in ds) if ds else 0, max(10 ** 9 if moc(x)[2] else sum(moc(x)[:2]) for x in ds) if ds else 10 ** 9))
        for e in ds_vat(goi.cay(cd["layout"])) if cd["layout"] else []:
            if ten_the(e) not in ("ph", "btnPh", "sound") and not la_nen(e, self.khung) and not e.get("parentG"):
                can.append(("(layout) " + ten_vat(e), hop_cua(e), 0, 10 ** 9))
        s["_chu_cu"] = chu_cu

        # dàn trang và kiểm tra
        bang = self.bang_font(cd)
        xong = dan_slide(self.kh, s, bang, self.bc, self.goc, kieu, self.khung)
        for v in vat:
            if goc_vat.get(id(v)) is not None and v.get("thay"):
                v["_khung_goc"] = hop_cua(goc_vat[id(v)])
        kiem_tra_slide(self.kh, s, xong, self.bc, can, self.khung)

        # ghi vào slide
        for e in xoa:
            xoa_vat(goc, e)
        if am:
            self.gan_am(s, goc, part, am)
        thu_tu = list(xong)
        for cap in [x for x in xong if x[0]["kieu"] == "hop" and x[0].get("quanh")]:     # hộp bao quanh phải nằm dưới các vật bên trong
            thu_tu.remove(cap)
            thu_tu.insert(min(i for i, (v, _) in enumerate(thu_tu) if v["id"] in cap[0]["quanh"]), cap)
        s["_vat"] = {}
        for v, manh in thu_tu:
            s["_vat"][v["id"]] = self.dat_vat(s, goc, part, v, manh, goc_vat.get(id(v)), kho.get(id(v)), dai)
        for ten in dat_do_dai(goc, dai):
            self.nhac(s, ten, "Hiện sau khi slide đã hết (%.1f giây) nên sẽ không bao giờ thấy" % (dai / 1000))
        for k, d in (s.get("nut") or {}).items():
            e = s["_vat"].get(k) if k in s["_vat"] else next((e for k2, e, _ in nut if k2 == k), None)
            if e is not None:
                s.setdefault("_nut", []).append((k, e, d))
        # tiêu đề, ghi chú
        ten = s.get("ten") or next((re.sub(r"\*\*|\$|<br\s*/?>", "", v["text"] if isinstance(v["text"], str) else " ".join(x for x in v["text"] if x)).replace("\n", " ")
                                    for v in vat if v.get("vai") == "dau_muc" and v.get("text")), None)
        if ten:
            goc.set("name", ten.strip())
        n = s.get("ghi_chu", s.get("loi_thoai"))
        if n:
            dat_ghi_chu(goc, "\n".join(n) if isinstance(n, list) else n)
        self.ket.append((s, dai, len(xong)))

    def bang_font(self, cd):
        """Vai nào kế hoạch không khai font thì theo font chủ đề của template."""
        kh = {k: dict(v) for k, v in (self.kh.get("font") or {}).items()}
        for vai, t in (("dau_muc", cd["major"]), ("noi_dung", cd["minor"]), ("chu_thich", cd["minor"])):
            kh.setdefault(vai, {}).setdefault("ten", t)
        return bang_font_cua({"font": kh})

    # ---- âm thanh
    def am_thanh(self, s, goc):
        """Kiểm file lời giảng, gỡ lời giảng cũ trong bản nháp. Trả về đường dẫn MP3 hoặc None."""
        cu = [x["vat"] for x in loi_giang(self.goi, s["_sl"].part)]
        if not s.get("audio"):
            bo = [tim_vat(goc, k)[0] for k in s.get("xoa") or []]
            con_am = [e for e in cu if not any(e is x for x in bo)]
            if con_am and s.get("sua_slide") is None:
                kho = ban_ghi_media(self.goi)
                ten = ", ".join(kho[e.get("assetG").lower()][0].get("displayName") for e in con_am if (e.get("assetG") or "").lower() in kho)
                self.nhac(s, None, "Slide mẫu mang theo lời giảng cũ (%s) mà kế hoạch không có audio cho slide này. Không dùng thì thêm vào xoa: %s" % (
                    ten, ", ".join("#%d" % ds_vat(goc).index(e) for e in con_am)))
            s["_co_am"] = bool(cu)
            s["_am_cu"] = bool(con_am)
            return None
        f = next((p for p in (self.goc / (self.kh.get("audio") or "") / s["audio"], self.goc / s["audio"]) if p.is_file()), None)
        if f is None:
            self.loi(s, None, "Không thấy audio %s" % s["audio"])
            return None
        if f.suffix.lower() != ".mp3":
            self.loi(s, None, "%s: đổi sang MP3 trước, ví dụ: ffmpeg -i \"%s\" -b:a 128k \"%s.mp3\"" % (f.name, f.name, f.stem))
            return None
        try:
            ms = do_mp3(f.read_bytes())["ms"]
        except LoiStory as e:
            self.loi(s, None, "%s: %s" % (f.name, e))
            return None
        if s.get("audio_ms") and abs(s["audio_ms"] - ms) > 300:
            self.nhac(s, None, "Kế hoạch ghi audio dài %d ms nhưng %s dài %d ms: audio đã đổi sau khi lấy mốc? Chạy lại moc_audio.py" % (s["audio_ms"], f.name, ms))
        s["audio_ms"] = ms
        s["_go"] = cu
        return f

    def gan_am(self, s, goc, part, f):
        for e in s["_go"]:
            xoa_vat(goc, e)
        vtt, tu = None, None
        if self.kh.get("phu_de") is not False and s.get("phu_de") is not False:
            p = next((p for p in (self.goc / (s.get("phu_de") or "?"), f.with_suffix(".vtt"), self.goc / "phu_de" / (f.stem + ".vtt")) if p.is_file()), None)
            if p:
                vtt = p.read_text(encoding="utf-8-sig")
                if not doc_phu_de(vtt):
                    self.nhac(s, None, "%s không có câu phụ đề nào đọc được" % p.name)
                    vtt = None
            elif s.get("phu_de"):
                self.loi(s, None, "Không thấy phụ đề %s" % s["phu_de"])
            p = next((p for p in (self.goc / (s.get("tu") or "?"), self.goc / "phu_de" / (f.stem + ".json")) if p.is_file()), None)
            tu = json.loads(p.read_text(encoding="utf-8")) if p and vtt else None
        them_loi_giang(self.goi, part, f, vtt, tu, self.kh.get("am_luong", 50), self.khung)

    # ---- từng vật
    def dat_gio(self, goc, e, b, k, het):
        """Đặt mốc cho vật, mọi vật trong nhóm và mọi đoạn. b, k: mili giây; None là giữ nguyên hoặc tới hết slide."""
        for x in [e] + (con_cua(goc, e) if ten_the(e) == "group" else []):
            for y in [x] + ds_doan(x):
                if tim_ctx(y) is not None:
                    b0 = moc(y)[0] if b is None else b
                    dat_moc(y, b0, (k or het) - b0, not k)

    def hieu_ung(self, v):
        h = v.get("hieu_ung", self.kh.get("hieu_ung"))
        if h is False or isinstance(h, str) and h.lower() in ("none", "khong", "không"):
            return None
        h = dict({"loai": "fade", "ms": 500, "huong": "none"}, **(h if isinstance(h, dict) else {"loai": h} if isinstance(h, str) else {}))
        return h

    def dat_vat(self, s, goc, part, v, manh, e, kieu, het):
        khung, hu, b, k = self.khung, self.hieu_ung(v), v.get("bat_dau"), v.get("ket_thuc")
        doan, dau = b if isinstance(b, list) else None, min(b) if isinstance(b, list) and b else None if isinstance(b, list) else b
        ten, m = v.get("ten") or v["id"], manh[0]
        if e is not None and dau is None and k is None and v["kieu"] != "ban_sao" and s.get("sua_slide") is None and not s.get("_am_cu"):
            cu = min([moc(y)[0] for x in [e] + con_cua(goc, e) if ten_the(x) != "group" for y in ds_doan(x) or [x]] or [0])
            if cu > (1000 if s.get("audio") else min(5000, 0.4 * het)):        # mốc của bài cũ, không còn nghĩa với bài mới
                dau = 0
                self.nhac(s, v["id"], "Chưa có mốc hiện (template để giây %.1f theo lời giảng cũ) nên cho hiện từ giây 0" % (cu / 1000))
        if m["the"] in ("co_san", "ban_sao"):
            chu = [c["_e"] for c in kieu["chu_ds"]]
            if m["the"] == "ban_sao":
                e, chu = self.chep(goc, e, chu, ten)
            if any(abs(x - y) > 0.05 for x, y in zip(hop_cua(e), (m["l"], m["t"], m["r"], m["b"]))):
                dat_khung(goc, e, (m["l"], m["t"], m["r"], m["b"]))
            for x, c, k0 in zip(chu, m.get("chu") or [], kieu["chu_ds"]):
                if c:
                    self.thay_chu(goc, x, c, k0, v, None, het)
            if ten_the(e) == "group" and m.get("chu"):                       # khung nhóm luôn ôm vừa các vật bên trong
                o = [hop_cua(x) for x in con_cua(goc, e)]
                for x, y in zip("ltrb", (min(x[0] for x in o), min(x[1] for x in o), max(x[2] for x in o), max(x[3] for x in o))):
                    con(e, "loc").set(x, "%g" % round(y, 4))
            if doan:
                if ten_the(e) == "group":
                    self.loi(s, v["id"], "Nhóm không hiện từng đoạn được. Trỏ thay vào từng khung chữ trong nhóm, mỗi khung một mốc")
                elif self.du_doan(s, v, e, doan):
                    dat_moc_doan(e, doan, self.he_so, het, hu)
            elif dau is not None or k is not None:
                self.dat_gio(goc, e, dau, k, het)
            if "hieu_ung" in v:
                dat_hieu_ung(e, hu)
            return e
        if v["kieu"] == "chu" and e is not None:
            so = sum(1 for x in m["khoi"] if "".join(y["chu"] for y in x["manh"]).strip())
            self.thay_chu(goc, e, m, kieu, v, doan or ([dau] * so if dau is not None and ds_doan(e) else None), het)
            if not doan and (dau is not None or k is not None):
                self.dat_gio(goc, e, dau, k, het)
            if "hieu_ung" in v or doan:
                dat_hieu_ung(e, dict(hu, tung_doan=bool(doan)) if hu else None)
            return e
        if v["kieu"] == "anh" and e is not None and ten_the(e) == "pic":
            doi_anh(self.goi, part, e, m["duong"], (m["l"], m["t"], m["r"], m["b"]))
            if dau is not None or k is not None:
                self.dat_gio(goc, e, dau, k, het)
            return e
        if e is not None:                              # thay bằng vật loại khác: lấy chỗ và mốc của vật cũ rồi bỏ nó
            if dau is None:
                dau = moc(e)[0]
            xoa_vat(goc, e)
        nhom = {}
        for m in manh:
            b0 = m.get("bat_dau") if doan else dau
            b0 = b0 or 0
            tg = (b0, (k or het) - b0, not k)
            o, le = (m["l"], m["t"], m["r"], m["b"]), len(manh) == 1
            if m["the"] == "chu":
                x = tao_chu(ten if le else "", o, khung, m["khoi"], self.he_so, *tg, le=m["le"], can_doc=m["can_doc"], hu=hu, moc_doan=doan if v["kieu"] == "chu" else None, slide_ms=het)
            elif m["the"] == "anh":
                p = Path(m["duong"])
                g, _ = them_media(self.goi, p.read_bytes(), p.name)
                gan_media(self.goi, part, g)
                x = tao_anh(ten, o, khung, *tg, g, hu)
            else:
                x = tao_hop(ten if le else "", o, khung, *tg, nen=m.get("nen"), vien=m.get("vien"), do_day=m.get("day_vien") or 1, bo_goc=m.get("bo_goc") or 0, hu=hu)
            them_vat(goc, x)
            nhom.setdefault(m.get("hang", 0) if doan and v["kieu"] == "bang" else 0, []).append((x, tg))
        if len(manh) == 1:
            return x
        for i, ds in nhom.items():                     # công thức, bảng: gom lại để kéo như một vật
            x = tao_nhom(goc, ten + (" hàng %d" % (i + 1) if len(nhom) > 1 else ""), [y for y, _ in ds], khung, *ds[0][1], hu)
        return x

    def du_doan(self, s, v, e, doan):
        co = so_doan(e)
        if co != len(doan):
            self.loi(s, v["id"], "Khung chữ có %d đoạn nhưng khai %d mốc" % (co, len(doan)))
        return co == len(doan)

    def kieu_cu(self, goc, e, cd):
        """Kiểu chữ của khung template, kèm _cao: chiều cao khối chữ cũ khi nó vừa kín khung và khung nằm gọn trên một tấm thẻ."""
        d, o = kieu_chu(self.goi, e, cd, self.he_so), hop_cua(e)
        cao = o[3] - o[1]
        if d["can_doc"] != "tren" or not chu_cua(e).strip():
            return d
        the = any(x is not e and ten_the(x) not in ("sound", "group", "textBox") and hop_cua(x)[3] - hop_cua(x)[1] < 1.6 * cao
                  and min(hop_cua(x)[2], o[2]) - max(hop_cua(x)[0], o[0]) > 0.8 * (o[2] - o[0]) and min(hop_cua(x)[3], o[3]) - max(hop_cua(x)[1], o[1]) > 0.7 * cao for x in ds_vat(goc))
        if the:
            kq = dan_chu(re.sub(r"[$*]", "", chu_cua(e)), "_v", dict(self.bang_font(cd), _v=d["font"]), o[2] - o[0] - 2 * d["le"][0], None, d["can"], d["gian"])
            if abs(kq["cao"] + 2 * d["le"][1] - cao) <= max(8, 0.2 * cao):
                d["_cao"] = kq["cao"]
        return d

    def thay_chu(self, goc, e, m, kieu, v, moc_doan, het):
        """Chữ thay vào giữ nguyên mọi thuộc tính của template, chỉ ghi đè chỗ kế hoạch đổi."""
        f, khoi = kieu["font"], copy.deepcopy(m["khoi"])
        for x in khoi:
            x["kieu"] = dict(kieu["kieu_doan"])
            if not v.get("can"):
                x["can"] = None
            if not v.get("gian"):
                x["gian_dong"] = None
            for y in x["manh"]:
                y["kieu"] = {a: b for a, b in kieu["kieu"].items() if a != "Elevation"}
                for a, cu in (("font", f["ten"]), ("pt", f["pt"]), ("dam", f["dam"]), ("nghieng", f["nghieng"])):
                    if y[a] == cu or a == "pt" and abs(y[a] - cu) < 0.01:
                        y[a] = None
                if not v.get("mau"):
                    y["mau"] = None
        if m["can_doc"] != kieu["can_doc"]:
            e.set("vertAlign", {"tren": "t", "giua": "m", "duoi": "b"}[m["can_doc"]])
        if any(abs(x - m[y]) > 0.05 for x, y in zip(hop_cua(e), "ltrb")):    # khung co giãn cao thấp theo chữ
            dat_khung(goc, e, (m["l"], m["t"], m["r"], m["b"]))
        dat_chu(e, khoi, self.he_so, moc_doan, het)

    def chep(self, goc, e, chu, ten):
        """Bản sao một vật (nhóm thì cả nhóm), GUID mới, nằm trên cùng."""
        cu = [e] + con_cua(goc, e)
        cum = etree.Element("cum")
        cum.extend(copy.deepcopy(x) for x in cu)
        doi_guid(cum)
        moi, kho = list(cum), con(goc, "shapeLst")
        for x in moi:
            for y in x.iter():
                if ten_the(y) == "prop" and con(y, "key") is not None and con(y, "key").text == "morphKey":
                    con(con(y, "val"), "str").text = ma_ngan(guid_moi())
            kho.append(x)
        moi[0].attrib.pop("parentG", None)
        moi[0].set("typeName", ten)
        moi[0].set("id", "-1")
        kho.remove(moi[0])
        them_vat(goc, moi[0])
        return moi[0], [moi[cu.index(x)] for x in chu]

    # ---- nút chuyển slide
    def noi_nut(self):
        """Nút tới và nút lùi chuyển sang dạng 'slide kế tiếp / slide trước', nên thêm bớt slide về sau không phải nối lại."""
        cuoi = ds_slide(self.goi)
        con_lai, theo_so = {x.g.lower(): x for x in cuoi}, {str(s["so"]): s["_sl"].g for s in self.kh["slide"]}
        cua = {s["_sl"].part: s for s in self.kh["slide"]}
        goc_vi = {x.part: i for i, x in enumerate(self.ds_goc)}
        vi_moi = {x.part: i for i, x in enumerate(cuoi)}
        for x in cuoi:
            s = cua.get(x.part)
            goc = self.goi.sua(x.part)
            i = goc_vi[(s["_nguon"] if s else x).part]
            truoc, sau = (self.ds_goc[j].g if 0 <= j < len(self.ds_goc) else None for j in (i - 1, i + 1))
            rieng = [e for _, e, _ in (s or {}).get("_nut", [])]
            nhay = [(chu, d, dich_nhay(d)) for chu, _, d in ds_trigger(goc) if dich_nhay(d) and not any(chu is y for y in rieng)]
            y_dinh = lambda dt: {"Next": 1, "Previous": -1}.get(dt.get("NavigationIntent"), 0)      # trigger gắn vào slide (vuốt, nút khung phát) khai sẵn ý định
            la_menu = len({d for chu, dt, d in nhay if d not in ("next", "prev") and not (y_dinh(dt) if ten_the(chu) in ("sld", "sldLayer") else huong_nut(chu, dt, self.khung[0]))}) > 1
            for chu, data, d in nhay:
                if d in ("next", "prev"):
                    continue
                h = {"OnNextButtonClick": 1, "OnPreviousButtonClick": -1}.get(data.get("event")) or (huong_nut(chu, data, self.khung[0]) if ten_the(chu) not in ("sld", "sldLayer") else y_dinh(data))
                h = h or (0 if la_menu else 1 if d == (sau or "").lower() else -1 if d == (truoc or "").lower() else 0)
                if h and (s is None or s.get("sua_slide") is not None):
                    # slide người dùng tự làm: chỉ nối lại khi việc thêm bớt slide làm nút chỉ sai chỗ
                    ke = cuoi[vi_moi[x.part] + h].g.lower() if 0 <= vi_moi[x.part] + h < len(cuoi) else None
                    h = h if d == ((sau if h == 1 else truoc) or "").lower() and d != ke else 0
                if h:
                    j = vi_moi[x.part] + h             # sang scene khác thì chỉ đích danh, vì "slide kế tiếp" chỉ tính trong một scene
                    khac = 0 <= j < len(cuoi) and cuoi[j].canh_g != x.canh_g
                    dat_nhay(data, cuoi[j].g if khac else "next" if h == 1 else "prev")
                elif d not in con_lai:
                    self.bc.them("LỖI", x.so, ten_vat(chu) if ten_the(chu) not in ("sld", "sldLayer") else "(slide)",
                                 "Nút này nhảy tới một slide mẫu đã bỏ. Khai nut: {\"%s\": số slide, \"tiep\" hoặc \"lui\"}" % (
                                     "#%d" % ds_vat(goc).index(chu) if chu in ds_vat(goc) else ten_vat(chu)))
            for k, e, d in (s or {}).get("_nut", []):
                dich = {"tiep": "next", "lui": "prev", "next": "next", "prev": "prev"}.get(str(d).lower()) or theo_so.get(str(d)) or (
                    cuoi[int(d) - 1].g if str(d).isdigit() and 0 < int(d) <= len(cuoi) else None)
                if not dich:
                    self.bc.them("LỖI", x.so, k, "nut: không hiểu đích '%s'. Dùng số slide, \"tiep\" hoặc \"lui\"" % d)
                    continue
                cu = [t for chu, _, t in ds_trigger(goc) if chu is e and dich_nhay(t)]
                for t in cu:
                    dat_nhay(t, dich)
                if not cu and not them_nhay(self.goi, e, dich):
                    self.bc.them("LỖI", x.so, k, "Template chưa có trigger chuyển slide nào để chép theo. Gắn tay trong Storyline: Jump to slide")

    # ---- cả bài
    def ca_bai(self):
        goi, truoc = self.goi, media_dang_dung(self.goi)
        self.chon_slide()
        for s in self.kh["slide"]:
            self.slide(s)
        giu = {s["_sl"].part for s in self.kh["slide"]}
        self.bo = [] if self.giu_khac else [x for x in self.ds_goc if x.part not in giu]
        for x in self.bo:
            xoa_slide(goi, x)
        if not self.giu_khac:
            thu_tu = [s["_sl"].part for s in self.kh["slide"]]
            sap_xep(goi, thu_tu)
            that = [x.part for x in ds_slide(goi)]
            if that != thu_tu:
                lech = next(i for i, (a, b) in enumerate(zip(that, thu_tu)) if a != b)
                self.bc.them("LỖI", self.kh["slide"][lech]["so"], None, "Không xếp được đúng thứ tự vì các slide mẫu nằm ở những scene khác nhau. Đổi thứ tự, hoặc dùng slide_mau cùng scene")
        self.noi_nut()
        cu = tieu_de_player(goi)
        if self.kh.get("tieu_de"):
            if not dat_tieu_de_player(goi, self.kh["tieu_de"]):
                self.bc.them("CẢNH BÁO", "-", None, "File mẫu không có ô tiêu đề khung phát, tieu_de chưa được ghi")
        elif cu and not self.giu_khac:
            self.bc.them("CẢNH BÁO", "-", None, "Khung phát vẫn hiện tên bài của file mẫu: \"%s\". Khai tieu_de trong kế hoạch để đổi" % cu)
        self.go = don_media(goi, truoc)
        so = {x.part: x.so for x in ds_slide(goi)}
        for s in self.kh["slide"]:
            s["_sl"].so = so.get(s["_sl"].part)
            s["_sl"].ten = goi.cay(s["_sl"].part).get("name") or ""
            if str(s["so"]).isdigit() and not self.giu_khac and int(s["so"]) != s["_sl"].so:
                self.nhac(s, None, "Khai so = %s nhưng slide này đứng thứ %s trong bài" % (s["so"], s["_sl"].so))
        goi.doi_slide = True

    def anh_nho(self):
        """Ảnh thu nhỏ hiện trong Story View và khi mở file."""
        ve, b64 = Ve(self.goi, 0.5), {}
        for s in self.kh["slide"]:
            goc, part = self.goi.cay(s["_sl"].part), s["_sl"].part
            b64[part], jpg = thu_nho(ve.slide(part))
            t = con(goc, "thumb")
            if t is not None and t.get("g"):
                self.goi.ghi("story/media/R%s.jpg" % ma_ngan(t.get("g")), jpg)
        dong_bo_summary(self.goi, b64)

    def in_bang(self):
        for s, dai, n in self.ket:
            print("  %3s. %-44s %s slide %-3s %2d vật  %5.1f giây%s" % (
                s["_sl"].so, s["_sl"].ten[:44], "sửa " if s.get("sua_slide") is not None else "mẫu:", s["_so_mau"], n, dai / 1000, "  " + s["audio"] if s.get("audio") else ""))
        if self.bo:
            print("Bỏ %d slide mẫu không dùng: %s" % (len(self.bo), ", ".join("%s %s" % (self.so_goc[x.part], x.ten) for x in self.bo)))
        if self.go[0]:
            print("Gỡ %d ảnh và audio không còn dùng (%.1f MB)" % (self.go[0], self.go[1] / 1e6))
        con_chu = {}
        for s in self.kh["slide"]:
            for c in dict.fromkeys(s.get("_chu_cu") or []):
                con_chu.setdefault(c, []).append(str(s["_sl"].so))
        if con_chu:
            print("Chữ của template còn giữ nguyên, xem có phải nội dung bài cũ không:")
            for c, ds in con_chu.items():
                print("  slide %s: \"%s\"" % (", ".join(ds), c[:90]))


def thu_tu_doc(ds):
    """Xếp các khung chữ theo thứ tự đọc: từng hàng từ trên xuống, trong hàng từ trái sang."""
    hang = []
    for e in sorted(ds, key=lambda e: hop_cua(e)[1]):
        o = hop_cua(e)
        h = next((h for h in hang if h[0] <= (o[1] + o[3]) / 2 <= h[1]), None)
        if h:
            h[2].append(e)
        else:
            hang.append((o[1], o[3], [e]))
    return [e for h in hang for e in sorted(h[2], key=lambda e: hop_cua(e)[0])]


def main():
    ap = argparse.ArgumentParser(description="Dựng bài .story từ ke_hoach.json")
    ap.add_argument("ke_hoach")
    ap.add_argument("--ra", help="file .story sẽ ghi")
    ap.add_argument("--template", help="dùng template này thay cho trường template trong kế hoạch")
    ap.add_argument("--chi-kiem-tra", action="store_true", help="chỉ kiểm tra và vẽ ảnh, không ghi file .story")
    ap.add_argument("--giu-slide-khac", action="store_true", help="giữ mọi slide khác của template; mặc định bỏ slide mẫu không dùng")
    ap.add_argument("--xem", help="thư mục ảnh xem trước (mặc định: xem_truoc cạnh ke_hoach.json)")
    ap.add_argument("--ghi-de", action="store_true", help="cho phép ghi đè template, hoặc file --ra đã có người chỉnh tay (có sao lưu)")
    a = ap.parse_args()
    if not a.ra and not a.chi_kiem_tra:
        ap.error("cần --ra Bai.story, hoặc --chi-kiem-tra")
    bc = BaoCao()
    kh, goc = doc_ke_hoach(a.ke_hoach, bc)
    tep = a.template or kh.get("template")
    if not tep:
        raise LoiStory("Chưa biết template: thêm \"template\": \"đường dẫn.story\" vào kế hoạch, hoặc dùng --template")
    tep = Path(tep) if a.template else goc / tep
    with Goi(tep) as goi:
        d = Dung(kh, goc, goi, bc, a.giu_slide_khac)
        d.ca_bai()
        o = {(str(s["so"]), v["id"]): (s["_sl"].part, v["_o"]) for s in kh["slide"] for v in s["doi_tuong"] if v.get("_o")}
        dau = {}
        for m, so, vat, _ in bc.ds:
            for ten in (vat or "").split("+") if m == "LỖI" else []:
                if (str(so), ten) in o:
                    dau.setdefault(o[(str(so), ten)][0], []).append(o[(str(so), ten)][1])
        anh = ve_bai(goi, Path(a.xem) if a.xem else goc / "xem_truoc", [s["_sl"] for s in kh["slide"]], danh_dau=dau)
        thay = sorted({t.ten for t in _font_da_dung if t.thay})
        if thay:
            bc.them("CẢNH BÁO", "-", None, "Máy chưa cài font %s: số đo chữ chỉ là gần đúng, và Storyline cũng sẽ thay font khác" % ", ".join(thay))
        print("Từ %s (%d slide, khung %g x %g):" % (tep.name, len(d.ds_goc), *d.khung))
        d.in_bang()
        bc.in_ra()
        print("%d LỖI, %d CẢNH BÁO. Ảnh xem trước: %s" % (bc.dem("LỖI"), bc.dem("CẢNH BÁO"), anh))
        if bc.dem("LỖI"):
            print("Chưa ghi file .story: sửa hết LỖI trong ke_hoach.json rồi chạy lại.")
            return 1
        if a.chi_kiem_tra:
            print("Kế hoạch sạch lỗi. Mở ảnh xem trước ra nhìn từng slide, rồi chạy lại với --ra để ghi file.")
            return 0
        d.anh_nho()
        ra = goi.luu(a.ra, a.ghi_de)
    try:
        import kiem_tra_story
    except ImportError:
        return 0
    print("\nKiểm tra file vừa ghi:")
    return kiem_tra_story.kiem_tra(ra, tep, a.ke_hoach, phan=[s["_sl"].part for s in kh["slide"]])


if __name__ == "__main__":
    chay(main)
