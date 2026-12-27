"""Sổ bài học: góp ý và lỗi người dùng đã chỉ ra, để bài sau không lặp lại.
  python3 bai_hoc.py xem [mã bài hoặc môn] [thư mục đầu vào]
  python3 bai_hoc.py ghi <môn hoặc chung> "<lần sau phải làm gì>" ["<vì sao, ai góp ý>"]
  python3 bai_hoc.py bo <số thứ tự>
Sổ nằm ở ~/.pptx-to-story/bai_hoc.md trên máy người dùng, ngoài kho này, nên cập nhật công cụ không làm mất và không bị đẩy lên GitHub.
Đổi chỗ bằng biến BAI_HOC. Máy không giữ được file (Claude trên web) thì người dùng giữ file bai_hoc.md và để vào thư mục đầu vào của bài sau."""
import sys,os,re,datetime,unicodedata
DAU='# Sổ bài học khi dựng bài Storyline\n\nMỗi dòng: [môn] việc phải làm (vì sao). AI đọc trước khi dựng, người dùng sửa tay được.\n\n'
def noi():return os.path.expanduser(os.environ.get('BAI_HOC') or '~/.pptx-to-story/bai_hoc.md')
def doc(p):
    if not os.path.isfile(p):return []
    return [(m[1].strip(),m[2].strip()) for m in re.finditer(r'^- \[([^\]]+)\]\s*(.+)$',open(p,encoding='utf-8-sig').read(),re.M)]
def viet(p,L):
    os.makedirs(os.path.dirname(os.path.abspath(p)),exist_ok=True);t=p+'.tam'
    with open(t,'w',encoding='utf-8') as f:f.write(DAU+''.join(f'- [{m}] {x}\n' for m,x in L))
    os.replace(t,p)
gon=lambda s:re.sub(r'\W+',' ',unicodedata.normalize('NFC',s).lower()).strip()
def tat_ca(V=None):
    """sổ trên máy, thêm dòng mới từ bai_hoc.md trong thư mục đầu vào nếu có"""
    L=doc(noi());co={(m.upper(),gon(x)) for m,x in L}
    for m,x in doc(os.path.join(V,'bai_hoc.md')) if V else []:
        if (m.upper(),gon(x)) not in co:L.append((m,x));co.add((m.upper(),gon(x)))
    return L
def cua(ma,V=None):
    """bài học chung và của môn. Ghi [VL] thì dùng cho mọi lớp Vật lí, [VL10] chỉ cho lớp 10"""
    ma=(ma or '').upper();return [(i,m,x) for i,(m,x) in enumerate(tat_ca(V),1) if m.lower()=='chung' or not ma or ma.startswith(m.upper())]
def in_so(ma='',V=None):
    L=cua(ma,V)
    if L:print(f'BÀI HỌC TỪ CÁC BÀI TRƯỚC ({len(L)}), phải làm theo:');print('\n'.join(f'  {i}. [{m}] {x}' for i,m,x in L))
    else:print('Sổ bài học chưa có mục nào cho bài này.')
def main(a):
    if not a or a[0] not in('xem','ghi','bo'):sys.exit(__doc__)
    if a[0]=='xem':return in_so(a[1] if len(a)>1 else '',a[2] if len(a)>2 else None)
    L=doc(noi())
    if a[0]=='ghi':
        if len(a)<3 or not a[2].strip():sys.exit(__doc__)
        m='chung' if a[1].lower()=='chung' else a[1].upper()
        if m!='chung' and not re.fullmatch(r'[A-Z]{2}\d{0,2}',m):sys.exit(f'"{a[1]}" không phải môn. Ghi "chung", "VL" hoặc "VL10"')
        x=re.sub(r'\s+',' ',a[2]).strip()+(f' ({re.sub(chr(10)," ",a[3]).strip()}; {datetime.date.today():%d/%m/%Y})' if len(a)>3 else f' ({datetime.date.today():%d/%m/%Y})')
        if any(m==n and gon(a[2]) in gon(y) for n,y in L):return print('Sổ đã có bài học này.')
        L.append((m,x));viet(noi(),L);print(f'Đã ghi mục {len(L)} vào {noi()}')
    else:
        i=int(a[1]) if len(a)>1 and a[1].isdigit() else 0
        if not 1<=i<=len(L):sys.exit(f'Sổ có {len(L)} mục, không có mục {a[1] if len(a)>1 else ""}')
        x=L.pop(i-1);viet(noi(),L);print(f'Đã bỏ: [{x[0]}] {x[1]}')
if __name__=='__main__':main(sys.argv[1:])
