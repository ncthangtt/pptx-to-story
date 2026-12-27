"""Phân loại từng ảnh còn thiếu: vẽ được bằng code, cần hình thực tế, hay phải hỏi người dùng.
Dùng: python3 hinh_can.py <thư mục đầu vào>      in danh sách và ghi hinh_ve/_DANH_SACH.txt
Cách vẽ: xem VE_HINH.md. Ảnh thiết kế gửi trong hinh_anh/ luôn được dùng trước hình vẽ."""
import os,re,sys,json,unicodedata
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
MON_VE={'VL':'Vật lí','HH':'Hoá học','SH':'Sinh học','DL':'Địa lí'}
# cụm từ cho biết hình phải là hình thật, không được vẽ thay
THAT=('ảnh thật','ảnh chụp','hình thật','hình thực tế','ảnh thực tế','ảnh tư liệu','chân dung','nhà bác học','nhà khoa học','nhà vật lí','nhà hoá học','vệ tinh','kính hiển vi','phong cảnh','cảnh quan','toàn cảnh','di tích','lễ hội','bảo tàng','bản đồ','lược đồ','atlat','atlas','ảnh keo','ảnh bong','ảnh giọt')
VE=('sơ đồ','mô hình','cấu trúc','cấu tạo','đồ thị','chu trình','quy trình','mạch điện','phân tử','nguyên tử','ion','electron','orbital','liên kết','công thức','lực','vectơ','véc tơ','lát cắt','mặt cắt','tế bào','ti thể','lục lạp','bào quan','nst','nhiễm sắc thể','adn','dna','tia sáng','thấu kính','đường truyền','thí nghiệm','dụng cụ','ampe kế','vôn kế','lò xo','con lắc','chuyển động','vòng tuần hoàn','tầng','lớp vỏ','các lớp','khí quyển','thạch quyển','thang so sánh','sơ đồ tư duy','bố cục')
HOI={'biểu đồ':'cần số liệu gốc và nguồn số liệu','bảng số liệu':'cần số liệu gốc','biển báo':'biển báo phải đúng mẫu chuẩn, nên lấy file gốc','kí hiệu cảnh báo':'biểu tượng cảnh báo phải đúng mẫu chuẩn, nên lấy file gốc','ký hiệu cảnh báo':'biểu tượng cảnh báo phải đúng mẫu chuẩn, nên lấy file gốc'}
SGK=re.compile(r'\b(sgk|sách giáo khoa)\b|\bhình\s+\d+\.\d+',re.I)
TEN={'ve':'VẼ ĐƯỢC BẰNG CODE','that':'CẦN HÌNH THỰC TẾ','hoi':'CHƯA RÕ, HỎI NGƯỜI DÙNG'}
def _co(x,ds):
    x=re.sub(r'năng lực|áp lực|nhà cao tầng|cao tầng',' ',unicodedata.normalize('NFC',x).lower());return [t for t in ds if re.search(r'(?<!\w)'+re.escape(t)+r'(?!\w)',x)]
def phan_loai(mo_ta,mon):
    """(loại, lý do). Không chắc thì trả 'hoi', không đoán."""
    if (mon or '')[:2] not in MON_VE:return 'that',f'phần vẽ hình chỉ dùng cho {", ".join(MON_VE.values())}'
    if not (mo_ta or '').strip():return 'hoi','PPT và kịch bản không ghi cần hình gì'
    t,v,h=_co(mo_ta,THAT),_co(mo_ta,VE),_co(mo_ta,HOI)
    if t and v:return 'hoi',f'có cả "{t[0]}" (hình thật) và "{v[0]}" (vẽ được)'
    if t:return 'that',f'có ghi "{t[0]}"'
    if h:return 'hoi',HOI[h[0]]
    if v:return 've',f'có ghi "{v[0]}"'
    if SGK.search(mo_ta):return 'hoi','chỉ ghi hình trong SGK. Cần ảnh chụp hình đó (để trong hinh_sgk/) mới biết là sơ đồ hay ảnh thật'
    return 'hoi','mô tả chưa cho biết là sơ đồ hay ảnh thật'
def doc_mo_ta(V):
    """{slide: mô tả hình} đọc từ cột "Minh hoạ" hoặc "Mô tả hiển thị" của kich_ban.docx"""
    p=os.path.join(V,'kich_ban.docx')
    if not os.path.exists(p):return {}
    import docx
    o={};thu=0
    for t in docx.Document(p).tables:
        dau=[unicodedata.normalize('NFC',c.text).strip().lower() for c in t.rows[0].cells]
        if not any(x in d for d in dau for x in('lời giảng','lời thoại','lời đọc')):continue
        thu+=1;j=next((k for k,d in enumerate(dau) if re.search(r'minh ho[ạa]|minh họa|mô tả|hình ảnh',d)),None);cs=next((k for k,d in enumerate(dau) if re.match(r'(slide|stt|số)\b',d)),None)
        if j is None:continue
        for r in t.rows[1:]:
            i=thu if cs is None else int((re.search(r'\d+',r.cells[cs].text) or [0])[0])
            if i and r.cells[j].text.strip():o[i]=(o.get(i,'')+'\n'+r.cells[j].text.strip()).strip()
    return o
def moi_anh(s):
    """[(tên ảnh, chú thích, nhãn khối)] của một slide trong kế hoạch"""
    o=[]
    for b in [s]+(s.get('khoi') or [])+(s.get('lop') or []):
        A=b.get('anh');A=A if isinstance(A,list) else [A] if A else [];C=b.get('chu_thich');C=C if isinstance(C,list) else [C]*len(A) if C else []
        o+=[(f,C[k] if k<len(C) else '',b.get('nhan') or b.get('nut') or '') for k,f in enumerate(A)]
    return o
def goc(f):return os.path.splitext(os.path.basename(f))[0]
DUOI=('.png','.jpg','.jpeg','.webp','.gif','.bmp')
CHO=re.compile(r'^(THIEU|ppt)_slide0*(\d+)_(\d+)\.\w+$')          # chỗ ảnh trên PPT: THIEU là để trống, ppt là đang lấy tạm ảnh của PPT
def _khoa(f):return re.sub(r'\d+',lambda m:str(int(m[0])),re.sub(r'[ .-]+','_',unicodedata.normalize('NFC',goc(f)).lower()))
def ten_gui(K):
    """{tên trong kế hoạch: tên file cần thiết kế gửi}. slide5_1 là ảnh thứ nhất của slide 5 trên PPT, đếm từ trái sang phải, từ trên xuống"""
    T=[f for s in K['slide'] for f,_,_ in moi_anh(s)];co={_khoa(f) for f in T if not CHO.match(f)};o={}
    for f in T:
        m=CHO.match(f)
        if not m:o[f]=f;continue
        if f in o:continue
        k=int(m[3])
        while _khoa(f'slide{m[2]}_{k}') in co:k+=1
        o[f]=f'slide{int(m[2])}_{k}.png';co.add(_khoa(o[f]))
    return o
_NHO={}
def ghep(V):
    """ghép ảnh thiết kế gửi vào chỗ còn trống. Trả về ({tên trong kế hoạch: tên file}, [(file, vì sao chưa dùng)]). Đặt tên theo danh sách, hay chỉ theo số slide, đều nhận"""
    p=os.path.join(V,'ke_hoach.json');D=os.path.join(V,'hinh_anh')
    if not os.path.isfile(p) or not os.path.isdir(D):return {},[]
    F=[f for f in sorted(os.listdir(D)) if f.lower().endswith(DUOI) and not f.startswith('ppt_')];nho=(p,os.path.getmtime(p),tuple(F))
    if nho in _NHO:return _NHO[nho]
    try:K=json.load(open(p,encoding='utf-8-sig'));X=ten_gui(K)
    except (ValueError,KeyError,TypeError,AttributeError):return {},[]
    vt=[i for i,s in enumerate(K['slide'],1) if not s.get('ngoai_ppt')];so={i:k for k,i in enumerate(vt,1)};khoa={};o={};da=set();thua=[]
    for f in F:khoa.setdefault(_khoa(f),[]).append(f)
    cho={}                                              # {số slide PPT: [chỗ chưa có ảnh]}
    for i,s in enumerate(K['slide'],1):
        for f,_,_ in moi_anh(s):
            q=[f] if f in F else khoa.get(_khoa(X[f])) or []
            if len(q)==1:
                da.add(q[0])
                if q[0]!=f:o[f]=q[0]
            elif f not in cho.get(so.get(i),[]):cho.setdefault(so.get(i),[]).append(f)
    import nhap
    for i,L in nhap.ten_anh(D,len(vt))[0].items():
        C=[f for f in L if f not in da and not f.startswith('ppt_')];T=cho.get(i,[])
        if not C:continue
        thu=lambda f:int((re.findall(r'\d+',_khoa(f))+['0'])[1]) if len(re.findall(r'\d+',_khoa(f)))>1 else 0
        for f in list(C):                              # có số thứ tự thì theo số thứ tự
            t=[x for x in T if thu(f) and thu(X[x])==thu(f)]
            if len(t)==1:o[t[0]]=f;T=[x for x in T if x!=t[0]];C.remove(f)
        if C and len(C)==len(T):o.update(zip(T,C));C=[]
        thua+=[(f,f'slide {i} còn {len(T)} chỗ trống, không rõ ảnh này của chỗ nào. Đổi tên thành {" hoặc ".join(goc(X[x]) for x in T[:4])}' if T else f'slide {i} trên PPT không còn chỗ nào cần ảnh') for f in C]
    thua+=[(f,'tên file không có số slide') for f in nhap.ten_anh(D,len(vt))[1] if f not in da and not f.startswith('ppt_')]
    _NHO.clear();_NHO[nho]=(o,thua);return o,thua
def tim_anh(V,f):
    """đường dẫn ảnh: hinh_anh/ (thiết kế gửi) trước, rồi thư mục đầu vào, rồi hình vẽ bằng code, sau cùng là ảnh lấy tạm trên PPT. Không có thì None."""
    D=os.path.join(V,'hinh_anh');co=next((p for p in(os.path.join(D,f),os.path.join(V,f)) if os.path.isfile(p)),None);tam=CHO.match(f)
    if co and not tam:return co
    g=ghep(V)[0].get(f)
    if g:return os.path.join(D,g)
    if os.path.isdir(D) and not tam:                     # Slide5_1.jpg vẫn là slide5_1.png mà kế hoạch cần
        p=[x for x in sorted(os.listdir(D)) if x.lower().endswith(DUOI) and _khoa(x)==_khoa(f)]
        if len(p)==1:return os.path.join(D,p[0])
    return next((p for t in(goc(f),goc(ten_xin(V,f))) for p in[os.path.join(V,'hinh_ve','ra',t+'.png')] if os.path.isfile(p)),co)
def ten_xin(V,f):
    """tên file để xin thiết kế cho một chỗ trong kế hoạch"""
    m=CHO.match(f)
    if not m:return f
    try:return ten_gui(json.load(open(os.path.join(V,'ke_hoach.json'),encoding='utf-8-sig'))).get(f) or f'slide{int(m[2])}_{int(m[3])}.png'
    except (OSError,ValueError,KeyError,TypeError,AttributeError):return f'slide{int(m[2])}_{int(m[3])}.png'
COT_CHU='CHỮ TRONG ẢNH'
def ghi_nguon(D,f,nguon,chu=False):
    """thêm hoặc thay dòng nguồn của ảnh f trong nguon_anh_goc.csv của thư mục D, giữ nguyên các cột và dòng khác. chu: ảnh đã có dòng nguồn ghi ở góc"""
    import csv
    p=os.path.join(D,'nguon_anh_goc.csv');R=[];khoa=lambda t:_khoa(re.sub(r'\.(png|jpe?g|webp|gif|bmp)$','',t.strip(),flags=re.I)+'.x')
    if os.path.exists(p):
        with open(p,encoding='utf-8-sig',errors='replace',newline='') as h:R=list(csv.reader(h))
    R=R or [['STT','TÊN ẢNH','NGUỒN']]
    if COT_CHU not in R[0]:R[0].append(COT_CHU)
    c=R[0].index(COT_CHU);R=[r+['']*(len(R[0])-len(r)) for r in R];r=next((r for r in R[1:] if khoa(r[1])==khoa(f)),None)
    if r is None:r=[str(len(R)),goc(f)]+['']*(len(R[0])-2);R.append(r)
    r[2]=nguon;r[c]='có' if chu else 'không'
    with open(p,'w',encoding='utf-8-sig',newline='') as h:csv.writer(h).writerows(R)
def la_ve(p):return bool(p) and os.sep+os.path.join('hinh_ve','ra')+os.sep in p
def hinh_sgk(V,i):
    """ảnh chụp hình SGK của slide i, để trong hinh_sgk/ (tên có số slide)"""
    D=os.path.join(V,'hinh_sgk')
    return sorted(f for f in os.listdir(D) if re.match(r'(?:slide|s)?\s*0*(\d+)(?=[._ -])',f,re.I) and int(re.match(r'(?:slide|s)?\s*0*(\d+)',f,re.I)[1])==i) if os.path.isdir(D) else []
def mo_ta_anh(K,MT,i,k):
    """gộp mọi điều biết về ảnh thứ k của slide i. Kịch bản tả chung cho cả slide nên chỉ dùng khi PPT không ghi gì."""
    f,ct,nh=moi_anh(K['slide'][i-1])[k];rieng=' '.join(x for x in((K.get('mo_ta_anh') or {}).get(f,''),((K.get('vi_tri_anh') or {}).get(f) or {}).get('ghi',''),ct,nh) if x)
    ngoai=K['slide'][:i];ppt=i-sum(1 for s in ngoai if s.get('ngoai_ppt'))
    return rieng,'' if K['slide'][i-1].get('ngoai_ppt') else MT.get(ppt,'')
def ds_can(V,K):
    """[dict] các ảnh chưa có file thiết kế"""
    from dung import tim_mon
    mon=tim_mon(K.get('mon'),K.get('ma') or '') or K.get('mon') or '';MT=doc_mo_ta(V);o=[]
    for i,s in enumerate(K['slide'],1):
        for k,(f,ct,nh) in enumerate(moi_anh(s)):
            p=tim_anh(V,f)
            tam=bool(p) and os.path.basename(p).startswith('ppt_')
            if p and not la_ve(p) and not tam:continue
            rieng,kb=mo_ta_anh(K,MT,i,k);l,vi=phan_loai(rieng,mon)
            if l=='hoi' and kb:l,vi=phan_loai(rieng+' '+kb,mon);vi+=' trong kịch bản'
            o.append(dict(slide=i,ten=f,loai=l,vi=vi,mo_ta=rieng,kich_ban=kb,tieu_de=s.get('tieu_de') or s.get('ten') or '',sgk=hinh_sgk(V,i),da_ve=la_ve(p),tam=tam,gui=ten_xin(V,f)))
    return o
def in_ds(L):
    o=[]
    for t in('ve','hoi','that'):
        X=[x for x in L if x['loai']==t]
        if X:o.append(f'{TEN[t]}: {len(X)} ảnh')
        for x in X:
            o.append(f'  slide {x["slide"]} | {goc(x["gui"])} | {x["tieu_de"]}'+(' | ĐÃ VẼ' if x['da_ve'] else ' | đang lấy tạm ảnh trên PPT' if x['tam'] else ''));o.append(f'    vì: {x["vi"]}')
            if x['mo_ta']:o.append('    ảnh: '+x['mo_ta'].replace('\n',' ')[:400])
            if x['kich_ban']:o.append('    kịch bản: '+x['kich_ban'].replace('\n',' ')[:700])
            if x['sgk']:o.append('    hình SGK để tham khảo: '+', '.join(x['sgk']))
    return '\n'.join(o)
if __name__=='__main__':
    V=sys.argv[1].rstrip('/');K=json.load(open(V+'/ke_hoach.json',encoding='utf-8-sig'));L=ds_can(V,K)
    x=in_ds(L) if L else 'Không thiếu ảnh nào.';print(x);os.makedirs(V+'/hinh_ve',exist_ok=True);open(V+'/hinh_ve/_DANH_SACH.txt','w',encoding='utf-8').write(x+'\n')
