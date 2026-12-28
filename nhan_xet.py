"""Nhận xét (comment) người duyệt gắn trên PowerPoint: đọc ra, và ghi lại từng cái đã xử lý thế nào.
Dùng: python3 nhan_xet.py <thư mục đầu vào, có ppt.pptx>
In mọi nhận xét kèm số slide, ghi sổ nhan_xet.json trong thư mục đó. Làm xong cái nào thì điền "cach_xu_ly" của cái đó bằng một câu.
Chạy lại thì giữ phần đã điền. Không ghi tên người viết nhận xét."""
import sys,os,re,json,zipfile,hashlib,posixpath,unicodedata
from lxml import etree
ten=lambda e:etree.QName(e).localname if isinstance(e.tag,str) else ''
con=lambda e,*k:[x for x in e.iter() if ten(x) in k]
sach=lambda t:re.sub(r'[ \t\u00a0]+',' ',re.sub(r'[\u200b-\u200d\u2060\ufeff]','',unicodedata.normalize('NFC',t or ''))).strip()
def than(e):
    """chữ trong txBody nằm ngay dưới e, mỗi đoạn một dòng"""
    b=next((x for x in e if ten(x)=='txBody'),None)
    return sach('\n'.join(doan(b))) if b is not None else ''
def doan(b):return [''.join('\n' if ten(x)=='br' else x.text or '' for x in con(p,'t','br')) for p in b if ten(p)=='p']
def gan(e,vat):
    """nhận xét gắn vào vật nào trên slide"""
    o=[]
    for m in con(e,'spMk','picMk','graphicFrameMk','grpSpMk','cxnSpMk'):
        v=vat.get(m.get('id'))
        if v is None:continue
        k=ten(v);b=next((x for x in v if ten(x)=='txBody'),None);t='\n'.join(doan(b)) if b is not None else '';c=next((x for x in m.itersiblings() if ten(x)=='txMk'),None)
        if c is not None and c.get('len','').isdigit() and int(c.get('len')) and c.get('cp','').isdigit():
            d=sach(t[int(c.get('cp')):int(c.get('cp'))+int(c.get('len'))]);t=d or t
            o.append(f'chữ "{sach(t)[:80]}"')
        elif k=='pic':o.append('ảnh')
        elif k=='graphicFrame':o.append('bảng' if con(v,'tbl') else 'biểu đồ')
        elif k=='grpSp':o.append('nhóm hình')
        elif sach(t):x=' '.join(t.split());o.append(f'ô chữ "{x[:60]}{"…" if len(x)>60 else ""}"')
        else:o.append('hình, nét vẽ')
    return ', '.join(dict.fromkeys(o))
def doc(p):
    """[dict(slide, gan_vao, nhan_xet, tra_loi, da_xong)] theo thứ tự slide. Đọc cả nhận xét kiểu mới lẫn kiểu cũ của PowerPoint"""
    z=zipfile.ZipFile(p);co=set(z.namelist());X=lambda f:etree.fromstring(z.read(f),etree.XMLParser(huge_tree=True,resolve_entities=False))
    def rel(f):
        r=posixpath.join(posixpath.dirname(f),'_rels',posixpath.basename(f)+'.rels')
        return {e.get('Id'):(e.get('Type','').rsplit('/',1)[-1],posixpath.normpath(posixpath.join(posixpath.dirname(f),e.get('Target'))) if not e.get('Target','').startswith('/') else e.get('Target')[1:]) for e in X(r) if e.get('TargetMode')!='External'} if r in co else {}
    o=[];P='ppt/presentation.xml';R=rel(P);rid='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
    for so,s in enumerate(con(X(P),'sldId'),1):
        f=R.get(s.get(rid),('',''))[1];C=[g for _,g in rel(f).values() if re.search(r'/comments/[^/]+\.xml$',g) and g in co]
        if not C:continue
        vat={}
        for e in con(X(f),'cNvPr'):vat.setdefault(e.get('id'),e.getparent().getparent())
        for g in C:
            r=X(g);cu={}
            for e in r:
                if ten(e)!='cm':continue
                if e.get('id'):          # kiểu mới
                    a=dict(slide=so,gan_vao=gan(e,vat),nhan_xet=than(e),tra_loi=[t for x in con(e,'reply') if (t:=than(x))],da_xong=e.get('status') in('resolved','closed'))
                else:                    # kiểu cũ: chữ ở thẻ text, trả lời trỏ về nhận xét gốc bằng parentCm
                    t=sach(next((x.text for x in e if ten(x)=='text'),''));q=next(iter(con(e,'parentCm')),None);goc=cu.get((q.get('authorId'),q.get('idx'))) if q is not None else None
                    if goc is not None:
                        if t:goc['tra_loi'].append(t)
                        cu[e.get('authorId'),e.get('idx')]=goc;continue
                    a=cu[e.get('authorId'),e.get('idx')]=dict(slide=so,gan_vao='',nhan_xet=t,tra_loi=[],da_xong=False)
                if a['nhan_xet'] or a['tra_loi']:o.append(a)
    return o
def dong(a):return f'slide {a["slide"]}'+(f', gắn vào {a["gan_vao"]}' if a['gan_vao'] else '')+': '+' / '.join(' '.join(x.split()) for x in [a['nhan_xet'],*('trả lời: '+t for t in a['tra_loi'])] if x)
def so(V):
    """cập nhật nhan_xet.json theo PPT đang có, giữ cách xử lý đã điền; trả về danh sách"""
    p=V+'/ppt.pptx';f=V+'/nhan_xet.json';L=doc(p) if os.path.isfile(p) else [];cu={}
    if os.path.isfile(f):
        try:cu={x['ma']:x.get('cach_xu_ly') or '' for x in json.load(open(f,encoding='utf-8-sig'))}
        except (ValueError,KeyError,TypeError,AttributeError):raise SystemExit(f'DỪNG: {f} viết sai JSON, sửa lại rồi chạy tiếp')
    dem={}
    for a in L:
        k=json.dumps([a['gan_vao'],a['nhan_xet'],a['tra_loi']],ensure_ascii=False);dem[k]=dem.get(k,0)+1          # không tính số slide để chèn thêm slide vẫn nhận ra
        a['ma']=hashlib.sha1(f'{k}{dem[k]}'.encode()).hexdigest()[:10];a['cach_xu_ly']=str(cu.get(a['ma'],'')).strip()
    if L or cu:open(f,'w',encoding='utf-8').write(json.dumps(L,ensure_ascii=False,indent=1)+'\n')
    return L
def in_so(L):
    if not L:return 'PPT không có nhận xét (comment) nào.'
    xong=lambda a:a['cach_xu_ly'] or (a['da_xong'] and 'người duyệt đã đánh dấu xong trên PowerPoint');con_=[a for a in L if not xong(a)];o=[f'NHẬN XÉT CỦA NGƯỜI DUYỆT TRÊN PPT: {len(L)} cái, còn {len(con_)} cái chưa ghi cách xử lý.']
    for a in L:o+=[f'  {"[xong]" if xong(a) else "[CHƯA]"} {dong(a)}']+([f'         Cách xử lý: {xong(a)}'] if xong(a) else [])
    if con_:o.append('Làm theo từng cái rồi mở ảnh slide ra đối chiếu, điền "cach_xu_ly" trong nhan_xet.json. Nhận xét chưa rõ hoặc trái với PPT, kịch bản thì hỏi người dùng. CHƯA GIAO BÀI khi còn [CHƯA].')
    return '\n'.join(o)
def bao(V,f=None):
    """in sổ và ghi ra file f để giao kèm; PPT không có nhận xét thì im lặng"""
    L=so(V)
    if L:
        t=in_so(L);print('\n'+t)
        if f:open(f,'w',encoding='utf-8').write(t+'\n')
    elif f and os.path.isfile(f):os.remove(f)
if __name__=='__main__':
    if len(sys.argv)<2 or not os.path.isfile(sys.argv[1]+'/ppt.pptx'):sys.exit(__doc__)
    print(in_so(so(sys.argv[1])))
