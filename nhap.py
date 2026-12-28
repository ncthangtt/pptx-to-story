"""Tạo bản nháp kế hoạch từ PPTX: python3 nhap.py <thư mục đầu vào> <mã bài> [mã môn] [--de-len]
Đọc ppt.pptx, hinh_anh/, giong/, kich_ban.docx, rồi ghi ke_hoach.json. Mọi chữ, bảng, ảnh trên PPT đều được xếp vào đúng slide; thứ nào bỏ qua thì in ra."""
import sys,os,re,io,json,hashlib,collections,unicodedata
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pptx import Presentation
from pptx.util import Emu
from PIL import Image
import giong,phan_cap,hinh_can,mau_bo_cuc
HERE=os.path.dirname(os.path.abspath(__file__));MON=json.load(open(HERE+'/mon/mon.json',encoding='utf-8'))
sys.path.insert(0,HERE)
from dung import tim_mon
CT=[('vật lý','vật lí'),('Vật lý','Vật lí'),('VẬT LÝ','VẬT LÍ'),('địa lý','địa lí'),('Địa lý','Địa lí'),('ĐỊA LÝ','ĐỊA LÍ'),('quản lý','quản lí'),('xử lý','xử lí'),('lý thuyết','lí thuyết'),('Lý thuyết','Lí thuyết'),
 ('hóa','hoá'),('Hóa','Hoá'),('HÓA','HOÁ'),('hòa','hoà'),('Hòa','Hoà'),('HÒA','HOÀ'),('khỏe','khoẻ'),('Khỏe','Khoẻ'),('hủy','huỷ'),('Hủy','Huỷ'),('thủy','thuỷ'),('Thủy','Thuỷ'),('THỦY','THUỶ')]
def chinh_ta(t):
    for a,b in CT:t=re.sub(r'(?<!\w)'+a+r'(?!\w)',b,t)
    t=re.sub(r'(?<!\w)([Kk])ỹ(?!\w)',r'\1ĩ',t);t=re.sub(r'(?<![\w–-])-(?=\d)','−',t);t=re.sub(r'[ \t\u00a0]+',' ',t);return re.sub(r' ([,.;:!?])(?!\.)',r'\1',t)
def thoat(t):return re.sub(r'([_^~*\\])',r'\\\1',t)   # ký tự trùng với dấu định dạng của kế hoạch
def doan_chu(p,dam_ca):
    """một đoạn PPT thành chuỗi có **đậm**, _dưới_, ^trên^"""
    o='';tr=None
    for r in p.runs:
        if not r.text:continue
        b=r._r.find('.//{http://schemas.openxmlformats.org/drawingml/2006/main}rPr');bl=int(b.get('baseline') or 0) if b is not None else 0;t=thoat(r.text.replace('\x0b',' ').replace('\n',' '));dam=bool(r.font.bold) and not dam_ca
        k=(dam,'_' if bl<0 else '^' if bl>0 else '');i=len(t)-len(t.lstrip());j=len(t.rstrip())
        lo=t[i:j]
        if not lo:o+=' ' if t else '';continue
        if k[1]:lo=k[1]+lo+k[1]
        if dam:lo='**'+lo+'**'
        o+=t[:i]+lo+t[j:]
    o=re.sub(r'\*\*( *)\*\*',r'\1',o).replace('__','').replace('^^','');o=re.sub(r'^(\*\*)?[❱❳►▶➤•]\s*',r'\1',o)
    return chinh_ta(o).strip()
def so_tu_dong(ps):
    """số thứ tự mà PowerPoint tự đánh, vì nó không nằm trong chữ: ['1. ', '2. ', ''...]"""
    o=[];k=0;N='{http://schemas.openxmlformats.org/drawingml/2006/main}'
    for p in ps:
        q=p._p.find(N+'pPr');a=q.find(N+'buAutoNum') if q is not None else None
        if a is None:o.append('');k=0;continue
        k=k+1 if k else int(a.get('startAt') or 1);y=a.get('type') or '';la=['','I','II','III','IV','V','VI','VII','VIII','IX','X']
        o.append((la[k] if 'roman' in y and k<11 else chr(96+k) if 'alphaLc' in y else chr(64+k) if 'alphaUc' in y else str(k))+(') ' if 'ParenR' in y else '. '))
    return o
def gach(p):
    q=p._p.find('{http://schemas.openxmlformats.org/drawingml/2006/main}pPr')
    return q is not None and (q.find('{http://schemas.openxmlformats.org/drawingml/2006/main}buChar') is not None)
def noi_dong(D):
    """nối các đoạn bị ngắt giữa câu: dòng trước không có dấu kết, dòng sau bắt đầu bằng chữ thường"""
    o=[]
    for d in D:
        if o and not d.startswith('- ') and re.match(r'(\*\*)?[a-zà-ỹđ(]',d) and not re.search(r'[.:;!?…](\*\*)?$',o[-1]) and len(D)>1 and d[0]!='(':o[-1]+=' '+d
        else:o.append(d)
    return o
class V:
    """một vật trên slide PPT, toạ độ tính theo phần của slide (0..1)"""
    def __init__(v,loai,l,t,w,h,**k):v.loai,v.l,v.t,v.r,v.b=loai,l,t,l+w,t+h;v.w,v.h=w,h;v.__dict__.update(k)
def vat(slide,W,H):
    o=[]
    def di(shs,f):
        for x in shs:
            l,t,w,h=[(q or 0) for q in(x.left,x.top,x.width,x.height)];a,b,sx,sy=f;l,t,w,h=a+l*sx,b+t*sy,w*sx,h*sy
            if x.shape_type==6:
                g=x._element.grpSpPr.find('{http://schemas.openxmlformats.org/drawingml/2006/main}xfrm');c,e=(g.find('{http://schemas.openxmlformats.org/drawingml/2006/main}chOff'),g.find('{http://schemas.openxmlformats.org/drawingml/2006/main}chExt')) if g is not None else (None,None)
                if c is not None and int(e.get('cx')) and int(e.get('cy')):kx,ky=w/int(e.get('cx')),h/int(e.get('cy'));di(x.shapes,(l-int(c.get('x'))*kx,t-int(c.get('y'))*ky,kx,ky))
                else:di(x.shapes,f)
                continue
            P=(l/W,t/H,w/W,h/H)
            if getattr(x,'has_table',False) and x.has_table:
                T=[]
                for r in x.table.rows:
                    q=[]
                    for c in r.cells:
                        d=[doan_chu(p,not T) for p in c.text_frame.paragraphs];d=[y for y in d if y];q.append(d[0] if len(d)==1 else d or '')
                    T.append(q)
                gop=any(c.is_merge_origin for r in x.table.rows for c in r.cells);o.append(V('bang',*P,bang=T,gop=gop));continue
            anh=None
            if x.shape_type==13 or hasattr(x,'image'):
                try:anh=x.image.blob
                except Exception:anh=None
            if anh:o.append(V('anh',*P,blob=anh,sha=hashlib.sha1(anh).hexdigest(),alt=re.sub(r'(?s).*(do AI tạo|AI-generated).*','',(x._element.xpath('.//p:cNvPr/@descr') or [''])[0])));continue
            to=x._element.xpath('./p:spPr/a:blipFill/a:blip/@r:embed') if x.shape_type!=13 else []
            if to:                                      # hình vẽ được tô bằng ảnh (Canva hay xuất kiểu này): nhiều khi là cả một dòng chữ
                try:b=x.part.related_part(to[0]).blob
                except KeyError:b=None
                if b:o.append(V('to',*P,blob=b,sha=hashlib.sha1(b).hexdigest()))
            if x.has_text_frame and x.text_frame.text.strip():
                ps=[p for p in x.text_frame.paragraphs if p.text.strip()];sz=[r.font.size.pt for p in ps for r in p.runs if r.font.size and r.text.strip()];dam=[bool(r.font.bold) for p in ps for r in p.runs if r.text.strip()]
                dc=bool(dam) and all(dam);z=x.text_frame.text.strip()
                if x.shape_type!=17 and not x.is_placeholder and len(z)<70 and P[2]*P[3]>.01 and re.match(r'(thêm |chèn )?(hình|ảnh)\b(?!.*\d+\.\d)',z,re.I):o.append(V('anh',*P,blob=None,sha=None,tho=z,alt=re.sub(r'^(thêm |chèn )?(hình ảnh|hình|ảnh)\s*','',z,flags=re.I)));continue
                D=[('- ' if gach(p) else '')+re.sub(r'^\s*[-–•]\s+','- ',doan_chu(p,dc)) if not re.match(r'^\s*[-–•]\s',p.text) else '- '+re.sub(r'^\s*[-–•]\s+','',doan_chu(p,dc)) for p in ps];D=[s_+d if s_ and not d.startswith('- ') else d for s_,d in zip(so_tu_dong(ps),D)];D=noi_dong([d for d in D if bo(d).strip('- ❱❳►')])
                if not D:continue
                o.append(V('chu',*P,D=D,tho=z,pt=max(sz) if sz else 0,dam=dc,ph=x.is_placeholder and x.placeholder_format.type in(1,3)));continue
            if x.shape_type in(3,) or getattr(x,'has_chart',False) and x.has_chart:o.append(V('bieu_do',*P));continue
            if x.shape_type==1 and .012<P[2]*P[3]<.6:o.append(V('khung',*P));continue
            if 'graphicFrame' in x._element.tag:o.append(V('do_hoa',*P))
    di(slide.shapes,(0,0,1,1));return o
def thu_tu(L):
    """thứ tự đọc: gom thành hàng theo mép trên rồi đi từ trái sang phải; cột cao đứng cạnh nhau thì đọc hết cột trái trước"""
    L=sorted(L,key=lambda v:(v.t,v.l));o=[]
    while L:
        a=L[0];h=[v for v in L if v.t<a.t+min(max(a.h*.45,.05),.12)];h.sort(key=lambda v:v.l);o+=h;L=[v for v in L if v not in h]
    return o
KHONG_CHU=re.compile(r'^[\W\d_]*$');bo=lambda x:re.sub(r'\\(.)',r'\1',re.sub(r'(?<!\\)(\*\*|[_^~])','',x))
def ten_anh(D,n):
    """{slide: [tên file]} theo số slide trong tên: Slide8_1.png, 8.1.png, slide 4.1.png"""
    o=collections.defaultdict(list);thua=[]
    for f in sorted(os.listdir(D),key=lambda x:[int(q) if q.isdigit() else q.lower() for q in re.split(r'(\d+)',x)]) if os.path.isdir(D) else []:
        if not f.lower().endswith(('.png','.jpg','.jpeg','.webp','.gif','.bmp')):continue
        m=re.match(r'\s*(?:s[lide]{2,5}|trang|hình|hinh|anh|ảnh)?[ _.-]*(\d+)',os.path.splitext(f)[0],re.I);i=int(m[1]) if m else 0
        (o[i] if 1<=i<=n else thua).append(f)
    return o,thua
def chu_thich_anh(D):
    """{tên ảnh không đuôi: chú thích} thiết kế ghi ở cột CHÚ THÍCH của nguon_anh_goc.csv"""
    import csv
    p=D+'/nguon_anh_goc.csv';o={}
    if not os.path.exists(p):return o
    R=list(csv.reader(open(p,encoding='utf-8-sig',errors='replace')))
    if not R:return o
    j=next((k for k,x in enumerate(R[0]) if 'chú thích' in x.lower()),None);t=next((k for k,x in enumerate(R[0]) if 'tên ảnh' in x.lower() or 'tên file' in x.lower()),None)
    if j is None or t is None:return o
    return {os.path.splitext(r[t].strip())[0].lower():r[j].strip() for r in R[1:] if len(r)>max(j,t) and r[t].strip() and r[j].strip()}
def hinh_to(D,i,L,BC):
    """hình vẽ tô ảnh trên PPT: phần lớn là trang trí, nhưng có khi là cả một câu chữ lưu thành ảnh. Không tự đưa vào bài, trích ra cho người xem"""
    T=[]
    for v in L:
        dai=v.w*16>v.h*9*5
        if not(.012<v.w*v.h<.8 and (dai or v.w*v.h>.05)):continue
        im=hinh_ppt(v.blob)
        if im is None or min(im.size)<8:continue
        os.makedirs(D+'/can_xem',exist_ok=True);f=f'slide{i:02d}_{len(T)+1}.png';im.convert('RGBA').save(D+'/can_xem/'+f);T.append((f,dai))
    if T:BC.append(f'slide {i}: {len(T)} hình tô ảnh trên PPT CHƯA đưa vào bài, xem can_xem/slide{i:02d}_*.png'+(f'. Có thể là CÂU CHỮ lưu thành ảnh, cần gõ lại: {", ".join(f for f,d in T if d)}' if any(d for _,d in T) else ''))
def soi_so_anh(D,A,thua,S,CT,BC):
    """số slide trong tên ảnh có khớp slide PPT không: ảnh mang số lớn hơn số slide, và chú thích của ảnh giống chữ ở slide khác hơn"""
    n=len(S);lon=[f for f in thua if (m:=re.search(r'\d+',f)) and int(m[0])>n]
    if lon:BC.append(f'CÓ THỂ CẢ BỘ ẢNH LỆCH SỐ: {", ".join(lon[:6])}{"..." if len(lon)>6 else ""} mang số lớn hơn số slide của PPT ({n}). Có thể thiết kế đánh số theo bản PPT cũ. Mở từng ảnh ra so với slide trước khi dựng')
    tu=lambda t:[w for w in re.findall(r'[^\W\d_]+',t.lower())];chu=[' '.join(' '.join(getattr(v,'D',[]))+' '+' '.join(str(c) for r in getattr(v,'bang',[]) for c in r) for v in s) for s in S]
    B=[set(zip(q,q[1:]))|set(q) for t in chu for q in[tu(bo(t))]];df=collections.Counter(x for b in B for x in b)
    for i,F in sorted(A.items()):
        for f in F:
            c=CT.get(os.path.splitext(f)[0].lower())
            if not c:continue
            q=tu(c);T=set(zip(q,q[1:]))|{w for w in q if len(w)>1};d=[sum(1/df[x]**2 for x in T&b) for b in B];k=max(range(n),key=lambda k:d[k])
            if k+1!=i and d[k]>max(1.2,2.5*d[i-1]):BC.append(f'ảnh {f}: chú thích của thiết kế là "{c[:80]}", giống nội dung slide {k+1} hơn slide {i}. Có thể lệch số slide')
def soi_go_sai(D,S):
    """chữ trên slide viết khác dấu với kịch bản (vân chuyển, vận chuyển) và chữ không phải âm tiết tiếng Việt (đpá)"""
    KB=' '.join(giong.doc_kich_ban(D).values());g=lambda t:''.join(c for c in unicodedata.normalize('NFD',t.replace('đ','d')) if not unicodedata.combining(c));tu=lambda t:re.findall(r'[^\W\d_]+|[^\w\s]+',unicodedata.normalize('NFC',t).lower());o=[]
    W=tu(KB);CO={dau_moi(x) for x in W};C=collections.Counter(zip(W,W[1:]));theo=collections.defaultdict(collections.Counter)
    for (a,b),c in C.items():theo[g(a),g(b)][a,b]+=c
    for i,s in enumerate(S,1):
        for t in [d for v in s for d in getattr(v,'D',[])]+[str(c) for v in s for r in getattr(v,'bang',[]) for c in r]:
            q=tu(bo(t))
            for a,b in zip(q,q[1:]):
                k=theo.get((g(a),g(b)))
                if k and a.isalpha() and b.isalpha() and (a,b) not in k and not {dau_moi(a),dau_moi(b)}<=CO and dau_moi(a+' '+b) not in {dau_moi(' '.join(x)) for x in k}:o.append(f'slide {i}: trên PPT viết "{a} {b}", kịch bản viết "{" ".join(k.most_common(1)[0][0])}"')
            for w in q:
                if w.isalpha() and re.search(r'[À-ỹđ]',w) and re.search('[aeiouy]',g(w)) and not AM_TIET.match(g(w)):o.append(f'slide {i}: "{w}" không phải âm tiết tiếng Việt, có thể gõ sai')
    return list(dict.fromkeys(o))
AM_TIET=re.compile(r'^(ngh|ng|nh|gh|gi|ch|kh|ph|qu|th|tr|[bcdghklmnprstvx])?(uy|uye|uya|oai|oay|oao|oeo|uay|uoi|uou|ieu|yeu|uyu|uay|[aeiouy]{1,3})(ng|nh|ch|[cmnpt])?$')
def dau_moi(t):
    """hoá và hóa, thuỷ và thủy là một: đưa dấu thanh về cuối âm tiết"""
    o=[]
    for w in t.split():
        d=unicodedata.normalize('NFD',w);th=[c for c in d if c in '\u0300\u0301\u0303\u0309\u0323'];o.append(unicodedata.normalize('NFC',''.join(c for c in d if c not in th))+''.join(th))
    return ' '.join(o).replace('y','i')
def nho(im):
    im=im.convert('RGBA');n=Image.new('RGBA',im.size,'white');n.alpha_composite(im);return list(n.convert('L').resize((12,12)).tobytes())
def giong_anh(a,b):
    x,y=nho(a),nho(b);mx,my=sum(x)/144,sum(y)/144;s=sum((p-mx)*(q-my) for p,q in zip(x,y));d=(sum((p-mx)**2 for p in x)*sum((q-my)**2 for q in y))**.5;return s/d if d else 0
def hinh_ppt(b):
    try:im=Image.open(io.BytesIO(b));im.load();return im
    except Exception:return None
def ten_rieng(t,S):
    """viết hoa lại tên riêng trong câu đã đổi sang chữ thường, dựa vào cách viết ở các slide khác"""
    H=collections.Counter()
    for s in S:
        for v in s:
            for d in getattr(v,'D',[]) or [x for r in getattr(v,'bang',[]) for c in r for x in(c if isinstance(c,list) else [c])]:
                if not bo(d).isupper():H.update(re.findall(r'(?<=[a-zà-ỹđ,] )[^\W\d_]+',bo(d)))
    return ' '.join([t.split()[0]]+[w[:1].upper()+w[1:] if H[re.sub(r'\W','',w)[:1].upper()+re.sub(r'\W','',w)[1:]]>H[re.sub(r'\W','',w)] else w for w in t.split()[1:]])
def so_thu_tu(v,L):
    """chữ chỉ là số thứ tự trang trí (1, 2, 3 trong vòng tròn), không phải số liệu"""
    S=sorted({int(x) for u in L if u.loai=='chu' for x in[''.join(u.D).strip(' .)')] if x.isdigit() and len(x)<3});x=''.join(v.D).strip(' .)')
    return x.isdigit() and len(x)<3 and S[0]>0 and (len(S)==1 and S[0]<13 or len(S)>1 and S[-1]-S[0]==len(S)-1)
def bang_roi(C):
    """các ô chữ rời xếp thành lưới (bảng giả): trả về (bảng, các vật đã dùng) hoặc None"""
    U=[c for c in C if len(bo(' '.join(c.D)))<40]
    if len(U)<6:return None
    def cum(k,s):
        o=[]
        for c in sorted(U,key=k):
            if o and k(c)-k(o[-1][-1])<s:o[-1].append(c)
            else:o.append([c])
        return o
    Y=cum(lambda c:(c.t+c.b)/2,.045);Y=[y for y in Y if len(y)>=3]
    if len(Y)<2:return None
    U=[c for y in Y for c in y];X=cum(lambda c:(c.l+c.r)/2,.06)
    if len(X)<3 or len(U)<.8*len(X)*len(Y) or len(U)>len(X)*len(Y):return None
    T=[[next((' '.join(c.D) for c in y if c in x),'') for x in X] for y in Y]
    return (T,U) if sum(bool(v) for r in T for v in r)==len(U) else None
def so_sanh_roi(C,P):
    """các ô chữ rời xếp thành bảng so sánh: hàng tên đối tượng ở trên, cột tiêu chí bên trái. Trả về (khối theo bố cục ma_tran, các vật đã dùng) hoặc None"""
    N=[c for c in C if c.dam and len(c.D)==1 and len(bo(c.D[0]))<40];gx=lambda v:(v.l+v.r)/2;gy=lambda v:(v.t+v.b)/2;tot=None
    for a in N:
        cot=sorted([c for c in N if abs(c.t-a.t)<.025],key=gx)
        if not 2<=len(cot)<=4:continue
        hang=sorted([c for c in N if c not in cot and c.t>a.t and gx(c)<cot[0].l+.02 and gx(c)<.2],key=gy)
        if 2<=len(hang)<=5 and max(map(gx,hang))-min(map(gx,hang))<.07 and (tot is None or len(cot)>len(tot[0])):tot=cot,hang
    if not tot:return None
    cot,hang=tot;kc=min(gx(b)-gx(a) for a,b in zip(cot,cot[1:]));O={};da=[*cot,*hang]
    for v in sorted([c for c in C if c not in da]+[p for p in P if getattr(p,'file',None)],key=lambda v:v.t):
        x=min(cot,key=lambda c:abs(gx(c)-gx(v)));y=min(hang,key=lambda c:abs(gy(c)-gy(v)))
        if v.loai=='chu' and (abs(gx(x)-gx(v))>.35*kc or v.w>1.25*kc):continue
        b=O.setdefault((id(y),id(x)),dict(tieu_chi=bo(y.D[0]).strip(': '),nhan=bo(x.D[0]).strip(': ')))
        if v.loai=='chu':b['chu']=b.get('chu',[])+v.D
        elif 'anh' in b:continue
        else:
            b['anh']=v.file
            if hasattr(v,'ct'):b['chu_thich']=v.ct
        da.append(v)
    if sum('chu' in b for b in O.values())<.75*len(cot)*len(hang):return None
    B=[O[id(y),id(x)] for y in hang for x in cot if (id(y),id(x)) in O]
    for b in B:
        if len(b.get('chu',[]))==1:b['chu']=b['chu'][0]
    return B,da
SO={}                                                   # số thứ tự trang trí của từng slide, không phải chữ nhưng cho biết các ô có thứ tự
def lam(D,ma,mon):
    VTA.clear();SO.clear();pr=Presentation(D+'/ppt.pptx');n=len(pr.slides);W,H=pr.slide_width,pr.slide_height;S=[vat(s,W,H) for s in pr.slides];BC=[];A,thua=ten_anh(D+'/hinh_anh',n);dem=collections.Counter(x for s in S for x in {v.sha for v in s if v.loai in('anh','to')})
    lap=collections.Counter(x for s in S for x in {' '.join(v.D) for v in s if v.loai=='chu' and v.t>.88});KQ=[];K=dict(ma=ma,mon=mon,ten='',chuong='',can_xem_lai=[],slide=KQ);dung_anh=set();CT=chu_thich_anh(D);soi_so_anh(D,A,thua,S,CT,BC)
    for i,L in enumerate(S,1):
        hinh_to(D,i,[v for v in L if v.loai=='to' and dem[v.sha]<3],BC);L[:]=[v for v in L if v.loai!='to'];bao=[];tt=[]
        for v in L:
            if v.loai=='anh' and v.sha and (dem[v.sha]>=max(3,n*.3) or v.w*v.h>.8 or v.w*v.h<.004):
                bao.append('ảnh trang trí hoặc nền')
                if v.w*v.h>.8 and dem[v.sha]<3 and i>1:BC.append(f'slide {i}: ảnh nền riêng của slide này bị bỏ qua. Nếu trong nền có hình minh hoạ thì cắt ra, đưa vào hinh_anh/ rồi thêm "anh"')
                continue
            if v.loai=='chu' and (lap[' '.join(v.D)]>=max(3,n*.4) or so_thu_tu(v,L) or re.match(r'^[A-Z❱❳►]$',bo(''.join(v.D)).strip())):bao.append('chữ "'+' '.join(v.D)[:20]+'"');SO.setdefault(i,[]).extend([v]*so_thu_tu(v,L));continue
            if v.loai in('bieu_do','do_hoa'):BC.append(f'slide {i}: CÓ BIỂU ĐỒ hoặc SmartArt, chưa đọc được. Chụp thành ảnh rồi thêm vào hinh_anh/');continue
            if v.loai=='chu' and any(u.loai=='chu' and u.D==v.D for u in tt):bao.append('chữ lặp lại');continue
            tt.append(v)
        chu=[v for v in tt if v.loai=='chu'];tron=' '.join(' '.join(v.D) for v in chu);td=next((v for v in chu if re.match(r'^(MỤC TIÊU|NỘI DUNG)( BÀI HỌC| CHÍNH)?$',bo(' '.join(v.D)).strip().upper())),None) or next((v for v in chu if v.ph),None)
        if td is None and chu:
            tren=[v for v in chu if v.t<.3 and len(bo(' '.join(v.D)))<110];m=max([v.pt for v in tren] or [0]);td=next((v for v in sorted(tren,key=lambda v:v.t) if v.pt>=m*.92),None) or max(chu,key=lambda v:v.pt)
        ten=' '.join(td.D).strip('- ') if td else f'Slide {i}';ten0=re.sub(r'\s+',' ',ten);o=dict(kieu='noi_dung',tieu_de=ten0)
        if td is not None and len(td.D)>1 and re.match(r'^(MỤC TIÊU|NỘI DUNG)( BÀI HỌC| CHÍNH)?$',bo(td.D[0]).strip().upper()):ten0=td.D[0];q_=V('chu',td.l,td.t+.05,td.w,td.h,D=td.D[1:],pt=td.pt,dam=False,ph=False);tt.append(q_)
        con=[v for v in tt if v is not td];cchu=[v for v in con if v.loai=='chu']
        # ---- slide bìa
        if i==1:
            T=sorted(chu,key=lambda v:v.t);ch=next((v for v in T if re.match(r'\s*(chương|chủ đề|phần)\b',bo(' '.join(v.D)),re.I)),None);b=[v for v in T if v is not ch];bai=next((v for v in b if re.match(r'\s*bài\s*\d+',bo(' '.join(v.D)),re.I)),None);C=max(b,key=lambda v:v.pt) if b else None
            ten=' '.join(C.D) if C else ma
            if bai is not None:tb=' '.join(bai.D);ten=tb if bai is C else re.sub(r'[\s.:]+$','',tb)+': '+ten if len(bo(tb))<12 else tb
            ten=bo(ten);ten=re.sub(r'^\s*bài\s*(\d+)\s*[.:\-–]*\s*',lambda m:f'Bài {m[1]}: ',ten,flags=re.I);da=[v for v in T if v in(ch,bai,C)]
            a,_,c=ten.partition(': ');c=c or a
            if c.isupper():c=ten_rieng(c.capitalize(),S);BC.append('slide 1: tên bài trên PPT viết hoa toàn bộ, đã đổi sang chữ thường. Xem lại tên riêng (Việt Nam, van der Waals,...) trong "ten"')
            K['ten']=f'{a}: {c}' if a!=c and a.lower().startswith('bài') else c;K['chuong']=bo(' '.join(ch.D)).upper() if ch else ''
            m=re.search(r'B(\d+)$',ma,re.I)
            if m and not re.match(r'Bài \d',K['ten']):K['ten']=f'Bài {int(m[1])}: '+K['ten'];BC.append(f'slide 1: PPT không ghi số bài, lấy "Bài {int(m[1])}" từ mã bài {ma}')
            if not ch:BC.append('slide 1: PPT không có tên chương. Điền "chuong" trong ke_hoach.json nếu bìa cần dòng này')
            khac=[bo(' '.join(v.D)) for v in T if v not in da]
            if khac:BC.append('slide 1: chữ chưa đưa vào bìa, vì bìa chỉ có tên chương và tên bài: '+' | '.join(khac)[:200])
            if [v for v in tt if v.loai=='anh']:BC.append('slide 1: bìa dùng hình của template, ảnh trên PPT không được đưa vào')
            KQ.append(dict(kieu='bia'));continue
        up=bo(ten0).upper();ma_da=[re.match(r'^([A-F])\s*[.)]\s*(.+)',bo(d)) for v in cchu for d in v.D]
        goc=[d for v in thu_tu(cchu) for d in v.D]
        # ---- câu hỏi trắc nghiệm có sẵn trong PPT
        da=[m for m in ma_da if m]
        if len({m[1] for m in da})>=3 and sorted(m[1] for m in da)==list('ABCDEF'[:len(da)]):
            da.sort(key=lambda m:m[1]);hoi=[d for v in thu_tu(cchu) for d in v.D if not re.match(r'^[A-F]\s*[.)]',bo(d))];cau=hoi or [ten0]
            o=dict(kieu='trac_nghiem',tieu_de=ten0 if hoi else 'Câu hỏi',cau_hoi=cau,dap_an=[re.sub(r'^(\*\*)?[A-F]\s*[.)]\s*(\*\*)?\s*','',next(d for v in cchu for d in v.D if re.match(r'^'+m[1]+r'\s*[.)]',bo(d)))) for m in da],dung=[]);BC.append(f'slide {i}: câu trắc nghiệm, PPT không ghi đáp án đúng ở dạng đọc được. Điền "dung", ví dụ ["B"]')
        elif re.search(r'MỤC TIÊU',up) and cchu and not any(v.loai=='bang' for v in con):o=dict(kieu='muc_tieu',tieu_de=ten0,y=[re.sub(r'^- ','',d) for d in goc if not KHONG_CHU.match(d) and not bo(d).endswith(':')],**({'phu':ph_} if (ph_:=next((d for d in goc if bo(d).endswith(':')),None)) else {}))
        elif re.search(r'NỘI DUNG BÀI|NỘI DUNG CHÍNH|^NỘI DUNG$|MỤC LỤC',up) and cchu:
            Y=[];g=[re.sub(r'^- ','',d) for d in goc]
            nh=[bool(re.match(r'^(phần\s+)?([ivx]+|\d+)\s*[.:]?$',bo(d),re.I)) for d in g]
            if sum(nh)*2==len(g):a=[d for d,x in zip(g,nh) if x];b=[d for d,x in zip(g,nh) if not x];Y=[[x.strip('.: '),y] for x,y in zip(a,b)]
            else:
                for d in g:m=re.match(r'^((?:phần\s+)?(?:[ivx]+|\d+))\s*[.:—–-]\s*(.+)$',bo(d),re.I);Y.append([m[1],m[2]] if m else d)
            o=dict(kieu='noi_dung_bai',tieu_de=ten0,y=Y)
        elif not [v for v in con if v.loai not in('chu','khung')] and len(bo(tron).split())<=26 and (re.match(r'\s*(PHẦN\b|[IVX]+\s*\.)',bo(tron).strip().upper()) or len(chu)<=2 and len(bo(tron).split())<=14):
            t=[bo(d) for v in thu_tu(chu) for d in v.D] or [ten0];k=next((x for x in t if re.match(r'\s*(phần|chương)\s+[ivx\d]+\s*[.:]?\s*$',x,re.I)),None);r=[x for x in t if x is not k];o=dict(kieu='phan',tieu_de=(k.strip('.: ')+'. '+r[0] if k and r else t[0]))
            if len(r)>1:o['phu']=r[1:] if k else t[1:]
        else:
            o['khoi']=khoi(i,con,A,D,BC,dung_anh,bao,o);Y=o['khoi'][1:]
            if re.match(r'\s*(PHẦN|CHƯƠNG)\s+[IVX\d]+',bo(ten0).upper()) and 2<=len(Y)<=4 and all(set(b)<={'chu','so'} and isinstance(b['chu'],str) for b in o['khoi']) and len(bo(o['khoi'][0]['chu']))>40 and all(len(bo(b['chu']))<45 for b in Y):o=dict(kieu='phan',tieu_de=ten0,phu=o['khoi'][0]['chu'],y=[[b['so'],bo(b['chu'])] if b.get('so') else bo(b['chu']) for b in Y])
        if o['kieu'] in('muc_tieu','noi_dung_bai','phan','trac_nghiem'):
            if A.get(i):BC.append(f'slide {i}: thiết kế gửi ảnh {", ".join(A[i])} nhưng kiểu slide này chưa dùng'+(' (thêm "anh" nếu là hình của câu hỏi)' if o['kieu']=='trac_nghiem' else ''))
            elif [v for v in con if v.loai=='anh' and v.blob] and o['kieu']!='trac_nghiem':bao.append('ảnh trên PPT')
        if o['kieu']=='noi_dung' and not o['khoi']:BC.append(f'slide {i}: không có chữ, bảng hay ảnh nào ngoài tiêu đề');o=dict(kieu='phan',tieu_de=ten0)
        if bao:BC.append(f'slide {i}: bỏ qua '+', '.join(f'{c} {x}' if c>1 else x for x,c in collections.Counter(bao).items()))
        KQ.append(o)
    for k,o in enumerate(KQ[1:],1):                      # slide nội dung nằm thụt dưới slide phần trong mục lục
        if any(x['kieu']=='phan' for x in KQ[1:k]) and o['kieu']!='phan' and not re.search(r'TỔNG KẾT|CỦNG CỐ|GHI NHỚ',o.get('tieu_de','').upper()):o['con']=True
    for o in KQ:                                         # chú thích thiết kế ghi trong csv, dùng khi PPT không có chú thích
        for b in o.get('khoi') or []:
            if isinstance(b.get('anh'),str) and not b.get('chu_thich') and CT.get(os.path.splitext(b['anh'])[0].lower()):b['chu_thich']=CT[os.path.splitext(b['anh'])[0].lower()]
    GY=[]
    for i,o in enumerate(KQ,1):                          # chọn sẵn bố cục mẫu theo nội dung; không chắc thì để trống cho AI chọn
        g=mau_bo_cuc.goi_y(o,sorted(SO.get(i,[]),key=lambda v:v.l) if SO.get(i) else False)
        if g and not mau_bo_cuc.soat('',dict(o,bo_cuc=g[0])):
            o['bo_cuc']=g[0];KQ[i-1]={k:o[k] for k in sorted(o,key=lambda k:k=='khoi')};GY.append(f'slide {i} "{g[0]}" ({g[1]})')
    import nhan_xet
    for a in nhan_xet.doc(D+'/ppt.pptx'):
        if not a['da_xong']:BC.append('NHẬN XÉT CỦA NGƯỜI DUYỆT, phải làm theo hoặc hỏi lại: '+nhan_xet.dong(a))
    if GY:BC.append('BỐ CỤC MẪU máy chọn sẵn, so với PPT rồi giữ hoặc đổi: '+'; '.join(GY))
    trong=[i for i,o in enumerate(KQ,1) if o['kieu']=='noi_dung' and not o.get('bo_cuc') and len(o.get('khoi') or [])>=3]
    if trong:BC.append(f'slide {", ".join(map(str,trong))}: chưa có bố cục. Mở ảnh PPT, xem các ý quan hệ với nhau thế nào (so sánh, trình tự, nguyên nhân, nhóm...) rồi chọn "bo_cuc" theo BO_CUC.md')
    BC+=soi_go_sai(D,S);K['vi_tri_anh']=dict(VTA)
    khong=[f for L in A.values() for f in L if f not in dung_anh]
    if khong or thua:BC.append('Ảnh thiết kế gửi nhưng chưa dùng: '+', '.join(khong+thua))
    return K,BC,n
VTA={}                                                  # vị trí từng chỗ ảnh trên PPT, để lập danh sách cho thiết kế
def khoi(i,con,A,D,BC,dung_anh,bao,o):
    """gom chữ, nhãn, ảnh, chú thích, bảng của một slide thành các khối; khung vẽ trên PPT cho biết thứ nào đi với nhau"""
    P=[v for v in con if v.loai=='anh'];F=A.get(i,[])[:];ten=lambda f:os.path.join(D,'hinh_anh',f);HOP=[v for v in con if v.loai=='khung']
    them=[]
    if F:                                                # ghép ảnh thiết kế gửi với chỗ của ảnh trên PPT: giống hình trước, rồi theo thứ tự
        hp=[(v,hinh_ppt(v.blob) if v.blob else None) for v in thu_tu(P)];hf=[]
        for f in F:im=Image.open(ten(f));im.thumbnail((400,400));hf.append(im)
        dx=set();dy=set();doan_=0
        for d,x,y in sorted(((giong_anh(a,b),x,y) for x,(_,a) in enumerate(hp) if a for y,b in enumerate(hf)),reverse=True):
            if d>.75 and x not in dx and y not in dy:hp[x][0].file=F[y];dx.add(x);dy.add(y)
        for x,(v,_) in enumerate(hp):
            y=next((y for y in range(len(F)) if y not in dy),None)
            if x not in dx and y is not None:v.file=F[y];dx.add(x);dy.add(y);doan_=doan_+1
        them=[F[y] for y in range(len(F)) if y not in dy];thieu=[v for x,(v,_) in enumerate(hp) if x not in dx]
        if doan_ and len(hp)>1:BC.append(f'slide {i}: {doan_} ảnh được ghép vào chỗ trống theo thứ tự tên file. MỞ ẢNH RA XEM có đúng chú thích không, sai thì đổi tên file trong ke_hoach.json')
        if thieu:BC.append(f'slide {i}: PPT có {len(P)} chỗ đặt ảnh, thiết kế gửi {len(F)}')
    else:thieu=P
    tam=0;TT_={id(v):k for k,v in enumerate(thu_tu(P),1)}                # số thứ tự ảnh trên slide PPT: trái sang phải, trên xuống dưới
    for k,v in sorted(((TT_[id(v)],v) for v in thieu),key=lambda x:x[0]):
        if v.blob is None:v.file=f'THIEU_slide{i:02d}_{k}.png';BC.append(f'slide {i}: THIẾU ẢNH "{v.alt or "chưa ghi rõ hình gì"}". Thiết kế gửi slide{i}_{k}.png thì công cụ tự đưa vào');continue
        im=hinh_ppt(v.blob)
        if im is None:BC.append(f'slide {i}: THIẾU ẢNH, một ảnh trên PPT không đọc được (có thể là EMF, WMF hoặc hỏng)');v.file=f'THIEU_slide{i:02d}_{k}.png';continue
        f=f'ppt_slide{i:02d}_{k}.png';os.makedirs(D+'/hinh_anh',exist_ok=True);im.convert('RGBA').save(ten(f));v.file=f;tam+=1
    if tam:BC.append(f'slide {i}: chưa có ảnh thiết kế cho {tam} chỗ, đang lấy tạm ảnh trên PPT')
    C=[v for v in con if v.loai=='chu'];de=lambda a,b:min(a.r,b.r)-max(a.l,b.l);B0=[]
    # đề mục con nằm ngay dưới tiêu đề, trên mọi thứ khác
    x=min(C,key=lambda v:v.t,default=None)
    if x is not None and len(C)>1 and len(x.D)==1 and x.t<.26 and len(bo(x.D[0]))<80 and all(v.t>=x.t+.03 for v in con if v is not x and v.loai!='khung') and re.match(r'^(\d+|[a-zA-Z]|[IVX]+)\s*[.)]',bo(x.D[0])):o['phu']=re.sub(r'^- ','',bo(x.D[0]));C.remove(x)
    q=bang_roi(C)
    if q:T,U=q;l,t=min(c.l for c in U),min(c.t for c in U);b=V('bang',l,t,max(c.r for c in U)-l,max(c.b for c in U)-t,bang=T,gop=False);con=con+[b];C=[c for c in C if c not in U];BC.append(f'slide {i}: các ô chữ rời xếp thành lưới đã được gom thành bảng {len(T)} hàng {len(T[0])} cột. Biểu tượng nhỏ nằm trong lưới không được chép theo. So lại với PPT')
    for v in list(P):                                    # chú thích: dòng ngắn ngay dưới (hoặc đè đáy) ảnh
        uv=[c for c in C if len(c.D)==1 and len(bo(c.D[0]))<110 and -.06<=c.t-v.b<=.07 and de(c,v)>.5*min(c.w,v.w) and not c.D[0].startswith('- ')]
        if uv:c=min(uv,key=lambda c:abs(c.t-v.b));v.ct_tho=getattr(c,'tho','');v.ct=re.sub(r'^\*\*(.*)\*\*$',r'\1',c.D[0]);C.remove(c)
    VTA.update({v.file:dict(slide=i,o=[round(x,4) for x in(v.l,v.t,v.r,v.b)],ghi=getattr(v,'tho','') or getattr(v,'alt','') or '',chu_thich=getattr(v,'ct_tho','')) for v in P if hinh_can.CHO.match(v.file or '')})
    q=so_sanh_roi(C,[v for v in P if v.file])
    if q:
        B,U=q;dung_anh.update(b['anh'] for b in B if b.get('anh'));du=[c for c in C if c not in U];anh=[v for v in P if v not in U];BC.append(f'slide {i}: các ô chữ rời là bảng so sánh, đã xếp thành bố cục "ma_tran". So lại từng ô với PPT'+(', ảnh có đúng ô không' if any(b.get('anh') for b in B) else ''));duoi=max(c.t for c in U)
        du_anh=[v.file for v in anh]+them
        if du_anh:BC.append(f'slide {i}: ảnh {", ".join(du_anh)} chưa vào ô nào của bảng so sánh. Mở ảnh ra xem, ghi "anh" vào ô hợp nội dung')
        B=[dict(chu=c.D if len(c.D)>1 else c.D[0],bac='dan') for c in du if c.t<duoi]+B+[dict(chu=c.D if len(c.D)>1 else c.D[0],ket=True) for c in du if c.t>=duoi];return B
    nhan={}
    for c in sorted(C,key=lambda v:v.t):                 # nhãn: dòng ngắn, đậm hoặc to hơn, đứng ngay trên một khối chữ, ảnh hoặc bảng
        if len(c.D)!=1 or len(bo(c.D[0]))>44 or c.D[0].startswith('- ') or bo(c.D[0]).rstrip()[-1:] in '.,;':continue
        duoi=[v for v in C+[x for x in con if x.loai in('anh','bang')] if v is not c and v not in nhan.values() and v not in nhan and v.t>=c.t-.005 and -.05<=v.t-c.b<=.09 and de(c,v)>.55*min(c.w,v.w) and (v.loai!='chu' or c.dam or c.pt>v.pt) and (v.loai!='chu' or len(bo(' '.join(v.D)))>len(bo(c.D[0]))*.8)]
        if duoi:v=min(duoi,key=lambda v:v.t);nhan[c]=v
    N={id(v):c for c,v in nhan.items()};da=set();L=[];VAT=[x for x in con if x.loai in('anh','bang')]+[c for c in C if c not in nhan]
    trong=lambda a,h:h.l-.01<=(a.l+a.r)/2<=h.r+.01 and h.t-.01<=(a.t+a.b)/2<=h.b+.01
    def mot(v):
        b={}
        if id(v) in N:b['nhan']=bo(N[id(v)].D[0]).strip(': ')
        if v.loai=='chu':
            Z=v.D;m=re.match(r'^\*\*([^*]{2,34}?)\s*:?\s*\*\*$',Z[0]) if len(Z)>1 else None
            if m and 'nhan' not in b:b['nhan']=bo(m[1]).strip(': ');Z=Z[1:]
            b['chu']=Z if len(Z)>1 else Z[0]
        elif v.loai=='bang':
            b['bang']=v.bang
            if v.gop:BC.append(f'slide {i}: bảng có ô gộp, đã tách thành ô thường, chữ nằm ở ô đầu')
        else:
            b['anh']=v.file;dung_anh.add(v.file)
            if hasattr(v,'ct'):b['chu_thich']=v.ct
        return b
    ds=lambda x:x if isinstance(x,list) else [x]
    for h in sorted([*HOP,*C],key=lambda h:h.w*h.h):      # khung nhỏ nhất chứa đúng một nhóm chữ và nhiều nhất một ảnh
        K=[v for v in VAT if id(v) not in da and (v is h or trong(v,h) and v.w*v.h<=h.w*h.h*1.1)];ch=[v for v in K if v.loai=='chu'];an=[v for v in K if v.loai=='anh']
        if len(K)<2 or len(an)>1 or not ch or len(ch)>4 or any(v.loai=='bang' for v in K) or sum(id(v) in N for v in K)>1 or h.w*h.h>.45:continue
        ch=thu_tu(ch);b=mot(ch[0])
        for v in ch[1:]:m=mot(v);b['nhan']=b.get('nhan') or m.get('nhan');b['chu']=ds(b['chu'])+ds(m['chu'])
        if not b.get('nhan'):b.pop('nhan',None)
        if an:
            m=mot(an[0]);b['anh']=m['anh']
            if m.get('chu_thich'):b['chu_thich']=m['chu_thich']
            if m.get('nhan') and not b.get('nhan'):b['nhan']=m['nhan']
        da|={id(v) for v in K};L.append((V('k',min(v.l for v in K),min(v.t for v in K),max(v.r for v in K)-min(v.l for v in K),max(v.b for v in K)-min(v.t for v in K)),b))
    L+=[(v,mot(v)) for v in VAT if id(v) not in da];TT={id(v):b for v,b in L};VT=thu_tu([v for v,_ in L]);q=[TT[id(v)] for v in VT]
    if len(VT)>=3:                                       # câu cuối trải ngang dưới mọi thứ khác là kết luận
        v=VT[-1];b=q[-1]
        if 'chu' in b and 'anh' not in b and v.w>.52 and abs((v.l+v.r)/2-.5)<.12 and all(v.t>u.t+.05 and v.t>u.b-.04 for u in VT[:-1]) and sum(u.w>.52 for u in VT[:-1])<=1:b['ket']=True
    so=SO.get(i,[]);G=[]                                 # vòng số của PPT thuộc về ô nào
    for v in so:
        k=min(((max(u.l-v.r,v.l-u.r,0)+max(u.t-v.b,v.t-u.b,0)+.2*abs((u.l+u.r-v.l-v.r)/2)*(u.t>v.b),j) for j,u in enumerate(VT) if 'chu' in q[j] and not q[j].get('ket')),default=None);G.append(k[1] if k else None)
    if len(so)>1 and None not in G and len(set(G))==len(so):
        for v,j in zip(so,G):q[j]['so']=''.join(v.D).strip(' .)')
    if them:                                             # ảnh không có chỗ trên PPT: đủ số thì ghép lần lượt với từng khối chữ
        nh=[b for b in q if b.get('nhan') and 'chu' in b and 'anh' not in b];ch=[b for b in q if 'chu' in b and 'anh' not in b];hg=[g_ for v in VT for g_ in[[TT[id(u)] for u in sorted(VT,key=lambda u:u.l) if abs(u.t-v.t)<.06 and 'chu' in TT[id(u)] and 'anh' not in TT[id(u)]]] if len(g_)==len(them)>1];g=nh if len(nh)==len(them) else ch if len(ch)==len(them) else hg[0] if hg else None
        if g:
            for b,f in zip(g,them):b['anh']=f
            BC.append(f'slide {i}: PPT không vẽ chỗ cho {len(them)} ảnh, đã ghép lần lượt với {len(them)} khối chữ. Xem ảnh có đúng khối không')
        else:q+=[dict(anh=f) for f in them];BC.append(f'slide {i}: ảnh {", ".join(them)} không có chỗ trên PPT, đã để ở cuối slide. Xem lại vị trí và thêm chú thích')
        dung_anh.update(them)
    ra=[]
    for b in q:                                          # chữ ngắn rời rạc đứng liền nhau: gộp khi slide quá nhiều khối
        if ra and set(b)=={'chu'} and set(ra[-1])=={'chu'} and len(bo(str(b['chu'])))<150 and len(q)>6:ra[-1]['chu']=ds(ra[-1]['chu'])+ds(b['chu'])
        else:ra.append(b)
    ng=[bo(b['chu']) for b in ra if set(b)=={'chu'} and isinstance(b['chu'],str) and len(bo(b['chu']))<=12]
    if ng:BC.append(f'slide {i}: chữ rất ngắn đứng riêng ({", ".join(ng)}), có thể là chữ nằm trên hình của PPT. Bỏ đi nếu ảnh đã có sẵn')
    if len(ra)>7:BC.append(f'slide {i}: có {len(ra)} khối, nhiều quá để tự dàn đẹp. Nên gộp bớt trong ke_hoach.json')
    if sum(len(bo(c.D[0]))<26 for c in C if len(c.D)==1 and c not in nhan)>=3 and len(C)>=8:BC.append(f'slide {i}: NÊN SẮP LẠI TAY. PPT vẽ bảng hoặc sơ đồ bằng ô chữ rời, thứ tự đọc máy đoán có thể sai. Viết lại thành "bang" trong ke_hoach.json')
    return ra
def quiz_kich_ban(D,n):
    """câu trắc nghiệm có trong kịch bản nhưng không có trên PPT: ghi ra file gợi ý, không tự thêm vào bài vì số slide phải theo PPT"""
    p=D+'/kich_ban.docx'
    if not os.path.exists(p):return []
    import docx
    o=[]
    for t in docx.Document(p).tables:
        for r in t.rows:
            x='\n'.join(dict.fromkeys(c.text for c in r.cells));L=[y.strip() for y in x.split('\n') if y.strip()];d=[(m[1],m[2]) for y in L for m in [re.match(r'^([A-F])[.)]\s*(.+)',y)] if m]
            if len(d)<3 or [a for a,_ in d[:3]]!=['A','B','C']:continue
            k=next(j for j,y in enumerate(L) if re.match(r'^A[.)]',y));h=next((y for y in L[:k][::-1] if len(y)>12),'');m=re.search(r'(?:đáp án(?: đúng)?|chọn(?: đáp án)?)\s*(?:là)?\s*[:\-–]?\s*([A-F])\b',x,re.I)
            q=lambda t_:next((re.sub(r'^.*?:\s*','',y) for y in L if re.match(t_,y,re.I)),None);e=dict(kieu='trac_nghiem',ngoai_ppt=True,tieu_de=f'Câu {len(o)+1}',cau_hoi=re.sub(r'^câu\s*\d+\s*[.:–-]\s*','',h,flags=re.I),dap_an=[b for _,b in d],dung=[m[1].upper()] if m else [])
            for a,b in(('phan_hoi_dung',r'phản hồi (đáp án )?đúng'),('phan_hoi_sai',r'phản hồi (đáp án )?(chưa đúng|sai)')):
                if q(b):e[a]=q(b)
            o.append(e)
    return o
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if not x.startswith('--')];D,ma=a[0].rstrip('/'),a[1];mon0=(a[2] if len(a)>2 else ma[:2]).upper();mon=tim_mon(mon0,ma)
    if mon is None:raise SystemExit(f'DỪNG: chưa khai môn "{mon0}" cho mã {ma}. Có: {", ".join(MON)}. Ví dụ: python3 nhap.py {D} {ma} HH10')
    ra=D+'/ke_hoach.json'
    if os.path.exists(ra) and '--de-len' not in sys.argv:raise SystemExit(f'DỪNG: đã có {ra}. Thêm --de-len nếu muốn bỏ bản đó và tạo nháp mới.')
    K,BC,n=lam(D,ma,mon);pl=[i for i,s in enumerate(K['slide'],1) if phan_cap.phang_lang(s)];BC+=[f'slide {", ".join(map(str,pl))}: các khối đang ngang hàng. Mở ảnh PPT, xác định ý chính, ý nhánh, công thức chính, kết luận rồi ghi "bac", "trong_tam", "ket" (KE_HOACH.md, mục Phân cấp)'] if pl else [];K['can_xem_lai']=BC;json.dump(K,open(ra,'w',encoding='utf-8'),ensure_ascii=False,indent=1);print(f'Đã ghi {ra}: {n} slide, đúng bằng PPT.\n')
    print('\n'.join(f'  {i:2d}. {s["kieu"]:13s} {(s.get("tieu_de") or K["ten"])[:80]}'+(f'  [{len(s["khoi"])} khối]' if s.get('khoi') else '') for i,s in enumerate(K['slide'],1)));print('\nCẦN XEM LẠI:');print('\n'.join('  '+x for x in BC) or '  không có')
    q=quiz_kich_ban(D,n)
    if q and not any(s['kieu']=='trac_nghiem' for s in K['slide']):json.dump(q,open(D+'/goi_y_trac_nghiem.json','w',encoding='utf-8'),ensure_ascii=False,indent=1);print(f'\nKịch bản có {len(q)} câu trắc nghiệm không có trên PPT. Đã ghi ra goi_y_trac_nghiem.json, KHÔNG tự thêm vào bài. Muốn dùng thì chép câu đó vào "slide" của ke_hoach.json.')
