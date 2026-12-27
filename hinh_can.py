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
def tim_anh(V,f):
    """đường dẫn ảnh: hinh_anh/ (thiết kế gửi) trước, rồi thư mục đầu vào, sau cùng là hình vẽ bằng code. Không có thì None."""
    p=next((p for p in(os.path.join(V,'hinh_anh',f),os.path.join(V,f)) if os.path.isfile(p)),None)
    if p:return p
    D=os.path.join(V,'hinh_anh');k=_khoa(ten_xin(f))          # Slide5_1.jpg vẫn là slide5_1.png mà kế hoạch cần
    if os.path.isdir(D):
        p=[x for x in sorted(os.listdir(D)) if x.lower().endswith(('.png','.jpg','.jpeg','.webp','.gif','.bmp')) and _khoa(x)==k]
        if len(p)==1:return os.path.join(D,p[0])
    p=os.path.join(V,'hinh_ve','ra',goc(f)+'.png');return p if os.path.isfile(p) else None
def _khoa(f):return re.sub(r'\d+',lambda m:str(int(m[0])),re.sub(r'[ .-]+','_',unicodedata.normalize('NFC',goc(f)).lower()))
def ten_xin(f):
    """tên file để xin thiết kế: chỗ trống THIEU_slide05_1.png thì xin slide05_thieu1.png"""
    return re.sub(r'^THIEU_(.*)_(\d+)(\.\w+)$',r'\1_thieu\2\3',f)
def la_ve(p):return bool(p) and os.sep+os.path.join('hinh_ve','ra')+os.sep in p
def hinh_sgk(V,i):
    """ảnh chụp hình SGK của slide i, để trong hinh_sgk/ (tên có số slide)"""
    D=os.path.join(V,'hinh_sgk')
    return sorted(f for f in os.listdir(D) if re.match(r'(?:slide|s)?\s*0*(\d+)(?=[._ -])',f,re.I) and int(re.match(r'(?:slide|s)?\s*0*(\d+)',f,re.I)[1])==i) if os.path.isdir(D) else []
def mo_ta_anh(K,MT,i,k):
    """gộp mọi điều biết về ảnh thứ k của slide i. Kịch bản tả chung cho cả slide nên chỉ dùng khi PPT không ghi gì."""
    f,ct,nh=moi_anh(K['slide'][i-1])[k];rieng=' '.join(x for x in((K.get('mo_ta_anh') or {}).get(f,''),ct,nh) if x)
    ngoai=K['slide'][:i];ppt=i-sum(1 for s in ngoai if s.get('ngoai_ppt'))
    return rieng,'' if K['slide'][i-1].get('ngoai_ppt') else MT.get(ppt,'')
def ds_can(V,K):
    """[dict] các ảnh chưa có file thiết kế"""
    from dung import tim_mon
    mon=tim_mon(K.get('mon'),K.get('ma') or '') or K.get('mon') or '';MT=doc_mo_ta(V);o=[]
    for i,s in enumerate(K['slide'],1):
        for k,(f,ct,nh) in enumerate(moi_anh(s)):
            p=tim_anh(V,f)
            if p and not la_ve(p):continue
            rieng,kb=mo_ta_anh(K,MT,i,k);l,vi=phan_loai(rieng,mon)
            if l=='hoi' and kb:l,vi=phan_loai(rieng+' '+kb,mon);vi+=' trong kịch bản'
            o.append(dict(slide=i,ten=f,loai=l,vi=vi,mo_ta=rieng,kich_ban=kb,tieu_de=s.get('tieu_de') or s.get('ten') or '',sgk=hinh_sgk(V,i),da_ve=bool(p)))
    return o
def in_ds(L):
    o=[]
    for t in('ve','hoi','that'):
        X=[x for x in L if x['loai']==t]
        if X:o.append(f'{TEN[t]}: {len(X)} ảnh')
        for x in X:
            o.append(f'  slide {x["slide"]} | {x["ten"]} | {x["tieu_de"]}'+(' | ĐÃ VẼ' if x['da_ve'] else ''));o.append(f'    vì: {x["vi"]}')
            if x['mo_ta']:o.append('    ảnh: '+x['mo_ta'].replace('\n',' ')[:400])
            if x['kich_ban']:o.append('    kịch bản: '+x['kich_ban'].replace('\n',' ')[:700])
            if x['sgk']:o.append('    hình SGK để tham khảo: '+', '.join(x['sgk']))
    return '\n'.join(o)
if __name__=='__main__':
    V=sys.argv[1].rstrip('/');K=json.load(open(V+'/ke_hoach.json',encoding='utf-8-sig'));L=ds_can(V,K)
    x=in_ds(L) if L else 'Không thiếu ảnh nào.';print(x);os.makedirs(V+'/hinh_ve',exist_ok=True);open(V+'/hinh_ve/_DANH_SACH.txt','w',encoding='utf-8').write(x+'\n')
