#!/usr/bin/env python3
"""Lấy mốc thời gian từ lời giảng: điền giây hiện cho từng vật, chỉ ra chỗ đọc lặp hoặc đọc khác kịch bản, viết phụ đề.

    python moc_audio.py --audio THU_MUC                        rà cả thư mục trước khi lập kế hoạch: nghe được gì, ở giây nào
    python moc_audio.py ke_hoach.json                          đổi cau_moc của từng vật thành bat_dau, ghi thẳng vào kế hoạch
    python moc_audio.py ke_hoach.json --story bai_co_audio.story
    python moc_audio.py --cat Slide1.mp3 11.35 18.40           cắt bỏ một đoạn, có sao lưu (chỉ làm khi người dùng đồng ý)
    python moc_audio.py --sang-mp3 THU_MUC                     đổi wav, m4a, ogg sang MP3 (cần ffmpeg)

Lời đọc lấy ở đâu, theo thứ tự:
  1. --story: một file .story đã chèn các audio này. Storyline tự nghe và ghi mốc từng từ khi chèn audio, nên máy không cần cài gì.
     Cách làm: mở file .story trống, kéo mọi MP3 vào một slide, chờ thông báo tạo phụ đề xong, lưu.
  2. Phụ đề .vtt hoặc .srt cùng tên, nằm cạnh audio (mốc từng câu, từng từ nội suy, sai số chừng 0,3 giây).
  3. sherpa-onnx với mô hình tiếng Việt do cai_dat.sh tải (60 MB, chạy ngoại tuyến).
  4. faster-whisper, nếu máy đã cài (pip install faster-whisper, lần đầu cần mạng để tải mô hình khoảng 500 MB).
     Nghe bằng CPU mất chừng hai phần ba thời lượng audio; nghe xong được nhớ lại, chạy lần sau không phải nghe nữa.

Trong kế hoạch, mỗi slide có "audio" và "loi_thoai"; mỗi vật có một trong các trường:
    "cau_moc": "vài từ trong lời thoại"    hiện khi giảng tới cụm này (thêm #2 nếu lấy lần nhắc thứ hai)
    "cau_moc": ["cụm 1", "cụm 2"]          từng đoạn của khung chữ, hoặc từng hàng của bảng, hiện theo từng cụm
    "theo": "id khác"                      hiện cùng lúc với vật kia
    "het_khi": "id khác"                   biến mất khi vật kia hiện ra
Mã thoát: 0 là xong (vẫn có thể có dòng CẦN XEM), 1 là có audio hỏng, nhầm audio hoặc cụm mốc không tìm thấy, 2 là có audio chưa có lời đọc.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
from functools import lru_cache
from pathlib import Path

from bo_cuc import danh_so
from story_io import ds_slide, Goi, LoiStory, chay, md5

SOM = 250          # hiện sớm hơn lời giảng 0,25 giây để hiệu ứng 0,5 giây chạy xong đúng lúc
DUOI = (".mp3", ".wav", ".m4a", ".ogg", ".aac", ".wma", ".flac")

# ================================================================ so từ
DOC = {"ω": "omega", "φ": "phi", "ϕ": "phi", "π": "pi", "Δ": "delta", "δ": "delta", "λ": "lamda", "α": "alpha", "β": "beta",
       "γ": "gamma", "θ": "teta", "μ": "muy", "ρ": "rô", "Ω": "ôm", "=": "bằng", "+": "cộng", "\u2212": "trừ", "×": "nhân",
       "⋅": "nhân", "±": "cộng trừ", "≈": "xấp xỉ", "√": "căn", "²": "bình phương", "³": "lập phương", "%": "phần trăm", "°": "độ",
       "₀": "không", "₁": "một", "₂": "hai", "₃": "ba"}
SO = "không một hai ba bốn năm sáu bảy tám chín".split()


def doc_so(t):
    """Đổi chữ số sang cách đọc, để '20' và 'hai mươi' so được với nhau."""
    if len(t) > 9 or (len(t) > 1 and t[0] == "0"):
        return [SO[int(c)] for c in t]
    n, ra = int(t), []
    for bac, ten in ((10 ** 6, "triệu"), (1000, "nghìn")):
        if n >= bac:                                   # 1945: một nghìn chín trăm bốn mươi lăm
            du = n % bac
            ra = doc_so(str(n // bac)) + [ten]
            if 0 < du < bac // 10:                     # 2005: hai nghìn không trăm linh năm
                return ra + (["không", "trăm"] + (["linh"] if du < 10 else []) if bac == 1000 else []) + doc_so(str(du))
            return ra + (doc_so(str(du)) if du else [])
    if n >= 100:
        ra += [SO[n // 100], "trăm"]
        if 0 < n % 100 < 10:
            return ra + ["linh", SO[n % 10]]
        n %= 100
        if not n:
            return ra
    if n >= 10:
        ra += ["mười"] if n < 20 else [SO[n // 10], "mươi"]
        n %= 10
        return ra + ([] if not n else ["lăm"] if n == 5 else [SO[n]])
    return ra + [SO[n]]


def tach_tu(s):
    """Chuỗi chữ thành dãy từ theo cách đọc, viết thường."""
    s = re.sub(r"[$*]", " ", unicodedata.normalize("NFC", s))
    s = re.sub(r"(?<![\d.,])\d{1,3}(?:\.\d{3})+(?![\d]|[.,]\d)", lambda m: m.group().replace(".", ""), s)      # 10.000 là một số
    s = "".join(" %s " % DOC[c] if c in DOC else c for c in s)
    ra = []
    for w in re.findall(r"[^\W_]+", s.lower()):
        ra += doc_so(w) if re.fullmatch(r"[0-9]+", w) else [w]
    return ra


@lru_cache(None)
def phien_am(w):
    """Bỏ dấu và gộp các phụ âm đọc giống nhau (dao, giao), vì máy nghe hay ghi lẫn."""
    w = "".join(c for c in unicodedata.normalize("NFD", w) if not unicodedata.combining(c))
    w = re.sub(r"^(gi(?=[aeouy])|r)", "d", w)
    return re.sub(r"^tr", "ch", re.sub(r"^s", "x", w)).replace("y", "i")


@lru_cache(200000)
def giong(a, b):
    """1 là trùng, 0,9 là đọc gần như nhau, thấp dần theo số chữ cái khác nhau."""
    if a == b:
        return 1.0
    a, b = phien_am(a), phien_am(b)
    if a == b:
        return 0.9
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        truoc, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            truoc, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, truoc + (x != y))
    return 0.85 * (1 - d[-1] / max(len(a), len(b), 1))


def canh_hang(A, B):
    """Canh hai dãy từ (quy hoạch động). Trả về {chỉ số trong A: chỉ số trong B}."""
    n, m, ho = len(A), len(B), -0.3
    S = [[j * ho for j in range(m + 1)]] + [[(i + 1) * ho] + [0.0] * m for i in range(n)]
    for i in range(1, n + 1):
        a, tr, cur = A[i - 1], S[i - 1], S[i]
        for j in range(1, m + 1):
            cur[j] = max(tr[j - 1] + 2 * giong(a, B[j - 1]) - 0.9, tr[j] + ho, cur[j - 1] + ho)
    ra, i, j = {}, n, m
    while i and j:
        if abs(S[i][j] - (S[i - 1][j - 1] + 2 * giong(A[i - 1], B[j - 1]) - 0.9)) < 1e-9:
            i, j = i - 1, j - 1
            ra[i] = j
        elif abs(S[i][j] - (S[i - 1][j] + ho)) < 1e-9:
            i -= 1
        else:
            j -= 1
    return ra


def tim_lap(ds, it=4, nhieu=60):
    """Đoạn đọc hai lần liền nhau, ưu tiên đoạn dài: [(vị trí, độ dài)]; bản thứ hai nằm ở vị trí + độ dài."""
    n, uv = len(ds), []
    for i in range(n - 2 * it + 1):
        for L in range(it, min(nhieu, (n - i) // 2) + 1):
            if giong(ds[i], ds[i + L]) >= 0.6 and giong(ds[i + L - 1], ds[i + 2 * L - 1]) >= 0.6 and \
                    sum(giong(ds[i + k], ds[i + L + k]) for k in range(L)) / L >= 0.82:
                uv.append((L, i))
    ra = []
    for L, i in sorted(uv, key=lambda x: (-x[0], x[1])):
        if all(i + 2 * L <= a or i >= a + 2 * M for a, M in ra):
            ra.append((i, L))
    return sorted(ra)


# ================================================================ âm thanh
def can(ten):
    if not shutil.which(ten):
        raise LoiStory("Không thấy %s. Windows cài bằng: winget install Gyan.FFmpeg, rồi mở lại terminal" % ten)


def do_dai_ms(f):
    f = Path(f)
    if f.suffix.lower() == ".mp3":
        from story_vat import do_mp3
        try:
            return do_mp3(f.read_bytes())["ms"]
        except LoiStory:
            return None
    can("ffmpeg")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(f)], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r)
    return round((int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])) * 1000) if m else None


def khoang_lang(f):
    """Các khoảng lặng [(bắt đầu, kết thúc)], để chỉnh mốc cho sát. Máy không có ffmpeg thì bỏ qua."""
    if not shutil.which("ffmpeg"):
        return []
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-af", "silencedetect=n=-35dB:d=0.2", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    a = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r)]
    b = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", r)]
    return list(zip(a, b + [None] * (len(a) - len(b))))


# ================================================================ lời đọc lấy ở đâu
class LoiDoc:
    """tu: [(chữ, bắt đầu, kết thúc)], cau: [(bắt đầu, kết thúc, câu)]; giây tính từ đầu file audio."""

    def __init__(self, tu, nguon, chinh, cau=None):
        self.tu, self.nguon, self.chinh = [x for x in tu if tach_tu(x[0])], nguon, chinh
        self.cau = cau or chia_cau(self.tu)

    def am(self):
        ra = []
        for c, a, b in self.tu:
            ds = tach_tu(c)
            for i, t in enumerate(ds):
                k = (b - a) / len(ds)
                ra.append((t, a + i * k, a + (i + 1) * k))
        return ra


def tu_story(tep):
    """{md5 hoặc tên file viết thường: LoiDoc} của mọi audio mà Storyline đã nghe."""
    from story_vat import ban_ghi_media, con, loi_cua_audio
    ra = {}
    with Goi(tep) as goi:
        cc = {}                                             # phụ đề có khi chỉ khai ở vật âm thanh trên slide, không khai ở bản ghi audio
        for s in ds_slide(goi):
            for e in goi.cay(s.part).iter("sound"):
                p = con(e, "sndProps")
                if p is not None and p.get("ccG"):
                    cc[(e.get("assetG") or "").lower()] = p.get("ccG")
        for x, ma in ban_ghi_media(goi).values():
            if x.tag != "audio":
                continue
            tu, cau, chinh = loi_cua_audio(goi, x, cc.get((x.get("g") or "").lower(), ""))
            if tu:
                d = LoiDoc(tu, "Storyline", chinh, cau)
                goc = con(con(x, "md5Checksum"), "source")
                for k in (ma, (goc.text or "").strip().lower() if goc is not None else "", Path(x.get("displayName") or "?").stem.lower()):
                    if k and (k not in ra or chinh and not ra[k].chinh):
                        ra[k] = d
    return ra


_may = {}


def giai_ma(f):
    """Âm thanh thành dãy số 16 kHz một kênh. Tự làm để không phụ thuộc phiên bản PyAV mà faster-whisper kéo theo."""
    import numpy as np
    if shutil.which("ffmpeg"):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True)
        if r.returncode:
            raise LoiStory(r.stderr.decode("utf-8", "replace").strip()[:300])
        return np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768
    import av
    ra, doi = [], av.AudioResampler(format="s16", layout="mono", rate=16000)
    with av.open(str(f)) as t:
        for khung in t.decode(t.streams.audio[0]):
            ra += [x.to_ndarray().reshape(-1) for x in doi.resample(khung)]
        ra += [x.to_ndarray().reshape(-1) for x in doi.resample(None)]
    return np.concatenate(ra).astype(np.float32) / 32768


def tu_whisper(f, model, ngon_ngu, gpu):
    """Nghe bằng faster-whisper, kết quả giữ trong thư mục tạm để lần sau khỏi nghe lại. None nếu máy chưa cài."""
    ma = hashlib.md5(Path(f).read_bytes()).hexdigest()
    kho = Path(tempfile.gettempdir()) / "storyline_nghe" / ("%s_%s_%s.json" % (ma, model.replace("/", "_"), ngon_ngu))
    if kho.is_file():
        return LoiDoc([tuple(x) for x in json.loads(kho.read_text(encoding="utf-8"))], "faster-whisper " + model, True)
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None
    if model not in _may:
        print("Đang nạp mô hình nghe '%s' (lần đầu sẽ tải về)..." % model, flush=True)
        os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
        try:
            _may[model] = WhisperModel(model, device="cuda" if gpu else "cpu", compute_type="float16" if gpu else "int8")
        except Exception as e:
            raise LoiStory("Không nạp được mô hình nghe: %s\nCần mạng ở lần đầu. Nếu tên người dùng Windows có dấu, đặt biến môi trường HF_HOME sang "
                           "thư mục không dấu (ví dụ D:\\hf) rồi chạy lại" % e)
    try:
        doan, _ = _may[model].transcribe(giai_ma(f), language=ngon_ngu, word_timestamps=True, condition_on_previous_text=False, vad_filter=True)
        tu = [(w.word.strip(), round(w.start, 3), round(w.end, 3)) for d in doan for w in d.words or []]
    except Exception as e:
        raise LoiStory("Không nghe được %s: %s" % (Path(f).name, e))
    kho.parent.mkdir(exist_ok=True)
    kho.write_text(json.dumps(tu, ensure_ascii=False), encoding="utf-8")
    return LoiDoc(tu, "faster-whisper " + model, True)


def mo_hinh_sherpa():
    """Thư mục mô hình nghe tiếng Việt của sherpa-onnx, do cai_dat.sh tải về. None nếu chưa có."""
    goc = [os.environ.get("MO_HINH_NGHE", ""), str(Path.home() / ".cache" / "pptx-to-story" / "nghe-tieng-viet")]
    return next((Path(d) for d in goc if d and (Path(d) / "tokens.txt").is_file()), None)


def tu_sherpa(f):
    """Nghe tiếng Việt ngoại tuyến bằng sherpa-onnx (nhanh hơn thời gian thật chừng 50 lần trên CPU). None nếu chưa cài."""
    d = mo_hinh_sherpa()
    if d is None:
        return None
    try:
        import numpy as np
        import sherpa_onnx
    except ImportError:
        return None
    ma = hashlib.md5(Path(f).read_bytes()).hexdigest()
    kho = Path.home() / ".cache" / "pptx-to-story" / "da_nghe" / (ma + ".json")
    if kho.is_file():
        return LoiDoc([tuple(x) for x in json.loads(kho.read_text(encoding="utf-8"))], "sherpa-onnx", True)
    if "sherpa" not in _may:
        tep = lambda x: next(p.name for p in sorted(d.glob(x + "*.onnx"), key=lambda p: "int8" not in p.name))
        cu, f = os.getcwd(), Path(f).resolve()
        os.chdir(d)                                     # chỉ đưa tên file: tên người dùng Windows có dấu thì thư viện không mở được đường dẫn đầy đủ
        try:
            _may["sherpa"] = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=tep("encoder"), decoder=tep("decoder"), joiner=tep("joiner"),
                                                                           tokens="tokens.txt", num_threads=min(4, os.cpu_count() or 1))
        finally:
            os.chdir(cu)
    x, n = giai_ma(f), 1600                             # khung 0,1 giây; cắt ở chỗ lặng nhất trong khoảng 8 đến 20 giây
    e = np.array([np.sqrt((x[i:i + n] ** 2).mean() + 1e-12) for i in range(0, len(x), n)])
    cat, tu = [0], []
    while len(e) - cat[-1] > 200:
        a = cat[-1] + 80
        cat.append(a + int(np.argmin(np.convolve(e, np.ones(3) / 3, "same")[a:cat[-1] + 200])))
    for a, b in zip(cat, cat[1:] + [len(e)]):
        s = _may["sherpa"].create_stream()
        s.accept_waveform(16000, np.concatenate([x[a * n:b * n], np.zeros(4800, np.float32)]))
        _may["sherpa"].decode_stream(s)
        dau = len(tu)
        for t, z in zip(s.result.tokens, s.result.timestamps):
            z = min(z + a / 10, b / 10)
            if t[:1] in "\u2581 " or len(tu) == dau:
                tu.append([t.strip("\u2581 "), z, z])
            else:
                tu[-1][0] += t
                tu[-1][2] = z
    for i, w in enumerate(tu):                         # mô hình chỉ cho giờ bắt đầu của âm: kéo cuối từ tới gần từ sau
        w[2] = round(min(w[2] + 0.25, tu[i + 1][1] if i + 1 < len(tu) else len(x) / 16000), 3)
        w[1], w[2] = round(w[1], 3), max(w[2], round(w[1] + 0.02, 3))
    kho.parent.mkdir(parents=True, exist_ok=True)
    kho.write_text(json.dumps(tu, ensure_ascii=False), encoding="utf-8")
    return LoiDoc([tuple(w) for w in tu], "sherpa-onnx", True)


def lay_loi(f, story, a, phu_de=None):
    from story_vat import doc_phu_de, tu_trong_cau
    f = Path(f)
    d = story.get(md5(f.read_bytes())) or story.get(f.stem.lower())
    if d:
        return d
    if not a.nghe_may:
        for p in [Path(phu_de)] if phu_de else [f.with_suffix(".vtt"), f.with_suffix(".srt")]:
            if p.is_file():
                cau = doc_phu_de(p.read_text(encoding="utf-8-sig", errors="replace"))
                if cau:
                    return LoiDoc(tu_trong_cau(cau), "phụ đề " + p.name, False, cau)
    return (tu_sherpa(f) if a.ngon_ngu == "vi" else None) or tu_whisper(f, a.model, a.ngon_ngu, a.gpu)


# ================================================================ xử lý một slide
def moc_cat(tu, i, het):
    """Điểm cắt nằm giữa khoảng nghỉ ngay trước từ thứ i."""
    if i <= 0:
        return 0.0
    if i >= len(tu):
        return het
    return round((tu[i - 1][2] + tu[i][1]) / 2, 2)


def noi(tu, i, j):
    return " ".join(t for t, _, _ in tu[i:j])


def soi_lap(tu, het_ms, A=None):
    """Đoạn đọc lặp. Có kịch bản thì đoạn mà kịch bản cũng viết hai lần sẽ được bỏ qua."""
    ds, ra = [t for t, _, _ in tu], []
    khop = set(canh_hang(A, ds).values()) if A else set()
    for i, L in tim_lap(ds, 4 if A else 6):
        if A and sum(k in khop for k in range(i, i + 2 * L)) >= 1.5 * L:
            continue                                  # cả hai lần đều có chỗ trong kịch bản
        ra.append({"loai": "đọc lặp", "tu": moc_cat(tu, i + L, het_ms / 1000), "den": moc_cat(tu, i + 2 * L, het_ms / 1000),
                   "nghe": noi(tu, i + L, i + 2 * L), "_i": i + L, "_L": L})
    return ra


def cum(ds, it=4):
    """Gom chỉ số liền nhau thành từng đoạn dài ít nhất `it` từ."""
    ra = []
    for x in ds:
        if ra and x == ra[-1][1]:
            ra[-1][1] = x + 1
        else:
            ra.append([x, x + 1])
    return [(a, b) for a, b in ra if b - a >= it]


def loi_thoai_cua(s):
    v = s.get("loi_thoai") or ""
    return "\n".join(v) if isinstance(v, list) else v


def khac_kich_ban(loi, A, B, khop, tot, het):
    """So lời nghe được với kịch bản, trả về các chỗ đáng nghe lại."""
    nghi, dung = [], set(khop.values())
    for a, b in cum([j for j in range(len(B)) if j not in dung]):
        nghi.append({"loai": "đọc thừa so với kịch bản", "tu": moc_cat(B, a, het), "den": moc_cat(B, b, het), "nghe": noi(B, a, b)})
    for a, b in cum([i for i in range(len(A)) if i not in khop]):
        j = max([khop[k] for k in khop if k < a], default=-1)
        t = B[j][2] if j >= 0 else 0.0
        nghi.append({"loai": "thiếu so với kịch bản", "tu": round(t, 2), "den": round(t, 2), "kich_ban": " ".join(A[a:b])})
    cau, a = [], 0                                    # cả câu nghe khác hẳn: thường là đọc nhầm hoặc đọc sai câu
    for c in re.split(r"[.!?…]+(?=\s|$)|\n", loi):
        b = a + len(tach_tu(c))
        co = [i for i in range(a, b) if i in khop]
        if b - a >= 4 and co and sum(giong(A[i], B[khop[i]][0]) for i in co) / (b - a) < 0.4:
            cau.append((a, b))
            nghi.append({"loai": "cả câu nghe khác kịch bản", "tu": round(B[khop[co[0]]][1], 2), "den": round(B[khop[co[-1]]][2], 2),
                         "nghe": noi(B, khop[co[0]], khop[co[-1]] + 1), "kich_ban": c.strip()})
        a = b
    xau = [i for i in sorted(khop) if i not in tot and not any(x <= i < y for x, y in cau)]
    dai = cum(xau)
    le = [(B[khop[i]][1], "%s nghe thành %s" % (A[i], B[khop[i]][0])) for i in xau if not any(a <= i < b for a, b in dai)]
    mat = [i for i in range(len(A)) if i not in khop]
    for i in mat:                                     # một từ sai cũng có thể đổi nghĩa: dương thành âm
        if not any(a <= i < b for a, b in cum(mat) + cau):
            le.append((B[max([khop[k] for k in khop if k < i], default=0)][2], "không nghe thấy " + A[i]))
    if le:
        le.sort()
        nghi.append({"loai": "từ lẻ nghe khác (có khi do máy nghe nhầm)", "tu": round(le[0][0], 2), "den": round(le[-1][0], 2),
                     "nghe": ", ".join("%s (%.1f)" % (c, t) for t, c in le[:12])})
    for a, b in dai:
        nghi.append({"loai": "đọc khác kịch bản", "tu": round(B[khop[a]][1], 2), "den": round(B[khop[b - 1]][2], 2),
                     "nghe": noi(B, khop[a], khop[b - 1] + 1), "kich_ban": " ".join(A[a:b])})
    return nghi


def xu_ly(s, tu, het_ms, lang):
    """Điền bat_dau cho các vật của một slide. Trả về (chỗ cần xem, lời đọc đã bỏ đoạn lặp, bảng khớp với kịch bản)."""
    from bo_cuc import noi_moc
    loi = loi_thoai_cua(s)
    A = tach_tu(loi)
    nghi = soi_lap(tu, het_ms, A)
    bo = {k for n in nghi for k in range(n["_i"], n["_i"] + n["_L"])}
    B = [t for i, t in enumerate(tu) if i not in bo]
    khop = canh_hang(A, [t for t, _, _ in B]) if A else {}
    tot = {i: j for i, j in khop.items() if giong(A[i], B[j][0]) >= 0.5}
    if A and len(tot) >= 0.5 * len(A):
        nghi += khac_kich_ban(loi, A, B, khop, tot, het_ms / 1000)
    elif A:
        nghi.append({"loai": "lời nghe được không giống loi_thoai của slide (khớp %d%%), có thể gắn nhầm audio" % round(100 * len(tot) / len(A)), "tu": 0,
                     "den": het_ms / 1000, "nghe": noi(B, 0, 25) + ("..." if len(B) > 25 else ""), "_lac": True, "_loi": True})
        for v in s.get("doi_tuong", []):               # nhầm audio thì mốc nào cũng sai, thà để trống
            if v.get("cau_moc"):
                v.pop("bat_dau", None)
                v.pop("do_khop", None)
        s["audio_ms"] = het_ms
        return nghi, B, khop

    def tim(cau, sau=None):
        cau, _, lan = cau.partition("#")
        C, lan = tach_tu(cau), int(lan) if lan.strip().isdigit() else 1
        goc = A or [t for t, _, _ in B]
        diem = [(sum(giong(C[k], goc[i + k]) for k in range(len(C))) / len(C), i) for i in range(len(goc) - len(C) + 1)] if C else []
        cao = max((d for d, _ in diem), default=0)
        if cao < 0.6:
            return None
        vi = [i for d, i in diem if d >= max(0.6, cao - 0.05)]
        if sau is not None and lan == 1:              # đoạn sau của cùng một khung thì tìm sau đoạn trước
            vi = [i for i in vi if (gio(i, len(C)) or (0,))[0] > sau] or vi
        i = vi[min(lan, len(vi)) - 1]
        r = gio(i, len(C))
        return r and (r[0], r[1] if A else cao, len(vi) if lan == 1 and sau is None else 1)

    def gio(i, dai):
        """Giây đọc tới từ thứ i của kịch bản (hoặc của lời nghe được, khi không có kịch bản)."""
        if not A:
            return B[i][1], 1.0
        k = next((k for k in range(i, min(len(A), i + dai + 6)) if k in khop), None)
        if k is None or not any(x in tot for x in range(max(0, i - 4), min(len(A), i + dai + 4))):
            return None
        j = khop[k]
        t = max(B[j][1] - 0.22 * (k - i), B[j - 1][2] if j else 0.0)
        # Giờ của máy nghe lệch vài phần mười giây. Ngay trước cụm này có khoảng lặng thì lấy đúng lúc khoảng lặng dứt.
        truoc = B[khop[i - 1]][2] if i - 1 in khop else (B[j - 1][2] if j else 0.0)
        gan = [b for a, b in lang if b is not None and abs(b - t) <= 0.8 and a >= truoc - 0.3 and b <= B[j][2]]
        t = min(gan, key=lambda b: abs(b - t)) if gan else t
        cs = range(max(0, i - 2), min(len(A), i + dai + 4))
        return t, sum(c in tot for c in cs) / len(cs)

    for v in s.get("doi_tuong", []):
        ten = v.get("id") or str(v.get("text", ""))[:20]
        if not v.get("cau_moc"):
            continue
        nhieu = isinstance(v["cau_moc"], list)
        ra, khop_ds, sau = [], [], None
        for c in v["cau_moc"] if nhieu else [v["cau_moc"]]:
            if not c:
                ra.append(ra[-1] if ra else 0)        # để trống: hiện cùng lúc với đoạn trước
                continue
            r = tim(c, sau)
            if r is None:
                nghi.append({"loai": "không tìm được mốc", "tu": 0, "den": 0, "nghe": "%s: '%s'" % (ten, c), "_loi": True})
                ra = None
                break
            ra.append(max(0, round(r[0] * 1000) - SOM))
            khop_ds.append(r[1])
            sau = r[0] if nhieu else None
            if r[1] < 0.5:
                nghi.append({"loai": "mốc chưa chắc, cần nghe lại", "tu": round(r[0], 2), "den": round(r[0], 2), "nghe": "%s: '%s'" % (ten, c)})
            if r[2] > 1:
                nghi.append({"loai": "cụm mốc xuất hiện %d lần, đang lấy lần đầu" % r[2], "tu": round(r[0], 2), "den": round(r[0], 2),
                             "nghe": "%s: '%s' (thêm #2 nếu muốn lần sau)" % (ten, c)})
        v.pop("bat_dau", None)
        v.pop("do_khop", None)
        if ra:
            v["bat_dau"] = ra if nhieu else ra[0]
            v["do_khop"] = round(min(khop_ds), 2) if khop_ds else 1
    noi_moc(s)
    s["audio_ms"] = het_ms
    return nghi, B, khop


# ================================================================ phụ đề
def gio_tung_tu(loi, B, khop):
    """Gán giờ cho từng từ của kịch bản: [(chữ kèm dấu câu, bắt đầu, kết thúc)]."""
    W, k = [], 0
    for w in re.sub(r"[$*]", "", re.sub(r"<br\s*/?>", " ", loi)).split():
        n = len(tach_tu(w))
        co = [B[khop[i]] for i in range(k, k + n) if i in khop]
        W.append([w, co[0][1] if co else None, co[-1][2] if co else None])
        k += n
    i = 0
    while i < len(W):                                 # từ không khớp thì chia đều khoảng giữa hai từ đã có giờ
        if W[i][1] is not None:
            i += 1
            continue
        j = i
        while j < len(W) and W[j][1] is None:
            j += 1
        a = W[i - 1][2] if i else max(0.0, (W[j][1] if j < len(W) else 0) - 0.25 * (j - i))
        b = W[j][1] if j < len(W) else a + 0.25 * (j - i)
        for x in range(i, j):
            W[x][1:] = [a + (b - a) * (x - i) / (j - i), a + (b - a) * (x - i + 1) / (j - i)]
        i = j
    truoc = 0.0
    for w in W:
        w[1] = max(w[1], truoc)
        w[2] = max(w[2], w[1] + 0.01)
        truoc = w[2]
    return [tuple(w) for w in W]


def chia_cau(tu, dai=84):
    """Gom từ thành câu phụ đề: ngắt ở dấu câu, chỗ nghỉ dài, hoặc khi quá dài."""
    ra, cur = [], []
    for i, (c, a, b) in enumerate(tu):
        cur.append((c, a, b))
        n = sum(len(x[0]) + 1 for x in cur)
        nghi = tu[i + 1][1] - b if i + 1 < len(tu) else 9
        if c[-1:] in ".!?…;:" and nghi > 0.1 or nghi > 0.7 or c[-1:] == "," and n > 30 or n > dai:
            ra.append((cur[0][1], cur[-1][2], " ".join(x[0] for x in cur)))
            cur = []
    return ra


def ghi_vtt(cau):
    g = lambda t: "%02d:%02d:%06.3f" % (t // 3600, t % 3600 // 60, t % 60)
    return "WEBVTT\n\n" + "\n".join("%d\n%s --> %s\n%s\n" % (i, g(a), g(max(b, a + 0.3)), c) for i, (a, b, c) in enumerate(cau))


def viet_phu_de(thu_muc, ten, loi, d, B, khop):
    """Viết phu_de/<tên>.vtt và mốc từng từ <tên>.json; dung_story.py tự gắn vào audio. Chữ lấy theo kịch bản nếu có."""
    tu = gio_tung_tu(loi, B, khop) if loi.strip() else d.tu
    thu_muc.mkdir(exist_ok=True)
    (thu_muc / (ten + ".vtt")).write_text(ghi_vtt(chia_cau(tu) if loi.strip() else d.cau), encoding="utf-8", newline="\n")
    j = thu_muc / (ten + ".json")
    if d.chinh:
        j.write_text(json.dumps([[re.sub(r"^\W+|\W+$", "", c) or c, round(a, 3), round(b, 3)] for c, a, b in tu if tach_tu(c)], ensure_ascii=False), encoding="utf-8")
    elif j.exists():
        j.unlink()


# ================================================================ cắt, đổi định dạng
def cat_audio(f, a, b):
    """Bỏ đoạn a..b (giây), không mã hoá lại. File gốc chuyển vào _sao_luu cạnh đó."""
    can("ffmpeg")
    f = Path(f)
    truoc = do_dai_ms(f)
    if truoc is None or not 0 <= a < b <= truoc / 1000 + 0.05:
        raise LoiStory("Đoạn cần cắt %.2f đến %.2f không nằm trong %s (%.2f giây)" % (a, b, f.name, (truoc or 0) / 1000))
    luu = f.parent / "_sao_luu"
    luu.mkdir(exist_ok=True)
    goc = luu / ("%s_%s%s" % (f.stem, time.strftime("%Y%m%d-%H%M%S"), f.suffix))
    shutil.copy2(f, goc)
    p1, p2, ds, ra = (luu / ("_tam_%s" % x) for x in ("1" + f.suffix, "2" + f.suffix, "ds.txt", "ra" + f.suffix))
    chay_ff = lambda *x: subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, x)], check=True)
    try:
        manh = []
        if a > 0.02:
            chay_ff("-i", goc, "-t", a, "-c", "copy", p1)
            manh.append(p1)
        if b < truoc / 1000 - 0.02:
            chay_ff("-ss", b, "-i", goc, "-c", "copy", p2)
            manh.append(p2)
        ds.write_text("".join("file '%s'\n" % x.name for x in manh), encoding="utf-8")
        chay_ff("-f", "concat", "-i", ds, "-c", "copy", ra)
        shutil.copyfile(ra, f)
    finally:
        for x in (p1, p2, ds, ra):
            if x.exists():
                x.unlink()
    sau = do_dai_ms(f)
    print("%s: %.2f giây -> %.2f giây (bỏ %.2f). Bản gốc: %s" % (f.name, truoc / 1000, sau / 1000, b - a, goc))
    if abs(truoc - sau - (b - a) * 1000) > 120:
        print("  CẢNH BÁO: độ dài sau khi cắt lệch hơn 0,12 giây, nghe lại chỗ nối")


def sang_mp3(d):
    can("ffmpeg")
    for f in sorted(Path(d).iterdir()):
        ra = f.with_suffix(".mp3")
        if f.suffix.lower() in DUOI[1:] and not ra.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-b:a", "128k", str(ra)], check=True)
            print("%s -> %s" % (f.name, ra.name))


# ================================================================ lệnh
def in_nghi(nghi):
    for n in nghi:
        print("  CẦN XEM %.2f đến %.2f giây, %s: %s%s" % (n["tu"], n["den"], n["loai"], n.get("nghe", ""),
              " | kịch bản: " + n["kich_ban"] if n.get("kich_ban") else ""))


def in_moc(s):
    for v in s.get("doi_tuong", []):
        b = v.get("bat_dau")
        if b is not None:
            print("  %-16s hiện lúc %s giây%s%s" % (v.get("id", ""), " / ".join("%.2f" % (x / 1000) for x in b) if isinstance(b, list) else "%.2f" % (b / 1000),
                  ", biến mất lúc %.2f" % (v["ket_thuc"] / 1000) if v.get("ket_thuc") else "", ", độ khớp %.2f" % v["do_khop"] if "do_khop" in v else ""))


def slide_giong_hon(kh, s, tu):
    """Audio lạc: tìm slide có loi_thoai giống lời nghe được nhất."""
    nghe = set(t for t, _, _ in tu)
    diem = [(len(nghe & set(tach_tu(loi_thoai_cua(x)))) / max(1, len(set(tach_tu(loi_thoai_cua(x))))), x.get("so")) for x in kh["slide"]
            if x is not s and loi_thoai_cua(x).strip()]
    return max(diem)[1] if diem and max(diem)[0] > 0.6 else None


def main():
    ap = argparse.ArgumentParser(description="Lấy mốc thời gian từ lời giảng", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("\n", 1)[1])
    ap.add_argument("ke_hoach", nargs="?")
    ap.add_argument("--audio", help="thư mục audio, hoặc một file")
    ap.add_argument("--story", help="file .story mà Storyline đã nghe các audio này")
    ap.add_argument("--ra", help="ghi kế hoạch ra file khác (mặc định ghi vào chính nó)")
    ap.add_argument("--nghe-may", action="store_true", help="bỏ qua phụ đề có sẵn, nghe lại bằng faster-whisper")
    ap.add_argument("--model", default="small", help="small, medium, large-v3-turbo (càng lớn càng đúng, càng chậm)")
    ap.add_argument("--ngon-ngu", default="vi")
    ap.add_argument("--gpu", action="store_true")
    ap.add_argument("--cat", nargs=3, metavar=("FILE", "TU", "DEN"))
    ap.add_argument("--sang-mp3", metavar="THU_MUC")
    a = ap.parse_args()
    if a.cat:
        return cat_audio(a.cat[0], float(a.cat[1].replace(",", ".")), float(a.cat[2].replace(",", ".")))
    if a.sang_mp3:
        return sang_mp3(a.sang_mp3)
    if not a.ke_hoach and not a.audio:
        ap.error("cần ke_hoach.json hoặc --audio")
    kh = None
    if a.ke_hoach:
        try:
            kh = json.loads(Path(a.ke_hoach).read_text(encoding="utf-8-sig"))
        except ValueError as e:
            raise LoiStory("%s không phải JSON hợp lệ: %s" % (a.ke_hoach, e))
        goc = Path(a.ke_hoach).resolve().parent
        cho = [Path(a.audio)] if a.audio else [goc / (kh.get("audio") or ""), goc]
        viec = [(s, next((d / s["audio"] for d in cho if (d / s["audio"]).is_file()), cho[0] / s["audio"])) for s in kh["slide"] if s.get("audio")]
        danh_so(kh)
    else:
        d = Path(a.audio)
        so = lambda p: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", p.name.lower())]
        viec = [(None, f) for f in ([d] if d.is_file() else sorted((f for f in d.iterdir() if f.suffix.lower() in DUOI), key=so))]
    story = tu_story(a.story) if a.story else {}
    khong_nghe, tong, loi = [], 0, 0
    for s, f in viec:
        dau = "slide %s, " % s.get("so") if s else ""
        ms = do_dai_ms(f) if f.is_file() else None
        if ms is None:
            print("LỖI %s%s" % (dau, "không thấy audio %s" % f if not f.is_file() else "%s không đọc được, file có thể hỏng" % f.name))
            tong += 1
            loi += 1
            continue
        pd = s.get("phu_de") if s and isinstance(s.get("phu_de"), str) else None
        d = lay_loi(f, story, a, Path(a.ke_hoach).resolve().parent / pd if pd else None)
        print("%s%s: %.2f giây%s" % (dau, f.name, ms / 1000, ", lời lấy từ %s%s" % (d.nguon, "" if d.chinh else " (mốc sai số chừng 0,3 giây)") if d else ""))
        if s is not None:
            s["audio_ms"] = ms
        if d is None:
            khong_nghe.append(f.name)
            print("  CHƯA CÓ LỜI ĐỌC nên chưa điền được mốc")
            continue
        if s is None:
            for x, y, c in d.cau:
                print("  %6.2f-%-6.2f %s" % (x, y, c))
            nghi = soi_lap(d.am(), ms)
        else:
            nghi, B, khop = xu_ly(s, d.am(), ms, khoang_lang(f))
            for n in nghi:
                k = slide_giong_hon(kh, s, B) if n.get("_lac") else None
                if k is not None:
                    n["loai"] += "; giống lời thoại của slide %s hơn" % k
            in_moc(s)
            if kh.get("phu_de") is not False and s.get("phu_de") is not False and not d.nguon.startswith("phụ đề") and not any(n.get("_lac") for n in nghi):
                viet_phu_de(Path(a.ra or a.ke_hoach).resolve().parent / "phu_de", f.stem, loi_thoai_cua(s), d, B, khop)
        in_nghi(nghi)
        tong += len(nghi)
        loi += sum(1 for n in nghi if n.get("_loi"))
    if kh:
        ra = Path(a.ra or a.ke_hoach)
        tam = ra.with_name(ra.name + ".tam")
        tam.write_text(json.dumps(kh, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tam, ra)
        print("Đã ghi mốc vào %s" % ra)
    print("%d audio, %d chỗ cần xem." % (len(viec), tong))
    if khong_nghe:
        print("\n%d audio chưa có lời đọc: %s\nChọn một cách rồi chạy lại:\n"
              "  - chèn các MP3 vào một file Storyline trống, chờ nó tạo phụ đề, lưu, rồi thêm --story file_đó.story (không phải cài gì)\n"
              "  - pip install faster-whisper (cần mạng lần đầu)\n  - để phụ đề .vtt hoặc .srt cùng tên cạnh audio\n"
              "Chưa làm được thì báo người dùng là chưa đồng bộ, đừng tự điền mốc theo khoảng lặng rồi nói là đã khớp." % (len(khong_nghe), ", ".join(khong_nghe[:8])))
        return 2
    return 1 if loi else 0


if __name__ == "__main__":
    chay(main)
