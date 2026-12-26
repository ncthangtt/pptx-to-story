#!/usr/bin/env python3
"""Đọc một file .story và in ra những gì có trong đó. Chỉ đọc, không sửa gì.

    python doc_story.py bai.story                       dàn ý cả bài: slide, chữ, font, mốc, nút
    python doc_story.py bai.story --slide 5,7           đầy đủ từng vật của slide 5 và 7
    python doc_story.py bai.story --slide 5 --loi       kèm lời giảng, mỗi câu ở giây thứ mấy
    python doc_story.py bai.story --json ra.json        toàn bộ dữ liệu dạng JSON

Số #0, #1... đứng đầu mỗi vật là cách gọi vật đó trong ke_hoach.json (thay, cua, xoa) và sua_story.py.
"""
import argparse
import collections
import html
import json
import re
from pathlib import Path

from story_io import Goi, chay, con, ds_slide, ten_the, tim_slide
from story_vat import (chu_o, o_bang, chu_cua, chu_de, dich_nhay, do_dai, ds_doan, ds_trigger, ds_vat, hieu_ung, hop_cua, huong_nut, khoi_cua, khung_slide,
                       kieu_chu, loi_giang, lop, moc, ten_font, ten_vat, tieu_de_player)

LOAI = {"textBox": "chữ", "pic": "ảnh", "sound": "âm thanh", "video": "video", "group": "nhóm", "rect": "hộp", "roundRect": "hộp bo góc", "btn": "nút",
        "oval": "tròn", "line": "đường", "arrow": "mũi tên", "linePath": "đường", "freeForm": "hình tự do", "importedVector": "hình vector"}
LENH = {"showSubSlide": "hiện lớp", "hideSubSlide": "ẩn lớp", "playMedia": "phát media", "exitProject": "thoát bài", "CompleteCourse": "tính hoàn thành"}


def giay(ms):
    return ("%.2f" % (ms / 1000)).rstrip("0").rstrip(".").replace(".", ",")


def la_cau_hoi(goc):
    """Slide câu hỏi chấm điểm có phần dữ liệu riêng (Form View) mà bộ script này không sửa."""
    return any("submit" in (d.get("action") or "").lower() or "submit" in (d.get("event") or "").lower() for _, _, d in ds_trigger(goc))


def la_nen(e, khung):
    l, t, r, b = hop_cua(e)
    return ten_the(e) == "pic" and r - l > 0.95 * khung[0] and b - t > 0.95 * khung[1]


def ghi_chu_cua(goc):
    """Phần Notes của slide."""
    t = con(goc, "note")
    if t is None or "<" not in (t.text or ""):
        return ""
    return re.sub(r"[\x00-\x08\x0b-\x1f\x7f\ufeff\u200b]", "", "".join(html.unescape(x) for x in re.findall(r'<Span[^>]*? Text="([^"]*)"', t.text))).strip()


def doc_slide(goi, s, ds, khung):
    """Mọi thứ trên một slide, dạng dict để in hoặc ghi JSON."""
    goc = goi.cay(s.part)
    cd, he_so = chu_de(goi, goc), 540 / khung[1]
    so = {x.g.lower(): x.so for x in ds}
    vi = next((i for i, x in enumerate(ds) if x.part == s.part), 0)
    truoc, sau = ds[vi - 1].g if vi else None, ds[vi + 1].g if vi + 1 < len(ds) else None
    lenh = {}
    for chu, _, d in ds_trigger(goc):
        dich = dich_nhay(d)
        if dich:
            n = "tới slide sau" if dich == "next" else "về slide trước" if dich == "prev" else "tới slide %s" % so[dich] if so.get(dich) else "tới slide ĐÃ MẤT"
            if ten_the(chu) not in ("sld", "sldLayer"):
                h = huong_nut(chu, d, khung[0], truoc, sau)
                n += {1: " [nút tới]", -1: " [nút lùi]"}.get(h, "")
        else:
            n = LENH.get(d.get("action"), d.get("action") or "?")
        if d.get("event") != "OnClick":
            n = "%s khi %s" % (n, d.get("event"))
        lenh.setdefault(chu.get("g"), []).append(n)
    ra = {"so": s.so, "ten": s.ten, "file": s.file, "canh": s.canh, "giay": do_dai(goc) / 1000, "cau_hoi": la_cau_hoi(goc), "vat": [],
          "ghi_chu": ghi_chu_cua(goc),
          "lenh": lenh.get(goc.get("g"), []), "loi_giang": [{k: v for k, v in x.items() if k != "vat"} for x in loi_giang(goi, s.part)]}
    for ten_lop, chua in lop(goc):
        vat = ds_vat(chua)
        nhom = {x.get("g"): "#%d" % i for i, x in enumerate(vat) if ten_the(x) == "group"}
        for i, e in enumerate(vat):
            b, d, het = moc(e)
            v = {"id": (ten_lop + ">" if ten_lop else "") + "#%d" % i, "loai": ten_the(e), "ten": ten_vat(e), "o": [round(x, 1) for x in hop_cua(e)],
                 "bat_dau": b, "ket_thuc": None if het else b + d, "nen": la_nen(e, khung), "trong_nhom": nhom.get(e.get("parentG")), "lenh": lenh.get(e.get("g"), []),
                 "hieu_ung": ["%s %s %s giây%s%s" % (x[0], x[1], str(round(x[2], 2)).replace(".", ","), ", từng đoạn" if x[3] else "",
                                                     "" if x[4] == "none" else ", hướng " + x[4]) for x in hieu_ung(e)]}
            if chu_cua(e).strip():
                k = kieu_chu(goi, e, cd, he_so)
                v.update(chu=chu_cua(e), font=k["font"], mau=k["mau"], can=k["can"])
                v["cac_font"] = sorted({ten_font(m["kieu"]["FontFamily"], cd) if m["kieu"].get("FontFamily") else k["font"]["ten"]
                                        for x in khoi_cua(e) for m in x["manh"] if m["chu"].strip()})
                if ds_doan(e):
                    v["moc_doan"] = [moc(x)[0] for x in ds_doan(e)]
            if ten_the(e) == "table":
                v["bang"] = [(h, c, chu_o(x)) for h, c, x in o_bang(e)]
            ra["vat"].append(v)
    return ra


def in_vat(v, rong=90):
    f = v.get("font")
    t = "%s→%s" % (giay(v["bat_dau"]), "hết" if v["ket_thuc"] is None else giay(v["ket_thuc"]))
    if v.get("moc_doan"):
        t = "từng đoạn: " + " / ".join(giay(x) for x in v["moc_doan"])
    dong = "  %-5s %-11s %-22s (%s)  %s" % (v["id"], LOAI.get(v["loai"], v["loai"]), v["ten"][:22], ", ".join("%g" % round(x) for x in v["o"]),
                                        "" if v["loai"] == "group" else t)
    if v["trong_nhom"]:
        dong += "  trong %s" % v["trong_nhom"]
    if v["nen"]:
        dong += "  [ảnh nền]"
    if f:
        dong += "  %s %g%s%s %s" % (f["ten"], f["pt"], " đậm" if f["dam"] else "", " nghiêng" if f["nghieng"] else "", v["mau"])
        them = [x for x in v["cac_font"] if x != f["ten"]]
        dong += " (+ %s)" % ", ".join(them) if them else ""
    if v["hieu_ung"]:
        dong += "  " + "; ".join(v["hieu_ung"])
    if v["lenh"]:
        dong += "  bấm: " + "; ".join(v["lenh"])
    print(dong)
    for h, c, t in v.get("bang") or []:
        print("        hàng %d cột %d: \"%s\"" % (h, c, t.replace("\n", " ⏎ ")))
    if v.get("chu"):
        c = v["chu"].replace("\n", " ⏎ ")
        print("        \"%s\"" % (c if len(c) <= rong or not rong else c[:rong] + "…"))


def in_slide(d, day_du, loi):
    print("\nSlide %s  %s  (%s giây)%s" % (d["so"], d["ten"] or "(chưa đặt tên)", str(round(d["giay"], 2)).replace(".", ","),
                                          "  [CÂU HỎI CHẤM ĐIỂM: chữ câu hỏi phải sửa trong Storyline]" if d["cau_hoi"] else ""))
    for x in d["loi_giang"]:
        print("  lời giảng: %s, từ %s đến %s giây, %s" % (x["ten"], giay(x["bat_dau"]), giay(x["bat_dau"] + x["dai"]),
              "có mốc từng từ" if x["chinh_xac"] else "có phụ đề" if x["cau"] else "không có phụ đề"))
    for v in d["vat"]:
        if day_du or v.get("chu") or v.get("bang") or v["lenh"] or v["loai"] in ("group", "video"):
            in_vat(v, 0 if day_du else 90)
    an = 0 if day_du else sum(1 for v in d["vat"] if not (v.get("chu") or v.get("bang") or v["lenh"] or v["loai"] in ("group", "video")))
    if an:
        print("  ... và %d vật không có chữ (ảnh, hộp, âm thanh); xem bằng --slide %s" % (an, d["so"]))
    if day_du and d["ghi_chu"]:
        print("  Notes: " + d["ghi_chu"].replace("\n", " ⏎ "))
    if loi:
        for x in d["loi_giang"]:
            for a, z, c in x["cau"]:
                print("    %7s  %s" % (giay(a * 1000), c))


def main():
    ap = argparse.ArgumentParser(description="Đọc nội dung file .story")
    ap.add_argument("story")
    ap.add_argument("--slide", help="số thứ tự hoặc tên slide, cách nhau dấu phẩy")
    ap.add_argument("--loi", action="store_true", help="in lời giảng kèm mốc giây")
    ap.add_argument("--json", metavar="FILE")
    a = ap.parse_args()
    with Goi(a.story) as goi:
        ds, khung = ds_slide(goi), khung_slide(goi)
        chon = [tim_slide(ds, x) for x in a.slide.split(",")] if a.slide else ds
        ban = next((x.text for x in (goi.cay("docProps/app.xml").iter() if goi.co("docProps/app.xml") else []) if ten_the(x) == "AppVersion"), "?")
        du = [doc_slide(goi, s, ds, khung) for s in chon]
        nh, tieu_de = len(ds_slide(goi, True)) - len(ds), tieu_de_player(goi)
    font = collections.Counter(f for d in du for v in d["vat"] for f in v.get("cac_font", []))
    print("%s: %d slide, khung %g x %g px, Storyline %s%s" % (Path(a.story).name, len(ds), khung[0], khung[1], ban, ", ngân hàng câu hỏi %d slide" % nh if nh else ""))
    print("Tiêu đề khung phát: %s" % (tieu_de or "(theo tên file)"))
    try:
        from bo_cuc import tim_font
        thieu = [t for t in font if tim_font(t).thay]
    except SystemExit:
        thieu = []
    print("Font đang dùng: %s%s" % (", ".join("%s (%d chỗ)" % x for x in font.most_common()) or "(không có chữ)", ". Máy này CHƯA CÀI: " + ", ".join(thieu) if thieu else ""))
    if a.json:
        Path(a.json).write_text(json.dumps({"khung": khung, "tieu_de": tieu_de, "slide": du}, ensure_ascii=False, indent=1), encoding="utf-8")
        print("Đã ghi %s" % a.json)
        return 0
    for d in du:
        in_slide(d, bool(a.slide), a.loi)
    return 0


if __name__ == "__main__":
    chay(main)
