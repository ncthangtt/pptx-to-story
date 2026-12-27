#!/usr/bin/env python3
"""Tìm, tải, ghi nguồn ảnh mở. Chỉ lệnh `dong` cần Pillow. Commons cho khoảng 10 lượt hỏi mỗi phút, lệnh tự chờ.
  tim  "<từ khoá tiếng Anh>" ["<từ khoá 2>"] [--danh-muc "Tên category"] [--so 8] [--rong 1280] [--openverse]
  tai  <thư mục> slide5_1="File:Ten anh.jpg" [slide6_1="File:..."]
  tay  <thư mục> slide5_1 <file ảnh> "<dòng ghi nguồn>" "<giấy phép>" "<link trang gốc>"     ảnh tải tay, ảnh Openverse, NASA
  dong <thư mục>      ghi dòng nguồn bằng chữ trắng nhỏ ở góc trái dưới, bản gốc giữ trong goc/
"""
import csv, datetime, html, json, os, re, shutil, sys, time, urllib.error, urllib.parse, urllib.request
from html.parser import HTMLParser
UA = 'edu-image-finder/1.0 (lesson image search bot)'
API = 'https://commons.wikimedia.org/w/api.php'
COT = ['ten_file', 'tieu_de', 'tac_gia', 'giay_phep', 'link_giay_phep', 'trang_goc', 'ngay_lay', 'kich_thuoc', 'luu_y', 'dong_ghi_nguon']

TRUOC = [0.0]
def lay(url):
    for lan in range(4):
        if 'api.php' in url: time.sleep(max(0, TRUOC[0] + 7 - time.time())); TRUOC[0] = time.time()
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=40).read()
            if b'too busy' in b[:600] and lan < 3: time.sleep(10); continue
            return b
        except urllib.error.HTTPError as e:
            cho = e.headers.get('Retry-After') or ''; cho = max(int(cho), 8 * (lan + 1)) if cho.isdigit() else 15 * (lan + 1)
            if e.code not in (429, 503) or lan == 3 or cho > 90:
                raise SystemExit(f'{urllib.parse.urlsplit(url).netloc} trả lỗi {e.code}' + (', gọi quá nhanh hoặc hết lượt, thử lại sau' if e.code == 429 else ''))
            time.sleep(cho)
        except OSError as e:
            if lan == 3: raise SystemExit(f'không vào được {urllib.parse.urlsplit(url).netloc}: {e}')
            time.sleep(5)

def sach(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()

def nhom(gp):
    """Xếp nhóm theo giấy phép ĐỌC ĐƯỢC. Không nhận ra thì phải mở trang File: xem tay."""
    g = gp.lower().replace('-', ' ')
    if re.search(r'\b(nc|nd|noncommercial|noderiv\w*)\b', g): return 'LOẠI'
    if re.search(r'\bcc ?0\b|\bcc zero\b|public domain|\bpdm?\b', g): return 'TỰ DO'
    if re.search(r'\bcc by sa\b', g): return 'GHI NGUỒN + CHIA SẺ'
    if re.search(r'\bcc by\b', g): return 'GHI NGUỒN'
    return 'XEM TAY'

def commons(**p):
    p = dict(action='query', format='json', formatversion=2, prop='imageinfo', iiurlwidth=1280,
             iiprop='url|size|mime|extmetadata', iiextmetadatalanguage='en', **p)
    d = json.loads(lay(API + '?' + urllib.parse.urlencode(p)))
    if 'error' in d: raise SystemExit('Commons báo lỗi: ' + d['error'].get('info', ''))
    ra = []
    for t in sorted(d.get('query', {}).get('pages', []), key=lambda t: t.get('index', 0)):
        if not t.get('imageinfo'): continue
        i = t['imageinfo'][0]; m = {k: sach(str(v.get('value', ''))) for k, v in i.get('extmetadata', {}).items()}
        gp = m.get('LicenseShortName', '')
        canh = [m['Restrictions']] if m.get('Restrictions') else []
        if m.get('DeletionReason'): canh.append('đang bị đề nghị xoá')
        ra.append(dict(tieu_de=t['title'], tac_gia=m.get('Attribution') or m.get('Artist', ''), giay_phep=gp or 'không đọc được',
                       nhom=nhom(gp), link_giay_phep=m.get('LicenseUrl', ''), trang_goc=i['descriptionurl'], rong=i['width'], cao=i['height'],
                       mime=i['mime'], mo_ta=m.get('ImageDescription', '')[:200], luu_y='; '.join(canh), goc=i['url'], xem=i.get('thumburl') or i['url']))
    return ra

def openverse(tu, so):
    q = urllib.parse.urlencode(dict(q=tu, license='cc0,pdm,by,by-sa', page_size=min(so, 20)))
    return [dict(tieu_de=r['title'] or '', tac_gia=r.get('creator') or '', giay_phep=('CC0 ' if r['license'] == 'cc0' else 'Public domain ' if r['license'] == 'pdm' else 'CC ' + r['license'].upper() + ' ') + (r.get('license_version') or ''),
                 nhom=nhom('cc ' + r['license']), link_giay_phep=r.get('license_url') or '', trang_goc=r['foreign_landing_url'],
                 rong=r.get('width') or 0, cao=r.get('height') or 0, mime='', mo_ta='', luu_y='mở trang gốc để xác minh giấy phép', goc=r['url'], xem=r['url'])
            for r in json.loads(lay('https://api.openverse.org/v1/images/?' + q))['results']]

def tim(a):
    so, rong, muc, ov, tu = 8, 1280, '', False, []
    it = iter(a)
    for x in it:
        if x == '--so': so = int(next(it))
        elif x == '--rong': rong = int(next(it))
        elif x == '--danh-muc': muc = next(it)
        elif x == '--openverse': ov = True
        else: tu.append(x)
    thay = set()
    for k in tu or ['']:
        s = ' '.join(filter(None, [k, f'incategory:"{muc}"' if muc else '', 'filetype:bitmap|drawing']))
        ds = openverse(k, so * 2) if ov else commons(generator='search', gsrnamespace=6, gsrlimit=min(so * 3, 50), gsrsearch=s)
        print(f'\n## {k or muc}'); n = 0; bo = 0
        for r in ds:
            if n >= so: break
            if r['trang_goc'] in thay: continue
            if r['nhom'] == 'LOẠI' or (max(r['rong'], r['cao']) < rong and 'svg' not in r['mime']): bo += 1; continue
            thay.add(r['trang_goc']); n += 1
            print(f"{n}. {r['tieu_de']}\n   [{r['nhom']}] {r['giay_phep']} | {r['tac_gia'] or 'chưa rõ tác giả'} | {r['rong']}x{r['cao']}\n   {r['mo_ta']}\n   trang: {r['trang_goc']}\n   xem: {r['xem']}" + (f"\n   LƯU Ý: {r['luu_y']}" if r['luu_y'] else ''))
        print(f'({n} ảnh, bỏ {bo} ảnh nhỏ hoặc sai giấy phép)' if n else 'Không có ảnh đạt. Đổi từ khoá hoặc bớt điều kiện.')

class Trang(HTMLParser):
    """Nhặt chữ của các ô mà nút Download trên trang File: dùng để dựng dòng Attribution."""
    O = {'licensetpl_attr': 'attr', 'licensetpl_aut': 'laut', 'licensetpl_short': 'gp', 'licensetpl_link': 'link'}
    def __init__(s): super().__init__(); s.mo = []; s.ra = {}; s.cho = None
    def handle_starttag(s, tag, at):
        if tag in ('img', 'br', 'hr', 'input', 'meta', 'link', 'wbr', 'source', 'track', 'area', 'col'): return
        at = dict(at); lop = (at.get('class') or '').split(); k = next((v for c, v in s.O.items() if c in lop), None)
        if at.get('id') == 'creator': k = 'creator'
        if tag == 'td' and s.cho: k, s.cho = s.cho, None
        if at.get('id') in ('fileinfotpl_aut', 'fileinfotpl_src'): s.cho = at['id'][-3:]
        if k: s.ra.setdefault(k, []).append('')
        if {'boilerplate', 'int-own-work'} & set(lop): s.ra['mau_' + next((x for _, x in reversed(s.mo) if x), '')] = [1]
        s.mo.append((tag, k))
    def handle_endtag(s, tag):
        for n in range(len(s.mo) - 1, -1, -1):
            if s.mo[n][0] == tag: del s.mo[n:]; break
    def handle_data(s, d):
        for _, k in s.mo:
            if k: s.ra[k][-1] += d

def doc_trang(td):
    """Đọc thẳng trang File:. Dòng nguồn dựng đúng như hộp Download this file (theo mã Gadget-Stockphoto của Commons)."""
    trang = 'https://commons.wikimedia.org/wiki/' + urllib.parse.quote(td.replace(' ', '_'), safe=':')
    h = lay(trang).decode('utf-8'); t = Trang(); t.feed(h); r = {k: [re.sub(r'\s+', ' ', str(x)).strip() for x in v] for k, v in t.ra.items()}
    dau = lambda k: (r.get(k) or [''])[0]
    aut = '' if 'mau_aut' in r or re.match(r'([Uu]nknown( author)?|Unknown authorUnknown author)$', dau('aut')) else re.sub(r'\s*\(talk\)$|\s*Original uploader was\s*', '', dau('aut'))
    src = '' if 'mau_src' in r else dau('src')
    ten = next((dau(k) for k in ('attr', 'laut', 'creator') if k in r), '') or aut or (src if len(src) < 50 else '') or 'See page for author'
    gp = sorted(filter(None, r.get('gp', [])), key=lambda g: 1 if re.match('public domain|cc0', g, re.I) else 2 if re.match(r'cc[- ]by(-sa)?[- ]\d', g, re.I) else 3)
    if gp and re.match(r'public domain|cc0|cc[- ]by(-sa)?[- ]\d', gp[0], re.I): gp = gp[:1]
    gp = ' or '.join(gp); co = re.search(r'([\d,]+) × ([\d,]+) pixels, file size', html.unescape(h)); link = next((x for x in r.get('link', []) if x), '')
    return dict(tieu_de=td, trang_goc=trang, tac_gia=ten, giay_phep=gp, nhom=nhom(gp), link_giay_phep='https:' + link if link.startswith('//') else link,
                rong=int(co[1].replace(',', '')) if co else 0, cao=int(co[2].replace(',', '')) if co else 0,
                luu_y=', '.join(sorted(set(re.findall(r'restriction-([a-z]+)', h)))), dong=', '.join(filter(None, [ten, gp, 'via Wikimedia Commons'])))

def doc_bang(tm):
    p = os.path.join(tm, 'NGUON_ANH.csv')
    return {r['ten_file']: r for r in csv.DictReader(open(p, encoding='utf-8-sig'))} if os.path.exists(p) else {}

def ghi_bang(tm, cu):
    with open(os.path.join(tm, 'NGUON_ANH.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, COT); w.writeheader(); w.writerows(cu[k] for k in sorted(cu))

def don(tm, cu, ten):
    os.makedirs(os.path.join(tm, 'goc'), exist_ok=True)
    for d in ('.png', '.jpg'):
        cu.pop(ten + d, None)
        for p in (os.path.join(tm, 'goc', ten + d), os.path.join(tm, ten + d)):
            if os.path.exists(p): os.makedirs(os.path.join(tm, 'cu'), exist_ok=True); shutil.move(p, os.path.join(tm, 'cu', f"{time.strftime('%Y%m%d%H%M%S')}_{os.path.basename(os.path.dirname(p))}_{ten}{d}"))

def tay(a):
    tm, ten, f, dong_, gp, link = a; n = nhom(gp); cu = doc_bang(tm)
    if n in ('LOẠI', 'XEM TAY'): raise SystemExit(f'KHÔNG NHẬN: giấy phép "{gp}" thuộc nhóm {n}')
    duoi = '.png' if f.lower().endswith('.png') else '.jpg' if f.lower().endswith(('.jpg', '.jpeg')) else ''
    if not duoi: raise SystemExit('Chỉ nhận ảnh .png, .jpg')
    don(tm, cu, ten); shutil.copy(f, os.path.join(tm, 'goc', ten + duoi))
    cu[ten + duoi] = dict(ten_file=ten + duoi, giay_phep=gp, trang_goc=link, ngay_lay=datetime.date.today().isoformat(), luu_y=n, dong_ghi_nguon=dong_); ghi_bang(tm, cu)

def tai(a):
    tm, viec = a[0], [x.split('=', 1) for x in a[1:]]; cu = doc_bang(tm)
    for ten, td in viec:
        r = doc_trang(td)
        if r['nhom'] in ('LOẠI', 'XEM TAY'): print(f"KHÔNG TẢI {td}: giấy phép \"{r['giay_phep'] or 'không đọc được'}\", mở {r['trang_goc']} xem tay"); continue
        nho = r['rong'] <= 1920 and td.lower().endswith(('.jpg', '.jpeg', '.png'))
        b = lay('https://commons.wikimedia.org/wiki/Special:FilePath/' + urllib.parse.quote(td.split(':', 1)[1].replace(' ', '_'), safe='') + ('' if nho else '?width=1920'))
        duoi = '.png' if b[:4] == b'\x89PNG' else '.jpg' if b[:2] == b'\xff\xd8' else ''
        if not duoi: print('KHÔNG TẢI', td, ': file tải về không phải PNG hay JPG'); continue
        don(tm, cu, ten); open(os.path.join(tm, 'goc', ten + duoi), 'wb').write(b)
        cu[ten + duoi] = dict(ten_file=ten + duoi, tieu_de=td, tac_gia=r['tac_gia'], giay_phep=r['giay_phep'], link_giay_phep=r['link_giay_phep'], trang_goc=r['trang_goc'], ngay_lay=datetime.date.today().isoformat(),
                              kich_thuoc=f"{r['rong']}x{r['cao']}", luu_y=r['nhom'] + (f"; hạn chế khác: {r['luu_y']}" if r['luu_y'] else ''), dong_ghi_nguon=r['dong'])
        print('ĐÃ TẢI', ten + duoi, '|', r['dong'], '|', cu[ten + duoi]['kich_thuoc'], '|', cu[ten + duoi]['luu_y']); ghi_bang(tm, cu); time.sleep(3)

def dong_chu(im, chu):
    """Trả về ảnh có dòng nguồn: chữ trắng nhỏ, góc trái dưới, không nền."""
    from PIL import Image, ImageDraw, ImageFont
    font = next((p for p in (os.path.join(os.path.dirname(os.path.abspath(__file__)), 'font', 'LiberationSans-Regular.ttf'), 'C:/Windows/Fonts/arial.ttf', '/System/Library/Fonts/Supplemental/Arial.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') if os.path.exists(p)), None)
    if not font: raise SystemExit('Không thấy font có dấu tiếng Việt, sửa đường dẫn font trong hàm dong_chu')
    im = im.convert('RGBA'); W, H = im.size; co = max(12, round(W * .0165))
    while True:
        f = ImageFont.truetype(font, co); x0, y0, x1, y1 = f.getbbox(chu)
        if x1 - x0 <= W * .9: break
        if co > 10: co -= 1
        else: chu = chu[:-2].rstrip('…') + '…'
    le = co // 2; w, h = x1 - x0 + 2 * le, y1 - y0 + 2 * le
    lop = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lop)
    o = (le - x0, H - h + le - y0)
    d.text(o, chu, font=f, fill=(255, 255, 255, 255))
    return Image.alpha_composite(im, lop)

def dong(a):
    from PIL import Image, ImageOps
    for r in doc_bang(a[0]).values():
        ra = os.path.join(a[0], r['ten_file']); goc = os.path.join(a[0], 'goc', r['ten_file'])
        if r['luu_y'].startswith('TỰ DO'): shutil.copy(goc, ra); print('không bắt buộc ghi nguồn', ra); continue
        im = ImageOps.exif_transpose(Image.open(goc)); icc = im.info.get('icc_profile'); im = dong_chu(im, r['dong_ghi_nguon'])
        (im if ra.endswith('.png') else im.convert('RGB')).save(ra, quality=95, icc_profile=icc); print('đã ghi', ra, '|', r['dong_ghi_nguon'])

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    lenh = {'tim': tim, 'tai': tai, 'tay': tay, 'dong': dong}
    if len(sys.argv) < 3 or sys.argv[1] not in lenh: raise SystemExit(__doc__)
    lenh[sys.argv[1]](sys.argv[2:])
