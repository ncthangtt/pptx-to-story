"""Soát PPT với lời giảng TRƯỚC khi thu giọng. Chỉ tìm và liệt kê chỗ lệch để người soạn chốt, không sửa nội dung.
  python3 soat_noi_dung.py xem <đầu vào>            in từng slide: chữ, lời giảng, chỗ máy nghi; trích hình ra soat/ để mở xem
  python3 soat_noi_dung.py ghi <đầu vào> [mã bài]    đọc soat/ket_qua.json do AI viết sau khi xem, ghi <mã>_CAN_CHOT.docx gửi người soạn
Cách viết ket_qua.json: xem SOAT_NOI_DUNG.md. Lời lấy ở phần Ghi chú của PPT, trống thì lấy kich_ban.docx."""
import os,re,sys,pathlib,json,shutil,subprocess,tempfile,collections,unicodedata
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import giong,hinh_can
N=lambda s:unicodedata.normalize('NFC',s or '')
# ---- số viết bằng chữ
CS={'không':0,'một':1,'mốt':1,'hai':2,'ba':3,'bốn':4,'tư':4,'năm':5,'lăm':5,'nhăm':5,'sáu':6,'bảy':7,'bẩy':7,'tám':8,'chín':9}
SO='|'.join([*CS,'mười','mươi','trăm','nghìn','ngàn','linh','lẻ','phẩy']);DV=r'mét|giây|phút|giờ|km|ki ?lô ?mét|xăng|xen|mi ?li|gam|ki ?lô ?gam|kg|độ|phần trăm|%|lít|mol|vôn|ampe|oát|niu ?tơn|jun|năm|tuổi|người|triệu|tỉ|nghìn|héc'
def so_chu(t):
    """'hai mươi tám' thành 28; không đọc được thì None"""
    if 'phẩy' in t:
        a,b=t.split('phẩy',1);a=so_chu(a.strip());c=[CS.get(w) for w in b.split()];return None if a is None or not c or None in c else float(f'{a}.'+''.join(map(str,c)))
    v=nghin=tram=0;chuc=None
    for w in t.split():
        if w in CS:v=CS[w]
        elif w=='mười':chuc=10;v=0
        elif w=='mươi':chuc=v*10;v=0
        elif w=='trăm':tram=v*100;v=0
        elif w in('nghìn','ngàn'):nghin=(tram+(chuc or 0)+v or 1)*1000;tram=v=0;chuc=None
    return nghin+tram+(chuc or 0)+v
def cac_so(t,loi=False):
    """{giá trị: chữ gốc} các con số trong đoạn. Chữ số nằm trong kí hiệu (v0, H2O, t2) và số đề mục thì bỏ"""
    t=N(t);o={};q=re.sub(r'(?m)^\s*(?:câu|bài|phần|bước|hình|bảng)?\s*\d+(?:\.\d+)*[.):]\s','',t,flags=re.I);q=re.sub(r'(?i)\b(hình|bảng|bài|câu|phần|slide|trang|tr\.?|công thức|phương trình|sgk)\s*(số\s*)?\(?\d+(?:[.,]\d+)*\)?','',q);q=re.sub(r'\(\d{1,2}\)','',q)
    for m in re.finditer(r'(?<![\w.,])(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?(?:\.(\d{1,2})(?!\d))?(?=$|[^\w]|[a-zA-Z°%/]+(?:[^\w]|$))',q):o[float(m[1].replace('.','')+('.'+(m[2] or m[3]) if m[2] or m[3] else ''))]=m[0]
    if loi:
        for m in re.finditer(rf'(?<!\w)((?:(?:{SO})\s+)*(?:{SO}))\s+(?=(?:{DV})(?!\w))',q.lower()):
            v=so_chu(m[1])
            if v is not None:o.setdefault(float(v),q[m.start():m.end()+12].strip())
    return o
# ---- đọc bài
def doc(V):
    """[dict] từng slide PPT: chu [đoạn chữ], loi, tu, hinh [file trong soat/], minh_hoa"""
    from pptx import Presentation
    import nhap
    p=V+'/ppt.pptx'
    if not os.path.exists(p):sys.exit(f'DỪNG: không có {p}')
    P=Presentation(p);W,H=P.slide_width,P.slide_height
    KB=giong.loi_goc(V)
    try:kb=giong.doc_kich_ban(V,True)
    except Exception:kb={}
    MT=hinh_can.doc_mo_ta(V);R=V+'/soat';os.makedirs(R,exist_ok=True);o=[];VT=[nhap.vat(s,W,H) for s in P.slides];lap=collections.Counter(k for t in VT for k in {v.sha for v in t if v.loai in('anh','to') and v.sha});nen=lambda v:lap[v.sha]>max(2,len(VT)//5)          # hình lặp ở nhiều slide là trang trí
    for i,s in enumerate(P.slides,1):
        l0,t0=KB.get(i,('',''));T=nhap.thu_tu(VT[i-1]);C=[];A=[]
        for v in T:
            if v.loai=='chu':C.append(N(v.tho).strip())
            elif v.loai=='bang':C+=[' | '.join(nhap.bo(' '.join(c) if isinstance(c,list) else str(c)) for c in r) for r in v.bang]
            elif v.loai in('anh','to') and v.blob and not nen(v) and .012<v.w*v.h<.85:
                im=nhap.hinh_ppt(v.blob)
                if im is not None and min(im.size)>20:f=f'slide{i:02d}_hinh{len(A)+1}.png';im.convert('RGBA').save(f'{R}/{f}');A.append(f)
        o.append(dict(so=i,chu=C,loi=N(l0),tu=t0,hinh=A,minh_hoa=N(MT.get(i,'')),lech_nguon=t0!='kịch bản' and i in kb and tu(kb[i])!=tu(l0),bieu_do=any(v.loai in('bieu_do','do_hoa') for v in T)))
    return o
tu=lambda t:re.findall(r'[^\W_]+',N(t).lower())
def y_chinh(t):return {w for w in tu(t) if len(w)>1 and w not in giong.HU and not w.isdigit()}
def nghi(L,V):
    """{số slide: [chỗ máy nghi]}"""
    o=collections.defaultdict(list);nh=collections.defaultdict(list)
    for s in L:
        for m in set(re.findall(r'(?<![\w)])\((\d{1,2})\)',' \n '.join(s['chu']))):nh[m].append(s['so'])
    for m,x in nh.items():
        if len(x)>1:o[x[1]].append(f'nhãn ({m}) có ở slide {", ".join(map(str,x))}: cùng một công thức hay hai công thức khác nhau trùng số?')
    da=''
    for s in L:
        i=s['so'];c='\n'.join(s['chu']);l=s['loi'];da+='\n'+c;b=o[i].append;hinh=' (chưa tính chữ trong hình)' if s['hinh'] or s['bieu_do'] else ''
        if not l:b('chưa có lời giảng trong kịch bản lẫn Ghi chú')
        if s['lech_nguon']:b('lời trong kịch bản khác lời trong Ghi chú của PPT: hỏi thu theo bản nào')
        for m in re.finditer(r'(công thức|phương trình|biểu thức|hình|bảng|sơ đồ)\s*(?:số\s*)?\(?(\d+(?:\.\d+)?)\)?(?!\s*(?:chữ|nhật|vuông))',l+'\n'+c,re.I):
            k,n=m[1].lower(),m[2]
            if m.start()>=len(l) and re.match(rf'\s*{re.escape(m[0])}',c[m.start()-len(l)-1:],re.I) and (m.start()==len(l)+1 or c[m.start()-len(l)-2]=='\n'):continue       # chính là dòng tên hình
            if '.' in n:b(f'nhắc "{m[0].strip()}": có vẻ là số hình trong SGK, học sinh xem bài không thấy sách')
            elif k in('công thức','phương trình','biểu thức'):b(f'nhắc "{m[0].strip()}": '+(f'nhãn ({n}) có ở slide {", ".join(map(str,nh[n]))}, xem có đứng cạnh đúng công thức đang nói không' if nh.get(n) else f'không slide nào có nhãn ({n})'))
            elif not re.search(rf'{k}\s*{n}(?!\d)',da,re.I):b(f'nhắc "{m[0].strip()}" nhưng chưa slide nào có {k} mang số này')
        if l:
            a,d=cac_so('\n'.join(t for t in s['chu'] if not re.fullmatch(r'\W*\d{1,2}\W*',t))),cac_so(l,True);x=[t for v,t in d.items() if v not in a];y=[t for v,t in a.items() if v not in d and i>1]
            if x:b(f'lời có số mà chữ trên slide không có{hinh}: '+', '.join(dict.fromkeys(x)))
            if y:b('slide có số mà lời không đọc: '+', '.join(dict.fromkeys(y)))
            yl,yc=y_chinh(l),y_chinh(c+' '+s['minh_hoa'])
            for t in s['chu'][1:]:
                k=y_chinh(t)
                if len(k)>=5 and len(k&yl)<.35*len(k):b(f'chữ trên slide có vẻ không được nhắc trong lời: "{t[:110]}"')
            for t in re.split(r'(?<=[.!?])\s+|//|\n',l):
                k=y_chinh(t)
                if 1<i<len(L) and len(k)>=9 and len(k&yc)<.25*len(k):b(f'lời nói thêm ngoài slide: "{t.strip()[:110]}"')
        A=[t for t in '\n'.join(s['chu']).split('\n') if re.match(r'\s*[A-D][.)]\s*\S',t)]
        if len(A)>=3 and not re.search(r'đáp án|phản hồi',(c+l+s['minh_hoa']).lower()):b('câu trắc nghiệm chưa thấy ghi đáp án đúng (PPT có thể tô màu đáp án, mở slide xem)')
        if s['hinh'] or s['bieu_do']:b('có hình: mở ra đọc từng số, nhãn, đơn vị trong hình rồi so với chữ và lời')
    return o
def chup(V):
    """chụp slide PPT nếu máy có LibreOffice"""
    x=shutil.which('soffice') or shutil.which('libreoffice')
    if not x or not shutil.which('pdftoppm'):return False
    with tempfile.TemporaryDirectory() as T:
        try:
            shutil.copy(V+'/ppt.pptx',T);subprocess.run([x,f'-env:UserInstallation={pathlib.Path(T).resolve().as_uri()}/lo','--headless','--convert-to','pdf','--outdir',T,T+'/ppt.pptx'],capture_output=True,timeout=240,check=True);subprocess.run(['pdftoppm','-r','80','-png',T+'/ppt.pdf',T+'/s'],capture_output=True,timeout=120,check=True)
        except (subprocess.SubprocessError,OSError):return False
        F=sorted(f for f in os.listdir(T) if re.fullmatch(r's-\d+\.png',f))
        for f in F:shutil.copy(f'{T}/{f}',f'{V}/soat/slide{int(f[2:-4]):02d}.png')
        return bool(F)
def xem(V):
    import nhan_xet
    L=doc(V);G=nghi(L,V);co=chup(V);o=[];NX=nhan_xet.doc(V+'/ppt.pptx')
    for s in L:
        o+=[f'=== SLIDE {s["so"]}','CHỮ TRÊN SLIDE:']+['  '+t.replace('\n','\n  ') for t in s['chu']]+[f'LỜI GIẢNG ({s["tu"] or "không có"}):','  '+s['loi'].replace('\n','\n  ')]
        if any(a['slide']==s['so'] for a in NX):o+=['NHẬN XÉT CỦA NGƯỜI DUYỆT:']+['  - '+nhan_xet.dong(a)+(' (đã đánh dấu xong)' if a['da_xong'] else '') for a in NX if a['slide']==s['so']]
        if s['minh_hoa']:o+=['KỊCH BẢN TẢ HÌNH:','  '+s['minh_hoa'].replace('\n','\n  ')]
        if s['hinh']:o.append('HÌNH: '+', '.join('soat/'+f for f in s['hinh']))
        if G[s['so']]:o+=['MÁY NGHI, phải tự đọc lại mới kết luận:']+['  - '+x for x in dict.fromkeys(G[s['so']])]
        o.append('')
    k=[s['so'] for s in L if s['hinh'] or s['bieu_do']];o+=[('Ảnh chụp từng slide: soat/slideNN.png. Phông chữ và vị trí có thể lệch so với PowerPoint thật.' if co else 'Máy không có LibreOffice nên không chụp được slide: mở PPT để xem công thức và vị trí nhãn.'),f'Slide có hình phải mở xem: {", ".join(map(str,k)) or "không có"}.','Xem xong thì viết soat/ket_qua.json theo SOAT_NOI_DUNG.md rồi chạy lệnh ghi.']
    x='\n'.join(o);print(x);open(V+'/soat/_SOAT.txt','w',encoding='utf-8').write(x+'\n');return 0
LOAI={'so_lieu':'Số liệu lệch','tham_chieu':'Số thứ tự, tham chiếu','thieu_loi':'Lời thiếu','thua_loi':'Lời thừa','dap_an':'Đáp án','sgk':'Lệch SGK','chinh_ta':'Chính tả, câu chữ','khac':'Khác'}
def soat_kq(K,L):
    """lỗi trong ket_qua.json. Câu trích phải có thật trong bài"""
    E=[];g=lambda t:' '.join(tu(t));S={s['so']:s for s in L}
    if not isinstance(K,dict) or not isinstance(K.get('muc'),list):return ['cần có "muc": [danh sách chỗ lệch], để [] nếu không có']
    thieu=[s['so'] for s in L if (s['hinh'] or s['bieu_do']) and s['so'] not in (K.get('da_xem_hinh') or [])]
    if thieu:E.append(f'"da_xem_hinh" chưa có slide {", ".join(map(str,thieu))}. Mở hình ra đọc rồi mới ghi số slide vào')
    if not str(K.get('sgk') or '').strip():E.append('thiếu "sgk": ghi đã đối chiếu trang nào của sách nào, hoặc vì sao chưa đối chiếu được')
    for j,m in enumerate(K['muc'],1):
        s=S.get(m.get('slide')) if isinstance(m,dict) else None
        if not s:E.append(f'mục {j}: "slide" phải là số slide có trong PPT');continue
        if m.get('loai') not in LOAI:E.append(f'mục {j}: "loai" phải là một trong {", ".join(LOAI)}')
        for t in('van_de','de_xuat'):
            if not str(m.get(t) or '').strip():E.append(f'mục {j}: thiếu "{t}"')
        for t,x in(('tren_slide',' '.join(s['chu'])),('trong_loi',s['loi'])):
            if m.get(t) and g(m[t]) not in g(x):E.append(f'mục {j}: "{t}" trích "{m[t][:60]}" nhưng slide {s["so"]} không có câu này. Chép đúng nguyên văn')
        if m.get('loai')=='sgk' and not m.get('trong_sgk'):E.append(f'mục {j}: lệch SGK thì phải có "trong_sgk": sách ghi gì, trang mấy')
        if not any(m.get(t) for t in('tren_slide','trong_loi','trong_hinh','trong_sgk')) and m.get('loai') not in('thieu_loi','dap_an'):E.append(f'mục {j}: cần ít nhất một bằng chứng: tren_slide, trong_loi, trong_hinh hoặc trong_sgk')
    return E
def ghi(V,ma=None):
    p=V+'/soat/ket_qua.json'
    if not os.path.exists(p):sys.exit(f'DỪNG: chưa có {p}. Chạy lệnh xem trước')
    try:K=json.load(open(p,encoding='utf-8-sig'))
    except ValueError as e:sys.exit(f'DỪNG: ket_qua.json hỏng: {e}')
    L=doc(V);E=soat_kq(K,L)
    if E:print('CẦN SỬA ket_qua.json:\n  '+'\n  '.join(E));return 1
    if not ma and os.path.exists(V+'/ke_hoach.json'):ma=json.load(open(V+'/ke_hoach.json',encoding='utf-8-sig')).get('ma')
    ma=(ma or 'BAI').upper();ra=f'{V}/{ma}_CAN_CHOT.docx';M=sorted(K['muc'],key=lambda m:m['slide'])
    import docx
    from docx.shared import Pt,Cm
    from docx.enum.section import WD_ORIENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    D=docx.Document();c=D.sections[0];c.orientation=WD_ORIENT.LANDSCAPE;c.page_width,c.page_height=Cm(29.7),Cm(21);c.left_margin=c.right_margin=Cm(1.6);c.top_margin=c.bottom_margin=Cm(1.5);n=D.styles['Normal'];n.font.name='Arial';n.font.size=Pt(10.5);n.element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'),'Arial');n.paragraph_format.space_after=Pt(3)
    r=D.add_paragraph().add_run(f'{ma}: nội dung cần người soạn chốt trước khi thu giọng');r.bold=True;r.font.size=Pt(16)
    D.add_paragraph(f'{len(M)} chỗ cần chốt. Chưa có gì được sửa trong PPT và kịch bản. Người soạn ghi vào cột cuối: theo đề xuất, giữ nguyên, hoặc cách sửa khác.' if M else 'Không thấy chỗ lệch nào giữa chữ, hình và lời.');D.add_paragraph('Đối chiếu SGK: '+str(K['sgk']))
    if M:
        W=(1.4,3.1,9.6,6.6,5.6);t=D.add_table(1,5);t.style='Table Grid';t.autofit=False;h=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(h)
        for o,x in zip(t.rows[0].cells,('Slide','Loại','Chỗ lệch','Đề xuất','Người soạn chốt')):o.paragraphs[0].add_run(x).bold=True;s=OxmlElement('w:shd');s.set(qn('w:val'),'clear');s.set(qn('w:fill'),'E3EAF2');o._tc.get_or_add_tcPr().append(s)
        for m in M:
            R=t.add_row();x=OxmlElement('w:cantSplit');R._tr.get_or_add_trPr().append(x);C=R.cells;C[0].text=str(m['slide']);C[1].text=LOAI[m['loai']];C[2].text=str(m['van_de']);C[3].text=str(m['de_xuat'])
            for k,nh in(('tren_slide','Trên slide'),('trong_hinh','Trong hình'),('trong_loi','Trong lời'),('trong_sgk','SGK')):
                if m.get(k):q=C[2].add_paragraph();q.add_run(nh+': ').bold=True;q.add_run(f'"{m[k]}"' if k in('tren_slide','trong_loi') else str(m[k]))
        for o,w in zip(t.columns,W):o.width=Cm(w)
        for R in t.rows:
            for o,w in zip(R.cells,W):o.width=Cm(w)
    D.core_properties.author='';D.core_properties.title=f'{ma}: nội dung cần chốt';D.save(ra);print(f'{len(M)} chỗ cần chốt. Gửi người soạn: {ra}')
    for m in M:print(f'  slide {m["slide"]}: {m["van_de"]} Đề xuất: {m["de_xuat"]}')
    return 0
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)==2 and a[0]=='xem':sys.exit(xem(a[1].rstrip('/')))
    if len(a) in(2,3) and a[0]=='ghi':sys.exit(ghi(a[1].rstrip('/'),*a[2:]))
    sys.exit(__doc__)
