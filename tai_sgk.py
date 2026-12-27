"""Lấy vài trang SGK Kết nối tri thức của bài đang làm từ taphuan.nxbgd.vn để đọc và đối chiếu.
Dùng: python3 tai_sgk.py VL10 1-6 <thư mục đầu vào>     xem mục lục, tìm trang của bài
      python3 tai_sgk.py VL10 39-44 <thư mục đầu vào>   lấy đúng các trang đó vào hinh_sgk/
Sách ngoài danh sách SACH: thay VL10 bằng link trang chi tiết sách hoặc trang đọc sách trên taphuan.nxbgd.vn."""
import sys,re,json,os,ssl,time,urllib.request
from concurrent.futures import ThreadPoolExecutor
GOC='https://taphuan.nxbgd.vn/tap-huan/';TOI_DA=30
SACH={
    'DL10':'dia-li-10-939903840.939903840',
    'DL11':'dia-li-11-939832163.939832163',
    'DL12':'dia-li-12-939943182.939943182',
    'HH10':'hoa-hoc-10-940249942.940249942',
    'HH11':'hoa-hoc-11-939753998.939753998',
    'HH12':'hoa-hoc-12-939998682.939998682',
    'KHTN6':'khoa-hoc-tu-nhien-6-939912812.939912812',
    'KHTN7':'khoa-hoc-tu-nhien-7-940150676.940150676',
    'KHTN8':'khoa-hoc-tu-nhien-8-940036243.940036243',
    'KHTN9':'khoa-hoc-tu-nhien-9-939997871.939997871',
    'LSDL6':'lich-su-va-dia-li-6-940149970.940149970',
    'LSDL7':'lich-su-va-dia-li-7-940044442.940044442',
    'LSDL8':'lich-su-va-dia-li-8-939798676.939798676',
    'LSDL9':'lich-su-va-dia-li-9-940191609.940191609',
    'SH10':'sinh-hoc-10-939773641.939773641',
    'SH11':'sinh-hoc-11-940163795.940163795',
    'SH12':'sinh-hoc-12-939869678.939869678',
    'VL10':'vat-li-10-940250226.940250226',
    'VL11':'vat-li-11-940070814.940070814',
    'VL12':'vat-li-12-940172299.940172299',
}
def lay(u,C):
    for k in range(3):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),context=C,timeout=90).read()
        except Exception as e:loi=e;time.sleep(1+k)
    raise loi
def dung(m):sys.exit('DỪNG: '+m+'\nCách khác: nhờ người dùng mở https://taphuan.nxbgd.vn/tap-huan, tải sách hoặc chụp đúng các trang của bài, để vào hinh_sgk/.')
def main(sach,trang,vao):
    m=re.fullmatch(r'(\d+)(?:-(\d+))?',trang)
    if not m:sys.exit('Trang ghi dạng 39-44 hoặc 41')
    a=int(m[1]);b=int(m[2] or a)
    if a<1 or b<a or b-a>=TOI_DA:sys.exit(f'Chỉ lấy tối đa {TOI_DA} trang của bài đang làm')
    if sach.startswith('https://taphuan.nxbgd.vn/'):u=sach
    elif sach in SACH:u=GOC+'chi-tiet-sach/'+SACH[sach]
    else:dung(f'chưa có {sach} trong danh sách ({", ".join(SACH)}). Tìm sách trên trang rồi đưa link vào.')
    C=ssl.create_default_context();C.load_verify_locations(os.path.join(os.path.dirname(os.path.abspath(__file__)),'khuon','sgk_ca.pem'))  # máy chủ gửi thiếu chứng chỉ trung gian
    try:
        h=lay(u,C).decode()
        if '/doc-sach/' not in u:
            d=re.search(r'doc-sach/sgk-[^"]+',h)
            if not d:dung('không thấy link đọc SGK, trang có thể đã đổi.')
            u=GOC+d[0];h=lay(u,C).decode()
    except OSError as e:dung(f'không vào được trang ({e}).')
    q=re.search(r'download_book_pages_urls:\s*(\[.*?\])',h,re.S)
    if not q or not re.search(r'download_book_pages:\s*true',h):dung('sách này trang không cho tải.')
    L=json.loads(q[1]);ra=os.path.join(vao,'hinh_sgk');os.makedirs(ra,exist_ok=True)
    if b>len(L):sys.exit(f'Sách chỉ có {len(L)} trang')
    ten=sach if sach in SACH else 'sgk'
    def mot(i):
        f=f'{ra}/{ten}_trang{i:03d}.png'
        if os.path.exists(f):return f
        d=lay(L[i-1],C);open(f+'.tam','wb').write(d);os.replace(f+'.tam',f);return f
    try:
        with ThreadPoolExecutor(4) as p:F=list(p.map(mot,range(a,b+1)))
    except OSError as e:dung(f'tải dở dang ({e}). Chạy lại sẽ tải tiếp phần thiếu.')
    print('\n'.join(F));print(f'{len(F)} trang. Nguồn: {u}\nSố trên tên file là thứ tự trang trong sách điện tử, mở ra so với số in ở chân trang.\nChỉ để đọc và đối chiếu, không đưa lên slide, không đăng lại.')
if __name__=='__main__':
    if len(sys.argv)!=4:sys.exit(__doc__)
    main(*sys.argv[1:])
