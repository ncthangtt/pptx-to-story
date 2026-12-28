"""Soạn lời đọc cho thiết kế tạo giọng: phần 1 lời gốc, phần 2 lời đã chuẩn hoá cho AI đọc, kèm câu mồi tiếng Anh. Không tạo giọng.
  python3 loi_doc.py rut  <ppt.pptx hoặc thư mục đầu vào> <loi_doc.json> [mã bài]   lấy lời gốc, tự chuẩn hoá và chia đoạn bản nháp
  python3 loi_doc.py kiem <loi_doc.json>                                           còn chỗ sai thì mã thoát 1
  python3 loi_doc.py xuat <loi_doc.json> <file.docx>                               kiểm rồi ghi file Word
  python3 loi_doc.py gdoc <loi_doc.json> <thư mục>                                 kiểm rồi ghi phần dùng để tạo Google Docs 2 tab
Cách sửa loi_doc.json: LOI_DOC.md"""
import os, re, sys, json, difflib, unicodedata as U
G = os.path.dirname(os.path.abspath(__file__))
B = json.load(open(os.path.join(G, 'mon', 'cach_doc.json'), encoding='utf-8'))
DAI_ANH, DAI_VIET, DAI_TOI_DA = 60, 150, 80
CAU_MOI_TOI_DA = 30
BIET = {t for v in [*B['cong_thuc'].values(), *B['nguyen_to'].values()] for t in re.findall(r"'[^']+'", v)}

# ---------- đọc số ----------
SO = 'không một hai ba bốn năm sáu bảy tám chín'.split()
def _ba(n, du):
    t, c, d = n // 100, n // 10 % 10, n % 10; o = []
    if t or du: o += [SO[t], 'trăm']
    if c == 0:
        if d: o += (['linh'] if o else []) + [SO[d]]
    else:
        o += ['mười'] if c == 1 else [SO[c], 'mươi']
        if d: o.append('lăm' if d == 5 else 'mốt' if d == 1 and c > 1 else 'tư' if d == 4 and c > 1 else SO[d])
    return ' '.join(o)
def so_nguyen(n):
    if n == 0: return 'không'
    if n >= 10**9: return so_nguyen(n // 10**9) + ' tỉ' + (' ' + so_nguyen(n % 10**9) if n % 10**9 else '')
    o = []; du = False
    for m, ten in ((10**6, 'triệu'), (1000, 'nghìn'), (1, '')):
        k = n // m; n %= m
        if k: o.append((_ba(k, du) + ' ' + ten).strip())
        du = du or bool(k)
    return ' '.join(o)
def doc_so(s):
    if re.fullmatch(r'\d{1,3}(\.\d{3})+(,\d+)?', s): s = s.replace('.', '')
    a, _, b = s.replace('.', ',').partition(',')
    o = so_nguyen(int(a))
    if b: o += ' phẩy ' + (so_nguyen(int(b)) if len(b) <= 2 and b[0] != '0' else ' '.join(SO[int(x)] for x in b))
    return o
LA = dict(I=1, V=5, X=10, L=50, C=100, D=500, M=1000)
def la_ma(s):
    v = [LA[c] for c in s]; return sum(-x if i + 1 < len(v) and x < v[i + 1] else x for i, x in enumerate(v))

# ---------- âm tiết tiếng Việt: chữ không ghép được thành âm tiết thì coi là tiếng nước ngoài ----------
VAN = set('''a ac ach ai am an ang anh ao ap at au ay ăc ăm ăn ăng ăp ăt âc âm ân âng âp ât âu ây e ec em en eng eo ep et ê êch êm ên ênh êp êt êu
i ia ich iêc iêm iên iêng iêp iêt iêu im in inh ip it iu o oa oac oach oai oam oan oang oanh oao oap oat oay oăc oăm oăn oăng oăt oc oe oen oeo oet oi om on ong oong op ot
ô ôc ôi ôm ôn ông ôp ôt ơ ơi ơm ơn ơp ơt u ua uân uâng uât uây uc uê uêch uênh ui um un ung uôc uôi uôm uôn uông uôt up ut uy uya uych uyên uyêt uynh uyt uyu uơ
ư ưa ưc ưi ưm ưn ưng ươc ươi ươm ươn ương ươp ươt ươu ưt ưu y yêm yên yêng yêt yêu'''.split())
DAU = 'ngh ch gh gi kh ng nh ph qu th tr b c d đ g h k l m n p r s t v x'.split()
def bo_thanh(w): return U.normalize('NFC', ''.join(c for c in U.normalize('NFD', w) if c not in '\u0300\u0301\u0303\u0309\u0323'))
def am_tiet(w):
    w = bo_thanh(w.lower())
    if w in VAN: return True
    for d in DAU:
        if not w.startswith(d): continue
        v = w[len(d):]
        if d == 'gi' and (not v or 'i' + v in VAN): return True
        if d == 'qu': v = v if v in VAN else 'u' + v
        if v not in VAN: continue
        truoc = v[0] in 'eêiy'
        if d in ('c', 'g', 'ng') and truoc or d in ('k', 'gh', 'ngh') and not truoc: continue
        return True
    return False
def co_dau(s): return any(ord(c) > 127 and c.isalpha() for c in U.normalize('NFC', s))
def la_tieng_viet(w):
    return all(am_tiet(x) for x in w.split('-') if x) or w in B['khong_phai_tieng_anh']

# ---------- chuẩn hoá tự động ----------
CHI_SO = str.maketrans('₀₁₂₃₄₅₆₇₈₉₊₋⁺⁻⁰⁴⁵⁶⁷⁸⁹', '0123456789+-+-0456789')
CHU = r'A-Za-zÀ-ỹĐđ'
TAG = re.compile(r"(?<![%s])'([^'\n]+)'(?![%s])" % (CHU, CHU))
def doan_goc(s):
    """bỏ dấu //, nối dòng bị ngắt giữa câu, trả về từng đoạn"""
    o = []
    for l in re.split(r'//|[\n\v]', s):
        l = re.sub(r'\s+', ' ', l).strip(' /')
        l = re.sub(r'^[-•*]\s+', '', l)
        if not l: continue
        if o and not re.search(r'[.!?:;…]["”’)]*$', o[-1]) : o[-1] += ' ' + l
        else: o.append(l)
    return o
def ngoai_tag(f, s):
    """chỉ áp dụng f cho phần nằm ngoài dấu nháy đơn"""
    o = []; k = 0
    for m in TAG.finditer(s): o += [f(s[k:m.start()]), m.group(0)]; k = m.end()
    return ''.join(o + [f(s[k:])])
def chuan(s, mon=''):
    s = U.normalize('NFC', s); s = re.sub(r'["“”]', '', s).replace('’', "'").replace('‘', "'").replace("'", '')
    s = re.sub(r'\(\s*', '(', s)
    for c in B['gach_noi_khong_ngat']:
        a = [re.escape(x) for x in c.split(' – ')]; s = re.sub(r'(%s)\s*[-–—]\s*(%s)' % tuple(a), r'\1 \2', s, flags=re.I)
    for a in B['cum_tieng_anh']: s = re.sub(r'(?<![%s])%s(?![%s])' % (CHU, re.escape(a), CHU), "'" + a + "'", s, flags=re.I)
    # công thức hoá học
    ct = sorted(B['cong_thuc'], key=len, reverse=True)
    def hoa(m):
        t = m.group(0); k = t.translate(CHI_SO).replace('²', '2').replace('³', '3').replace('−', '-')
        return B['cong_thuc'].get(k, t)
    if mon[:2] in ('HH', 'SH', ''):
        s = ngoai_tag(lambda x: re.sub(r'(?<![%s0-9])(?:[A-Z][a-z]?[0-9₀-₉²³]*)+[+\-−⁺⁻₊₋]?(?![%s0-9])' % (CHU, CHU), hoa, x), s)
    def phan(x):
        x = re.sub(r'(?i)\b(phần|chương|bài|mục|thế kỉ|thế kỷ|nhóm|lớp|hồi|kì|kỳ|lần thứ|quý)(\s+)([IVXLCDM]+)([AB]?)\b', lambda m: m[1] + m[2] + so_nguyen(la_ma(m[3])) + (' ' + {'A': 'a', 'B': 'bê'}[m[4]] if m[4] else ''), x)
        x = re.sub(r'\bđộ C\b', 'độ xê', x)
        x = re.sub(r'\b(\d{1,2})/(\d{1,2})/(\d{4})\b', lambda m: f'{so_nguyen(int(m[1]))} tháng {thang(m[2])} năm {so_nguyen(int(m[3]))}', x)
        x = re.sub(r'(?i)(ngày\s+)(\d{1,2})/(\d{1,2})\b', lambda m: f'{m[1]}{so_nguyen(int(m[2]))} tháng {thang(m[3])}', x)
        x = re.sub(r'(?i)(tháng\s+)4\b', r'\1tư', x)
        dv = '|'.join(re.escape(k) for k in sorted(B['don_vi'], key=len, reverse=True))
        x = re.sub(r'(\d)\s*(%s)(?![%s0-9²³/])' % (dv, CHU), lambda m: m[1] + ' ' + B['don_vi'][m[2]], x)
        x = re.sub(r'(\d)\s*[-–—]\s*(\d)', r'\1 đến \2', x)
        x = re.sub(r'(?<![%s0-9])[-−–](\d)' % CHU, r'âm \1', x)
        x = re.sub(r'\b(\d+)/(\d+)\b', lambda m: f'{so_nguyen(int(m[1]))} phần {so_nguyen(int(m[2]))}', x)
        for k, v in B['hi_lap'].items(): x = x.replace(k, ' ' + v + ' ')
        x = re.sub(r'(?<=[%s])₀' % CHU, ' không', x)
        x = x.replace('²', ' bình phương').replace('³', ' mũ ba')
        for k, v in B['phep'].items(): x = x.replace(k, f' {v} ')
        x = re.sub(r'\d+(?:[.,]\d+)*', lambda m: ' ' + doc_so(m[0]) + ' ', x)
        for k, v in B['tu'].items(): x = re.sub(r'(?<![%s])%s(?![%s])' % (CHU, k, CHU), v, x)
        if mon[:2] == 'HH': x = re.sub(r'(?<![%s])([A-Z][a-z]?)(?![%s])' % (CHU, CHU), lambda m: B['nguyen_to'].get(m[1], m[1]), x)
        return x
    s = ngoai_tag(phan, s)
    s = ngoai_tag(lambda x: re.sub(r'(?<![%s])([A-Za-z])(?![%s])' % (CHU, CHU), lambda m: B['chu_cai'].get(m[1].lower(), m[1].lower()), x), s)
    # gắn dấu nháy cho cụm tiếng Anh
    def la_anh(x):
        def cum(m):
            w = m[0].split(' ')
            return "'" + ' '.join(v.lower() if v.lower() in B['viet_thuong'] else v for v in w) + "'"
        tu = [(m.start(), m.end()) for m in re.finditer(r'[%s]+(?:-[%s]+)*' % (CHU, CHU), x) if not la_tieng_viet(m[0])]
        g = []
        for a, b in tu:
            if g and x[g[-1][1]:a] == ' ': g[-1][1] = b
            else: g.append([a, b])
        for a, b in reversed(g): x = x[:a] + cum([x[a:b]]) + x[b:]
        return x
    s = ngoai_tag(la_anh, s)
    s = re.sub(r'\s+[–—-]\s+', ', ', s); s = re.sub(r'[–—]', ', ', s)
    s = re.sub(r'\s+', ' ', s); s = re.sub(r'\s+([.,;:!?)…])', r'\1', s); s = re.sub(r',(\s*,)+', ',', s)
    s = re.sub(r',?\.{3}|,?…', ' và vân vân', s); s = re.sub(r'(và vân vân)\s*,?\s*;', r'\1;', s); s = re.sub(r"(và vân vân)\s+(?=[%s'])" % CHU, r'\1, ', s)
    return s.strip()
def thang(m): m = int(m); return 'tư' if m == 4 else so_nguyen(m)
def dem(s): return len(re.findall(r'[%s]+' % CHU, s))
def chia(P):
    """đoạn có tiếng Anh thì ngắn, đoạn thuần Việt để dài hơn; ưu tiên cắt ở chỗ người viết đã ngắt"""
    C = [(c, j == 0) for p in P for j, c in enumerate(re.split(r'(?<=[.!?])\s+(?=[%s\'])' % CHU, p))]
    dai = DAI_VIET
    # câu quá dài thì cắt ở dấu chấm phẩy
    C = [(x[:1].upper() + x[1:] if k else x, dau and not k) for c, dau in C for k, x in enumerate(re.sub(r';\s+', '.\n', c).split('\n') if dem(c) > dai else [c])]
    if not TAG.search(' '.join(P)): dai = DAI_VIET
    else: dai = DAI_ANH
    o = []
    for c, dau in C:
        if o and dem(o[-1] + c) <= dai and not (dau and dem(o[-1]) >= dai * .65): o[-1] += ' ' + c
        else: o.append(c)
    k = 1
    while k < len(o):       # gộp đoạn thuần Việt liền nhau, và mẩu quá ngắn
        n = dem(o[k - 1] + o[k]); viet = not TAG.search(o[k - 1] + ' ' + o[k])
        if n <= DAI_VIET and viet or min(dem(o[k - 1]), dem(o[k])) < 15 and n <= DAI_ANH + 10: o[k - 1] += ' ' + o.pop(k)
        else: k += 1
    return o

# ---------- lấy lời gốc ----------
def rut(vao, ra, ma=''):
    from pptx import Presentation
    p = os.path.join(vao, 'ppt.pptx') if os.path.isdir(vao) else vao; V = os.path.dirname(os.path.abspath(p))
    if not os.path.exists(p): sys.exit(f'DỪNG: không thấy {p}')
    if os.path.exists(ra): sys.exit(f'DỪNG: {ra} đã có, có thể đang sửa dở. Muốn làm lại từ đầu thì đổi tên file cũ trước.')
    try:
        import giong
        try: KB = giong.doc_kich_ban(V, True)      # bản mới: lấy nguyên văn
        except TypeError: KB = giong.doc_kich_ban(V)
    except Exception as e: KB = {}; print('Không đọc được kich_ban.docx:', e)
    if not ma: ma = (re.search(r'[A-Z]{2}\d{1,2}B\d+', os.path.abspath(p)) or [''])[0]
    S = []; lech = []; tu_kb = []; ten = ''
    for i, s in enumerate(Presentation(p).slides, 1):
        T = [x.text_frame.text.strip() for x in s.shapes if x.has_text_frame and x.text_frame.text.strip()]
        td = re.sub(r'\s+', ' ', T[0]) if T else ''
        if len(td) > 80: td = td[:80].rsplit(' ', 1)[0] + '…'
        if i == 1: ten = td
        n = s.notes_slide.notes_text_frame if s.has_notes_slide else None; g = n.text.replace('\v', '\n').strip() if n is not None else ''
        k = KB.get(i, '')
        if g and k and difflib.SequenceMatcher(None, g.split(), k.split()).ratio() < .9: lech.append(i)
        if not g and k: g = k; tu_kb.append(i)
        S.append({'so': i, 'tieu_de': td, 'goc': g, 'doan': [{'moi': '', 'doc': x} for x in chia([chuan(q, ma) for q in doan_goc(g)])] if g else []})
    json.dump({'ma': ma, 'ten': ten, 'slide': S, 'bo_qua': [], 'nghi_sai': []}, open(ra, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'Đã ghi {ra}: {sum(bool(s["goc"]) for s in S)}/{len(S)} slide có lời, {sum(len(s["doan"]) for s in S)} đoạn.')
    if not ma: print('CHƯA RÕ MÃ BÀI: thêm mã ở cuối lệnh rồi rút lại, vì cách đọc F, N, V khác nhau theo môn.')
    if tu_kb: print('Ghi chú PPT trống, lấy lời từ kich_ban.docx ở slide:', *tu_kb)
    if lech: print('Ghi chú PPT khác kich_ban.docx, đang theo ghi chú PPT, hỏi người dùng ở slide:', *lech)
    t = [s['so'] for s in S if not s['goc']]
    if t: print('Không có lời ở slide:', *t)
    print('Việc tiếp theo: đọc LOI_DOC.md, soát từng đoạn, viết câu mồi, rồi chạy kiem.')

# ---------- kiểm ----------
def cac_tag(s): return list(dict.fromkeys(m[1] for m in TAG.finditer(s)))
def doc_theo_am(d):
    """lời đưa cho AI đọc: từ khai trong viet_am được thay bằng cách viết theo âm, đưa ra ngoài dấu nháy. `doc` giữ từ gốc để kiểm phát âm."""
    V = {k.lower(): v.strip() for k, v in (d.get('viet_am') or {}).items()}
    if not V: return d['doc']
    M = re.compile(r'(?<!\w)(%s)(?!\w)' % '|'.join(re.escape(k) for k in sorted(V, key=len, reverse=True)), re.I)
    def thay(m): return ' '.join(V[x.lower()] if i % 2 else "'" + x.strip() + "'" for i, x in enumerate(M.split(m[1])) if x.strip())
    return TAG.sub(thay, d['doc'])
def tu_so(s): return [w.lower() for w in re.findall(r'[%s]+' % CHU, s)]
def kiem(K):
    L = []; N = []; D = []; bo = {w.lower() for w in K.get('bo_qua', [])}
    for s in K['slide']:
        i = s['so']
        if bool(s['goc'].strip()) != bool(s['doan']): L.append(f'Slide {i}: lời gốc và lời đọc không đi cùng nhau'); continue
        for j, d in enumerate(s['doan']):
            x, m = d['doc'], d.get('moi', '').strip(); o = f'Slide {i} đoạn {j + 1}'; T = cac_tag(x); ngoai = TAG.sub(' ', x)
            if x.count("'") % 2 or "'" in ngoai: L.append(f"{o}: dấu nháy đơn lẻ, thiếu một bên")
            la = sorted(set(re.findall(r"[^\w\s.,;:!?()'\-]|[\d_]", x)))
            if la: L.append(f'{o}: còn số hoặc ký hiệu chưa viết thành chữ: {" ".join(la)}')
            le = [w for w in re.findall(r'(?<![%s])[A-Za-z](?![%s])' % (CHU, CHU), ngoai) if w.lower() not in 'aeouiy']
            if le: L.append(f'{o}: còn chữ cái đứng một mình: {" ".join(le)}')
            la = [w for w in dict.fromkeys(re.findall(r'[%s]+(?:-[%s]+)*' % (CHU, CHU), ngoai)) if len(w) > 1 and not la_tieng_viet(w) and w.lower() not in bo]
            if la: L.append(f'{o}: từ không phải tiếng Việt, gắn dấu nháy hoặc sửa chính tả: {", ".join(la)}')
            for t in T:
                if co_dau(t): L.append(f"{o}: '{t}' có chữ tiếng Việt trong dấu nháy")
            la = [t for t in T if not all(w in B['viet_thuong'] for w in t.split()) and t not in B['cum_tieng_anh'] and "'" + t + "'" not in BIET and t.lower() not in bo]
            if la: N.append(f'{o}: từ lạ trong dấu nháy, xem có phải lỗi gõ không: {", ".join(la)}')
            if T and not m: L.append(f'{o}: có {", ".join(T)} mà chưa có câu mồi')
            if m and not T: L.append(f'{o}: thuần tiếng Việt thì bỏ câu mồi')
            if T and m:
                co = {t.lower() for t in cac_tag(m)}; thieu = [t for t in T if t.lower() not in co]
                if thieu: L.append(f'{o}: câu mồi thiếu {", ".join(thieu)}')
                if co_dau(m) or re.search(r'\d', m): L.append(f'{o}: câu mồi phải thuần tiếng Anh, không có số')
                if len(re.findall(r'[.!?](?:\s|$)', m)) != 1: L.append(f'{o}: câu mồi phải là đúng một câu, có dấu chấm cuối')
                if dem(m) > CAU_MOI_TOI_DA: N.append(f'{o}: câu mồi dài {dem(m)} từ, nên dưới {CAU_MOI_TOI_DA}')
            for k, v in (d.get('viet_am') or {}).items():
                if not any(re.search(r'(?<!\w)' + re.escape(k) + r'(?!\w)', t, re.I) for t in T): L.append(f"{o}: viet_am có '{k}' nhưng đoạn này không có từ đó trong dấu nháy")
                if not v.strip() or re.search(r"['\d]", v): L.append(f"{o}: cách viết theo âm của '{k}' đang trống, có số hoặc dấu nháy")
            if T and dem(x) > DAI_TOI_DA: L.append(f'{o}: có tiếng Anh mà dài {dem(x)} từ, chia nhỏ còn khoảng 40 đến {DAI_ANH}')
            elif not T and dem(x) > DAI_VIET * 1.3: N.append(f'{o}: dài {dem(x)} từ, nên chia')
        # so với bản máy chuẩn hoá từ lời gốc: chỉ còn lại những chỗ người hoặc AI sửa tay
        a = tu_so(' '.join(chuan(q, K['ma']) for q in doan_goc(s['goc']))); b = tu_so(' '.join(d['doc'] for d in s['doan']))
        for t, p, q, r, u in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if t != 'equal': D.append(f'Slide {i}: "{" ".join(a[p:q])}" → "{" ".join(b[r:u])}"')
    return L, N, D
def in_kiem(K):
    L, N, D = kiem(K)
    if D: print('SỬA TAY SO VỚI LỜI GỐC (chỉ được là lỗi gõ hoặc cách đọc, không đổi ý):', *['  ' + x for x in D], sep='\n')
    if N: print('NÊN XEM:', *['  ' + x for x in N], sep='\n')
    if L: print(f'CÒN {len(L)} CHỖ PHẢI SỬA:', *['  ' + x for x in L], sep='\n')
    else: print(f'ĐẠT: {sum(len(s["doan"]) for s in K["slide"])} đoạn.')
    return not L

# ---------- xuất Word ----------
def ten_file(s, j): return f'Slide{s["so"]}' + ('' if len(s['doan']) == 1 else '_' + 'abcdefghijklmnopqrstuvwxyz'[j]) + '.mp3'
def dau_slide(s): return f'Slide {s["so"]}' + (f': {s["tieu_de"]}' if s['tieu_de'] else '')
DAN = ['Mỗi khung dưới đây là một lần tạo giọng. Chép cả khung, tạo giọng, rồi lưu đúng tên ghi phía trên khung.',
       'Dòng tiếng Anh màu xanh là câu mồi để AI đọc đúng giọng Anh. Tạo xong thì cắt bỏ câu này.',
       'Sai đoạn nào thì chỉ tạo lại đoạn đó. Tự nghe từng từ ghi ở dòng "Nghe kỹ", đừng chỉ dựa vào máy kiểm.',
       'Từ tiếng Anh đọc sai: tạo lại vài lần, vì mỗi lần AI đọc một khác. Vẫn sai thì viết từ đó theo âm trong ô tạo giọng rồi nghe lại. Đừng sửa lời trong PPT.']
def dan(K): return [t for t in DAN if any(d['moi'] for s in K['slide'] for d in s['doan']) or 'câu mồi' not in t and 'tiếng Anh' not in t]
def xuat(K, ra, phan=''):
    from docx import Document
    from docx.shared import Pt, RGBColor, Cm
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    if len(max((s['doan'] for s in K['slide']), key=len)) > 26: sys.exit('DỪNG: có slide hơn 26 đoạn')
    d = Document(); st = d.styles
    for n, c in (('Normal', 11), ('Title', 20), ('Heading 1', 16), ('Heading 2', 12)):
        f = st[n].font; f.name = 'Arial'; f.size = Pt(c); f.color.rgb = RGBColor(0x20, 0x20, 0x20)
        r = st[n].element.get_or_add_rPr().get_or_add_rFonts()
        for k in list(r.attrib):
            if 'Theme' in k: del r.attrib[k]
        for k in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'): r.set(qn(k), 'Arial')
    st['Normal'].paragraph_format.space_after = Pt(6)
    for m in d.sections: m.page_width, m.page_height = Cm(21), Cm(29.7); m.left_margin = m.right_margin = Cm(2); m.top_margin = m.bottom_margin = Cm(1.8)
    XAM, XANH = RGBColor(0x66, 0x66, 0x66), RGBColor(0x1A, 0x56, 0xA8)
    def chu(p, t, mau=None, dam=False, co=None):
        r = p.add_run(t); r.bold = dam
        if mau is not None: r.font.color.rgb = mau
        if co: r.font.size = Pt(co)
        return r
    d.add_heading((K['ma'] + ' ' + K['ten']).strip(), 0)
    if phan != 'ai':
        d.add_heading('Phần 1. Lời gốc', 1)
        for s in K['slide']:
            d.add_heading(dau_slide(s), 2)
            if not s['goc']: chu(d.add_paragraph(), 'Không có lời.', XAM)
            for l in s['goc'].split('\n'):
                if l.strip(): d.add_paragraph(l.strip())
        h = d.add_heading('Phần 2. Lời cho AI đọc', 1); h.paragraph_format.page_break_before = True
    for t in dan(K): d.add_paragraph(t, style='List Bullet')
    for s in K['slide']:
        if not s['doan']: continue
        d.add_heading(dau_slide(s), 2)
        for j, x in enumerate(s['doan']):
            T = cac_tag(x['doc']); p = d.add_paragraph(); p.paragraph_format.keep_with_next = True; p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(3)
            chu(p, ten_file(s, j), dam=True, co=10)
            if T: chu(p, '   Nghe kỹ: ' + ', '.join(T), XAM, co=10)
            t = d.add_table(1, 1); t.style = 'Table Grid'; c = t.cell(0, 0); p = c.paragraphs[0]
            pr = t.rows[0]._tr.get_or_add_trPr(); pr.append(OxmlElement('w:cantSplit'))
            if x.get('moi'): chu(p, x['moi'].strip(), XANH); p = c.add_paragraph()
            c.paragraphs[0].paragraph_format.space_before = Pt(3); p.paragraph_format.space_after = Pt(3); chu(p, doc_theo_am(x))
    d.save(ra); print('Đã ghi', ra)

def gdoc(K, thu_muc):
    """Drive đổi được Word thành Google Docs nhưng chỉ ra một tab. Nên: tải file Word lời cho AI đọc lên (giữ được khung, màu),
    rồi thêm tab lời gốc ở vị trí đầu bằng các yêu cầu cho lệnh update_doc, thay TAB bằng mã tab vừa tạo."""
    os.makedirs(thu_muc, exist_ok=True); xuat(K, os.path.join(thu_muc, 'loi_cho_ai_doc.docx'), 'ai')
    x = ''; Y = []; dai = lambda t: len(t.encode('utf-16-le')) // 2
    for s in K['slide']:
        t = dau_slide(s); a = 1 + dai(x); x += t + '\n' + (s['goc'].strip() or 'Không có lời.') + '\n'
        Y.append({'updateParagraphStyle': {'range': {'startIndex': a, 'endIndex': a + dai(t), 'tabId': 'TAB'}, 'paragraphStyle': {'namedStyleType': 'HEADING_2'}, 'fields': 'namedStyleType'}})
    p = os.path.join(thu_muc, 'tab_loi_goc.json')
    json.dump([{'insertText': {'location': {'index': 1, 'tabId': 'TAB'}, 'text': x}}] + Y, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print('Đã ghi', p)

def main(a):
    if len(a) >= 3 and a[0] == 'rut': return rut(*a[1:4])
    if len(a) == 2 and a[0] == 'kiem': return 0 if in_kiem(json.load(open(a[1], encoding='utf-8-sig'))) else 1
    if len(a) == 3 and a[0] in ('xuat', 'gdoc'):
        K = json.load(open(a[1], encoding='utf-8-sig'))
        if not in_kiem(K): print('CHƯA XUẤT: sửa hết các chỗ trên rồi chạy lại.'); return 1
        return (xuat if a[0] == 'xuat' else gdoc)(K, a[2])
    sys.exit(__doc__)
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
