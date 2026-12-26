#!/usr/bin/env python3
"""Mở, sửa và đóng gói file .story mà không đụng vào file gốc. Thư viện chung cho các script khác.

Chạy trực tiếp chỉ khi cần tự sửa XML bằng tay:
    python story_io.py giai-nen bai.story viec          giải nén vào viec/goi để xem hoặc sửa
    python story_io.py dong-goi viec bai_moi.story      đóng gói lại, tự chuẩn hoá BOM, namespace, danh sách slide

Dùng trong script Python:
    from story_io import Goi, ds_slide
    with Goi("bai.story") as goi:
        for s in ds_slide(goi):
            goc = goi.sua(s.part)      # lấy XML để sửa; dùng goi.cay(...) nếu chỉ đọc
        goi.luu("bai_moi.story")
"""
import argparse
import copy
import hashlib
import json
import os
import posixpath
import re
import shutil
import sys
import time
import uuid
import zipfile
from pathlib import Path

try:
    from lxml import etree
except ImportError:
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    sys.exit("Thiếu thư viện lxml. Cài bằng: python -m pip install lxml pillow fonttools")

BOM = b"\xef\xbb\xbf"
NS_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
NS_CT = "http://schemas.openxmlformats.org/package/2006/content-types"
KHONG = "00000000-0000-0000-0000-000000000000"
RE_GUID = re.compile(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")
RE_KHAI_BAO = re.compile(rb"^\s*<\?xml[^>]*\?>\s*")
RE_SLIDE = re.compile(r"story/slides/[^/]+\.xml$")
_62 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
STORY, THEME, SUMMARY = "story/story.xml", "story/theme/theme.xml", "docProps/summary.xml"


class LoiStory(Exception):
    """Lỗi có thể nói thẳng với người dùng."""


# ---------------------------------------------------------------- tiện ích XML
def ten_the(el):
    return etree.QName(el).localname if isinstance(el.tag, str) else ""


def con(el, ten):
    """Thẻ con đầu tiên có tên này, hoặc None."""
    return next((x for x in el if ten_the(x) == ten), None) if el is not None else None


def cac_con(el, ten):
    return [x for x in el if ten_the(x) == ten] if el is not None else []


def phan_tich(b):
    """Đọc bằng lxml. ElementTree của Python tự đổi tiền tố thành ns0: nên đừng dùng."""
    may = etree.XMLParser(huge_tree=True, resolve_entities=False, remove_blank_text=False)
    return etree.fromstring(b[len(BOM):] if b.startswith(BOM) else b, may)


def bo_nhom_cu(goc):
    """Bỏ nhóm (Ungroup) xong, Storyline vẫn để lại parentG trỏ tới nhóm đã mất và coi vật như đứng riêng. Làm giống vậy."""
    nhom = {x.get("g", "").lower() for x in goc.iter("{*}group")}
    for x in goc.iter():
        if isinstance(x.tag, str) and x.get("parentG") and x.get("parentG").lower() not in nhom:
            del x.attrib["parentG"]


def khai_bao(ten):
    """Phần chính của story ghi standalone, còn [Content_Types], .rels và summary thì không."""
    co = re.search(r"(^|/)story/(story|theme/theme|slides/[^/]+)\.xml$", ten.replace("\\", "/"))
    return b'<?xml version="1.0" encoding="utf-8"%s?>' % (b' standalone="yes"' if co else b"")


def _thoat(v):
    return v.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _chuan_rels(goc):
    """Viết lại .rels với namespace mặc định, kể cả khi file đã bị đổi tiền tố hay mất namespace."""
    o = []
    for r in goc:
        if ten_the(r) == "Relationship":
            tt = {k: r.get(k) for k in ("Type", "Target", "TargetMode", "Id") if r.get(k) is not None}
            o.append("<Relationship " + " ".join('%s="%s"' % (k, _thoat(v)) for k, v in tt.items()) + " />")
    return ('<Relationships xmlns="%s">' % NS_REL + "".join(o) + "</Relationships>").encode("utf-8")


def chuan_xml(b, ten):
    """BOM, dòng khai báo dùng ngoặc kép, không xuống dòng trước thẻ gốc."""
    than = b[len(BOM):] if b.startswith(BOM) else b
    than = RE_KHAI_BAO.sub(b"", than, count=1)
    if ten.endswith(".rels"):
        than = _chuan_rels(phan_tich(than))
    dau = re.match(rb"\s*(?:<!--.*?-->\s*)*<([\w.]+):", than, re.S)
    if dau and re.fullmatch(rb"ns\d+", dau.group(1)):
        raise LoiStory("%s bị đổi tiền tố thành %s: do ghi bằng ElementTree. Sửa bằng lxml" % (ten, dau.group(1).decode()))
    return BOM + khai_bao(ten) + than.lstrip()


def ra_byte(goc, ten):
    return chuan_xml(etree.tostring(goc, encoding="unicode", with_tail=False).encode("utf-8"), ten)


# ---------------------------------------------------------------- GUID
def guid_moi():
    return str(uuid.uuid4())


def ma_ngan(g):
    """Mã 11 kí tự mà Storyline đặt cho mỗi GUID: 8 byte đầu viết ở hệ 62.

    Tên tệp trong story/media, mã quan hệ của slide và tên file trong bản Preview đều là mã này."""
    n, s = int.from_bytes(uuid.UUID(g).bytes_le[:8], "little"), ""
    while n:
        n, r = divmod(n, 62)
        s = _62[r] + s
    return s or "0"


def doi_guid(goc):
    """Cấp GUID mới cho mọi g và verG trong cây này, rồi sửa luôn chỗ khác trong cây trỏ tới chúng.

    Chỉ đổi g mà quên tham chiếu thì trigger của slide mới vẫn điều khiển vật ở slide cũ.
    GUID khai ở nơi khác (ảnh, audio, slide khác) giữ nguyên."""
    bang = {}
    for el in goc.iter():
        if not isinstance(el.tag, str) or ten_the(el) == "val":     # val trong propBag trỏ ra ngoài slide
            continue
        for k in ("g", "verG"):
            v = el.get(k)
            if v and RE_GUID.fullmatch(v) and v != KHONG and v.lower() not in bang:
                bang[v.lower()] = guid_moi()
    thay = lambda m: bang.get(m.group().lower(), m.group())
    for el in goc.iter():
        if not isinstance(el.tag, str):
            continue
        for k, v in el.attrib.items():
            if RE_GUID.search(v):
                el.set(k, RE_GUID.sub(thay, v))
        if el.text and RE_GUID.search(el.text):
            el.text = RE_GUID.sub(thay, el.text)
    return bang


# ---------------------------------------------------------------- sao lưu
def _dau_vet(d):
    try:
        return json.loads((d / "_dau_vet.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def sao_luu(p):
    """Bản sao lưu nằm cạnh file, trong _sao_luu. Không dùng thư mục tạm vì Windows hay dọn."""
    p = Path(p)
    d = p.parent / "_sao_luu"
    d.mkdir(exist_ok=True)
    ra = d / ("%s_%s%s" % (p.stem, time.strftime("%Y%m%d-%H%M%S"), p.suffix))
    shutil.copy2(p, ra)
    if ra.stat().st_size != p.stat().st_size:
        raise LoiStory("Sao lưu không đủ dung lượng: %s" % ra)
    return ra


# ---------------------------------------------------------------- gói .story
class Goi:
    """Một file .story đang mở để sửa. Chỉ nạp phần nào được dùng tới; file gốc không bị đụng."""

    def __init__(self, duong):
        self.duong = Path(duong)
        if not self.duong.is_file():
            raise LoiStory("Không thấy file %s" % duong)
        try:
            self._z = zipfile.ZipFile(self.duong)
        except PermissionError:
            raise LoiStory("%s đang bị khoá, thường là vì đang mở trong Storyline. Lưu và đóng nó rồi chạy lại." % self.duong.name)
        except zipfile.BadZipFile:
            raise LoiStory("%s không phải gói .story nguyên vẹn (không mở được như file ZIP)" % self.duong.name)
        self.info, self._thu_tu = {}, []
        for i in self._z.infolist():
            if i.is_dir():
                continue
            if i.filename.startswith("/") or ".." in i.filename.split("/"):
                raise LoiStory("Đường dẫn lạ trong gói: %s" % i.filename)
            self.info[i.filename] = i
            self._thu_tu.append(i.filename)
        self._moi, self._cay, self._sua = {}, {}, set()
        self.doi_slide = False                      # có thêm, xoá, đổi chỗ, đổi tên slide
        if STORY not in self.info:
            raise LoiStory("%s không có story/story.xml, không phải bài của Storyline 360" % self.duong.name)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.dong()

    def dong(self):
        if self._z:
            self._z.close()
            self._z = None

    def ten_part(self):
        return list(self._thu_tu)

    def co(self, ten):
        return ten in self._cay or ten in self._moi or ten in self.info and ten in self._thu_tu

    def doc(self, ten):
        """Nội dung thô của một phần, đã tính các thay đổi chưa lưu."""
        if ten in self._sua:
            return ra_byte(self._cay[ten], ten)
        if ten in self._moi:
            return self._moi[ten]
        if ten not in self.info or ten not in self._thu_tu:
            raise LoiStory("Gói không có phần %s" % ten)
        return self._z.read(self.info[ten])

    def cay(self, ten):
        """Cây XML để đọc. Muốn sửa thì gọi sua()."""
        if ten not in self._cay:
            try:
                self._cay[ten] = goc = phan_tich(self.doc(ten))
            except etree.XMLSyntaxError as e:
                raise LoiStory("%s hỏng XML: %s" % (ten, e))
            if ten.startswith("story/slides/"):
                bo_nhom_cu(goc)
        return self._cay[ten]

    def sua(self, ten):
        goc = self.cay(ten)
        self._sua.add(ten)
        return goc

    def _chen_ten(self, ten):
        if ten in self._thu_tu:
            return
        cung = [i for i, t in enumerate(self._thu_tu) if posixpath.dirname(t) == posixpath.dirname(ten)]
        self._thu_tu.insert(cung[-1] + 1 if cung else len(self._thu_tu), ten)

    def ghi(self, ten, b):
        self._chen_ten(ten)
        self._cay.pop(ten, None)
        self._sua.discard(ten)
        self._moi[ten] = b

    def them_xml(self, ten, goc):
        self._chen_ten(ten)
        self._moi.pop(ten, None)
        self._cay[ten] = goc
        self._sua.add(ten)

    def xoa(self, ten):
        if ten in self._thu_tu:
            self._thu_tu.remove(ten)
        for d in (self._moi, self._cay):
            d.pop(ten, None)
        self._sua.discard(ten)

    # ---- quan hệ
    @staticmethod
    def ten_rels(ten):
        return posixpath.join(posixpath.dirname(ten), "_rels", posixpath.basename(ten) + ".rels")

    def rels(self, ten):
        """Cây .rels của một phần, tạo mới nếu chưa có."""
        r = self.ten_rels(ten)
        if not self.co(r):
            self.them_xml(r, etree.Element("{%s}Relationships" % NS_REL, nsmap={None: NS_REL}))
        return self.sua(r)

    def them_quan_he(self, ten, loai, dich, ma=None):
        r = self.rels(ten)
        ma = ma or "R" + uuid.uuid4().hex[:16]
        x = etree.SubElement(r, "{%s}Relationship" % NS_REL)
        x.set("Type", loai)
        x.set("Target", dich)
        x.set("Id", ma)
        return ma

    def khai_duoi(self, duoi, kieu):
        """Khai kiểu nội dung cho một đuôi file mới."""
        ct = self.cay("[Content_Types].xml")
        if not any(ten_the(x) == "Default" and (x.get("Extension") or "").lower() == duoi for x in ct):
            x = etree.Element("{%s}Default" % NS_CT)
            x.set("Extension", duoi)
            x.set("ContentType", kieu)
            self.sua("[Content_Types].xml").insert(0, x)

    # ---- lưu
    def luu(self, dich, ghi_de=False):
        """Ghi ra file mới. Trùng file gốc hoặc trùng một bản không do script ghi thì phải nói rõ ghi_de, và bản cũ luôn được sao lưu."""
        dich = Path(dich)
        if dich.suffix.lower() != ".story":
            dich = dich.with_name(dich.name + ".story")
        trung = dich.exists() and os.path.samefile(dich, self.duong)
        if trung and not ghi_de:
            raise LoiStory("%s chính là file gốc. Lưu ra tên khác, hoặc thêm --ghi-de nếu người dùng yêu cầu ghi đè." % dich.name)
        if dich.exists() and not trung and not ghi_de:
            st = dich.stat()
            if _dau_vet(dich.parent / "_sao_luu").get(dich.name) != [st.st_size, st.st_mtime_ns]:
                raise LoiStory("%s đã có và không phải bản script vừa ghi, có thể ai đó đã chỉnh tay trong Storyline. Chưa ghi gì. "
                               "Hỏi người dùng: lưu ra tên khác, sửa tiếp trên chính bản đó, hay ghi đè (--ghi-de, có sao lưu)." % dich.name)
        if self.doi_slide:
            dong_bo_summary(self)
        dich.parent.mkdir(parents=True, exist_ok=True)
        tam, nay, sua = dich.with_name("_tam_%s.zip" % uuid.uuid4().hex[:8]), time.localtime()[:6], 0
        kho = {}
        for t, i in self.info.items():
            kho.setdefault(posixpath.splitext(t)[1].lower(), i.compress_type)
        try:
            with zipfile.ZipFile(tam, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as z:
                for ten in self._thu_tu:
                    cu = self.info.get(ten)
                    if ten not in self._sua and ten not in self._moi:
                        i = zipfile.ZipInfo(ten, cu.date_time)
                        i.compress_type, i.external_attr = cu.compress_type, cu.external_attr
                        i.file_size = cu.file_size
                        with self._z.open(cu) as a, z.open(i, "w") as b:
                            shutil.copyfileobj(a, b, 1 << 20)
                        continue
                    b = self.doc(ten)
                    if ten in self._moi and ten.lower().endswith((".xml", ".rels")):
                        b = chuan_xml(b, ten)
                    i = zipfile.ZipInfo(ten, nay)
                    duoi = posixpath.splitext(ten)[1].lower()
                    i.compress_type = cu.compress_type if cu else kho.get(duoi, zipfile.ZIP_DEFLATED if duoi in (".xml", ".rels", ".vtt", ".bmp") else zipfile.ZIP_STORED)
                    z.writestr(i, b)
                    sua += 1
            with zipfile.ZipFile(tam) as z:
                hong = z.testzip()
            if hong:
                raise LoiStory("Đóng gói hỏng ở %s" % hong)
            ngan_sao = dich.parent / "_sao_luu"
            if dich.exists():
                st = dich.stat()
                if _dau_vet(ngan_sao).get(dich.name) == [st.st_size, st.st_mtime_ns]:
                    pass                               # do chính script này ghi và chưa ai sửa: khỏi sao lưu
                else:
                    print("Đã sao lưu bản cũ: %s" % sao_luu(dich))
            if trung:
                self.dong()
            try:
                os.replace(tam, dich)
            except PermissionError:
                dich = dich.with_name("%s_%s%s" % (dich.stem, time.strftime("%H%M%S"), dich.suffix))
                os.replace(tam, dich)
                print("File đích đang mở trong Storyline nên lưu sang %s" % dich.name)
        finally:
            if tam.exists():
                tam.unlink()
        ngan_sao.mkdir(exist_ok=True)
        v, st = _dau_vet(ngan_sao), dich.stat()
        v[dich.name] = [st.st_size, st.st_mtime_ns]
        (ngan_sao / "_dau_vet.json").write_text(json.dumps(v, ensure_ascii=False), encoding="utf-8")
        print("Đã ghi %s (%.1f MB, %d phần mới hoặc đã sửa)" % (dich, dich.stat().st_size / 1e6, sua))
        return dich


# ---------------------------------------------------------------- slide
class Slide:
    """so: thứ tự trong bài, part: đường dẫn trong gói, g: GUID, rid: mã quan hệ, canh: tên scene."""

    def __init__(self, **k):
        self.__dict__.update(k)

    def __repr__(self):
        return "Slide %s %s" % (self.so, self.part)


def ds_slide(goi, ca_ngan_hang=False):
    """Các slide theo thứ tự trình chiếu. Slide trong ngân hàng câu hỏi chỉ lấy khi yêu cầu (so = None)."""
    qh = {x.get("Id"): (x.get("Target") or "").lstrip("/") for x in goi.cay("story/_rels/story.xml.rels")}
    ra, so = [], 0
    for canh in goi.cay(STORY).iter():
        if ten_the(canh) != "scene":
            continue
        nh = con(canh, "bankProps") is not None
        for x in con(canh, "sldIdLst") if con(canh, "sldIdLst") is not None else []:
            part = qh.get((x.text or "").strip())
            if not part or not goi.co(part) or nh and not ca_ngan_hang:
                continue
            so += not nh
            goc = goi.cay(part)
            ra.append(Slide(so=None if nh else so, part=part, file=posixpath.basename(part), g=goc.get("g"), rid=x.text.strip(),
                            ten=goc.get("name") or "", canh=canh.get("name") or "", canh_g=canh.get("g"), ngan_hang=nh))
    return ra


def tim_slide(ds, khoa):
    """Tìm slide theo số thứ tự, tên file (slide5.xml) hoặc tiêu đề."""
    k = str(khoa).strip()
    for s in ds:
        if k.isdigit() and s.so == int(k) or k.lower() in (s.file.lower(), s.file.lower()[:-4]) or k == s.g:
            return s
    trung = [s for s in ds if s.ten.strip().lower() == k.lower()]
    if len(trung) == 1:
        return trung[0]
    raise LoiStory("Không xác định được slide '%s'. Có: %s" % (khoa, ", ".join("%s=%s" % (s.so, s.ten or s.file) for s in ds)))


def _muc_luc(goi, g):
    return next((x for x in goi.cay(STORY).iter() if ten_the(x) == "tocSlideEntry" and (x.get("refG") or "").lower() == g.lower()), None)


def _ten_part_moi(goi):
    """Storyline đánh số file slide bằng hệ 16: slide.xml, slide2 … slide9, slidea … slidef, slide10."""
    so = [1]
    for t in goi.ten_part():
        m = re.fullmatch(r"story/slides/slide([0-9a-f]*)\.xml", t)
        if m and m.group(1):
            so.append(int(m.group(1), 16))
    return "story/slides/slide%x.xml" % (max(so) + 1)


def nhan_ban(goi, nguon, sau=None):
    """Nhân bản slide `nguon` (đối tượng Slide), đặt ngay sau slide `sau`. Trả về Slide mới."""
    sau = sau or nguon
    goc = copy.deepcopy(goi.cay(nguon.part))
    anh_cu = con(goc, "thumb").get("g") if con(goc, "thumb") is not None else None
    doi_guid(goc)
    part, g = _ten_part_moi(goi), goc.get("g")
    goi.them_xml(part, goc)
    r = copy.deepcopy(goi.cay(goi.ten_rels(nguon.part))) if goi.co(goi.ten_rels(nguon.part)) else None
    if r is not None:
        if anh_cu:                                      # ảnh thu nhỏ đặt tên theo GUID nên phải có tệp riêng
            cu, moi = "story/media/R%s.jpg" % ma_ngan(anh_cu), "story/media/R%s.jpg" % ma_ngan(con(goc, "thumb").get("g"))
            for x in r:
                if (x.get("Target") or "").lstrip("/") == cu and goi.co(cu):
                    goi.ghi(moi, goi.doc(cu))
                    x.set("Target", "/" + moi)
        goi.them_xml(goi.ten_rels(part), r)
    rid = goi.them_quan_he(STORY, "slide", "/" + part, "R" + ma_ngan(g))
    st = goi.sua(STORY)
    x = next(x for x in st.iter() if ten_the(x) == "sldId" and (x.text or "").strip() == sau.rid)
    m = copy.deepcopy(x)
    m.text = rid
    x.addnext(m)
    a, b = _muc_luc(goi, nguon.g), _muc_luc(goi, sau.g)
    if a is not None:
        m = copy.deepcopy(a)
        for k in ("g", "verG", "corG"):
            if m.get(k):
                m.set(k, guid_moi())
        m.set("refG", g)
        for c in cac_con(m, "entryLst"):
            for y in list(c):
                c.remove(y)
        (b if b is not None else a).addnext(m)
    ct = goi.sua("[Content_Types].xml")
    x = etree.SubElement(ct, "{%s}Override" % NS_CT)
    x.set("PartName", "/" + part)
    x.set("ContentType", "application/slide+xml")
    goi.doi_slide = True
    return next(s for s in ds_slide(goi, True) if s.part == part)


def xoa_slide(goi, s):
    """Xoá slide khỏi mọi nơi đăng ký. Trả về các slide còn liên kết tới slide vừa xoá."""
    st = goi.sua(STORY)
    for x in [x for x in st.iter() if ten_the(x) == "sldId" and (x.text or "").strip() == s.rid]:
        x.getparent().remove(x)
    a = _muc_luc(goi, s.g)
    if a is not None:
        for c in cac_con(a, "entryLst"):                # mục con trong mục lục thì đưa ra ngoài, không xoá theo
            for y in reversed(list(c)):
                a.addnext(y)
        a.getparent().remove(a)
    for ten, la in (("story/_rels/story.xml.rels", "Target"), ("[Content_Types].xml", "PartName")):
        r = goi.sua(ten)
        for x in [x for x in r if (x.get(la) or "").lstrip("/") == s.part]:
            r.remove(x)
    t = con(goi.cay(s.part), "thumb")
    if t is not None and t.get("g"):
        goi.xoa("story/media/R%s.jpg" % ma_ngan(t.get("g")))
    goi.xoa(goi.ten_rels(s.part))
    goi.xoa(s.part)
    goi.doi_slide = True
    return [x for x in ds_slide(goi, True) if s.g.lower().encode() in goi.doc(x.part).lower()]


def sap_xep(goi, parts):
    """Đưa các slide về đúng thứ tự trong danh sách `parts` (xếp trong phạm vi từng scene)."""
    ds = {s.part: s for s in ds_slide(goi, True)}
    vi = {ds[p].rid: i for i, p in enumerate(parts)}
    for x in goi.sua(STORY).iter():
        if ten_the(x) == "sldIdLst":
            cu = [y for y in x if (y.text or "").strip() in vi]
            cho = [list(x).index(y) for y in cu]
            for y in cu:
                x.remove(y)
            for i, y in zip(cho, sorted(cu, key=lambda y: vi[y.text.strip()])):
                x.insert(i, y)
    vi_g = {ds[p].g.lower(): i for i, p in enumerate(parts)}
    for x in goi.cay(STORY).iter():
        if ten_the(x) == "entryLst":
            cu = [y for y in x if (y.get("refG") or "").lower() in vi_g]
            cho = [list(x).index(y) for y in cu]
            for y in cu:
                x.remove(y)
            for i, y in zip(cho, sorted(cu, key=lambda y: vi_g[y.get("refG").lower()])):
                x.insert(i, y)
    goi.doi_slide = True


def dong_bo_summary(goi, anh=None):
    """Viết lại danh sách slide trong docProps/summary.xml theo story.xml.

    slidecount và navigationcount của Storyline bằng hai lần số slide; giữ đúng tỉ lệ file gốc đang có."""
    if not goi.co(SUMMARY):
        return
    su, ds = goi.sua(SUMMARY), ds_slide(goi, True)
    cu = {(x.get("g") or "").lower(): x for x in su.iter() if ten_the(x) == "slide"}
    pub, n_cu = con(su, "publish"), len(cu)
    dung_anh = next((x.get("thumbnail") for x in cu.values() if x.get("thumbnail")), "")
    for canh in (x for x in su.iter() if ten_the(x) == "scene"):
        kho = con(canh, "slides")
        if kho is None:
            continue
        for x in list(kho):
            kho.remove(x)
        for s in ds:
            if (s.canh_g or "").lower() != (canh.get("g") or "").lower():
                continue
            goc = goi.cay(s.part)
            x = cu.get(s.g.lower())
            if x is None:
                x = etree.Element("slide")
                for k in ("name", "g", "verG", "note", "thumbnail"):
                    x.set(k, "")
                x.set("thumbnail", dung_anh)
            x.set("name", goc.get("name") or "")
            x.set("g", s.g)
            x.set("verG", goc.get("verG") or "")
            x.set("note", (con(goc, "note").text or "") if con(goc, "note") is not None else "")
            if anh and s.part in anh:
                x.set("thumbnail", anh[s.part])
            kho.append(x)
    if pub is not None:
        for k in ("slidecount", "navigationcount"):
            v = pub.get(k) or ""
            if v.isdigit():
                ti = int(v) / n_cu if n_cu else 2
                pub.set(k, str(round(ti * len(ds))))


def md5(b):
    return hashlib.md5(b).hexdigest()


# ---------------------------------------------------------------- sửa tay
def giai_nen(story, viec):
    goi = Path(viec) / "goi"
    if goi.exists():
        raise LoiStory("%s đã có sẵn. Chọn thư mục khác." % goi)
    with Goi(story) as g:
        for t in g.ten_part():
            (goi / t).parent.mkdir(parents=True, exist_ok=True)
            (goi / t).write_bytes(g.doc(t))
    (Path(viec) / "_goi.json").write_text(json.dumps({"goc": str(Path(story).resolve())}, ensure_ascii=False), encoding="utf-8")
    return goi


def dong_goi(viec, dich, ghi_de=False):
    goi = Path(viec) / "goi"
    goc = json.loads((Path(viec) / "_goi.json").read_text(encoding="utf-8"))["goc"]
    with Goi(goc) as g:
        co = {p.relative_to(goi).as_posix(): p for p in goi.rglob("*") if p.is_file()}
        for t in set(g.ten_part()) - set(co):
            g.xoa(t)
        for t, p in sorted(co.items()):
            b = p.read_bytes()
            if not g.co(t) or b != g.doc(t):
                g.ghi(t, b)
                if t.endswith((".xml", ".rels")):
                    g.cay(t)                            # đọc thử, hỏng XML thì dừng ở đây
        g.doi_slide = True
        return g.luu(dich, ghi_de)


def chay(ham):
    """Bọc hàm main: in tiếng Việt đúng trên Windows, báo lỗi gọn thay vì in cả đống traceback."""
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, "reconfigure"):
            f.reconfigure(encoding="utf-8", errors="replace")
    try:
        sys.exit(ham())
    except LoiStory as e:
        print("LỖI: %s" % e)
        sys.exit(2)
    except FileNotFoundError as e:
        print("LỖI: không thấy %s" % (e.filename or e))
        sys.exit(2)
    except PermissionError as e:
        print("LỖI: không có quyền đọc hoặc ghi %s (file đang mở ở chương trình khác?)" % (e.filename or e))
        sys.exit(2)


def main():
    ap = argparse.ArgumentParser(description="Giải nén và đóng gói file .story để sửa XML bằng tay")
    sp = ap.add_subparsers(dest="lenh", required=True)
    x = sp.add_parser("giai-nen")
    x.add_argument("story")
    x.add_argument("viec")
    x = sp.add_parser("dong-goi")
    x.add_argument("viec")
    x.add_argument("dich")
    x.add_argument("--ghi-de", action="store_true")
    a = ap.parse_args()
    if a.lenh == "giai-nen":
        print("Đã giải nén vào %s" % giai_nen(a.story, a.viec))
    else:
        dong_goi(a.viec, a.dich, a.ghi_de)
    return 0


if __name__ == "__main__":
    chay(main)
