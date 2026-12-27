"""In đậm và màu chữ. Trường "tu_mau" của bài: {"cụm từ": "tên màu"}, cụm từ đó đậm và cùng màu ở mọi slide.
Bộ kiểm nhắc chỗ đậm cả câu, màu không nhất quán, chữ đậm hoặc màu trên PPT bị mất. Nguyên tắc: BO_CUC.md, mục In đậm và màu chữ"""
import os,re,collections
import phan_cap
SACH=lambda t:re.sub(r'\\(.)',r'\1',re.sub(r'(?<!\\)(\*\*|[_^~$])','',t))
tu=lambda t:re.findall(r'\w+',t.lower())
def luat(T):
    """đổi {"cụm từ": "màu"} thành [(regex, '#màu')], cụm dài xét trước. Không phân biệt hoa thường, dấu cách nào cũng được"""
    return [(re.compile(r'(?<!\w)'+r'\s+'.join(map(re.escape,k.split()))+r'(?!\w)',re.I),'#'+phan_cap.MAU[v]) for k,v in sorted((T or {}).items(),key=lambda x:-len(x[0]))]
def sang(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)];c=[x/12.92 if x<=.03928 else ((x+.055)/1.055)**2.4 for x in c];return .2126*c[0]+.7152*c[1]+.0722*c[2]
def tuong_phan(a,b='FFFFFF'):
    """độ tương phản theo WCAG. Chữ thường cần từ 4,5, chữ to đậm cần từ 3"""
    x,y=sorted((sang(a.strip('#')),sang(b.strip('#'))),reverse=True);return (x+.05)/(y+.05)
def soat(T):
    if T is None:return []
    if not isinstance(T,dict) or not all(isinstance(k,str) and k.strip() for k in T):return ['bài: "tu_mau" có dạng {"cụm từ": "tên màu"}']
    L=[f'bài: "tu_mau" của "{k}" là một trong {", ".join(phan_cap.MAU)}' for k,v in T.items() if v not in phan_cap.MAU]
    if len(set(map(str,T.values())))>3:L.append('bài: "tu_mau" dùng hơn 3 màu. Nhiều màu quá thì không màu nào còn nổi: chỉ tô các khái niệm đối lập nhau hoặc dễ lẫn')
    return L
def _doan(S):
    """mọi đoạn chữ thân bài của slide: [(chỗ, chữ, là câu kết luận hay ý chính)]"""
    for n,b in [(f'khối {k}',b) for k,b in enumerate(S.get('khoi') or [],1)]+[(f'lớp {k}',b) for k,b in enumerate(S.get('lop') or [],1)]:
        c=b.get('chu');noi=bool(b.get('ket') or b.get('bac')=='chinh')
        for t in c if isinstance(c,list) else [c] if c else []:yield n,t[1] if isinstance(t,(list,tuple)) else t,noi
    y=S.get('y')
    for t in y if isinstance(y,list) else []:
        if isinstance(t,str):yield 'danh sách',t,False
def _dam(t):
    """các cụm in đậm hoặc tô màu nhấn: [(cụm, 'dam' | 'mau')]"""
    t=re.sub(r'\$[^$]*\$',' ',re.sub(r'\\.','',t))
    return [(SACH(x).strip(' .,;:'),'dam') for x in re.findall(r'\*\*(.+?)\*\*',t)]+[(SACH(x).strip(' .,;:'),'mau') for x in re.findall(r'~(.+?)~',t)]
def ppt_nhan(p):
    """{slide: ([cụm đậm], [(cụm, màu)])}: chữ PPT đậm hay khác màu so với phần còn lại của chính đoạn đó"""
    from pptx import Presentation
    o={}
    def mau(r):
        try:c=r.font.color;return str(c.rgb) if c and c.type==1 else str(c.theme_color) if c and c.type else ''
        except Exception:return ''
    def di(X):
        for x in X:
            if x.shape_type==6:yield from di(x.shapes)
            elif x.has_text_frame:yield from x.text_frame.paragraphs
            elif getattr(x,'has_table',False) and x.has_table:
                for r in x.table.rows:
                    for c in r.cells:yield from c.text_frame.paragraphs
    for i,s in enumerate(Presentation(p).slides,1):
        D=[];M=[]
        for q in di(s.shapes):
            R=[r for r in q.runs if r.text.strip()];n=sum(len(r.text) for r in R)
            for lay,ra in((lambda r:bool(r.font.bold),D),(mau,M)):
                G=[]
                for r in q.runs:
                    k=lay(r) if r.text.strip() else G[-1][0] if G else None
                    if G and G[-1][0]==k:G[-1][1]+=r.text
                    else:G.append([k,r.text])
                if len({k for k,_ in G})<2:continue
                dem=collections.Counter()
                for k,t in G:dem[k]+=len(t)
                nhieu=dem.most_common(1)[0][0] if lay is mau else False
                for k,t in G:
                    if k!=nhieu and len(tu(t))>0:ra.append(t.strip(' .,;:\n') if lay is not mau else (t.strip(' .,;:\n'),k))
        o[i]=(D,M)
    return o
def kiem(K,V=None):
    L=[];SL=K.get('slide') or [];T=K.get('tu_mau') or {};nhan=collections.defaultdict(dict)
    for i,S in enumerate(SL,1):
        tong=dam=0;ca=[]
        for n,t,noi in _doan(S):
            D=_dam(t);a=len(tu(SACH(t)));d=sum(len(tu(x)) for x,_ in D);tong+=a;dam+=d
            if d>7 and d>.6*a and not noi:ca.append(n)
            for x,k in D:
                if 1<len(tu(x))<=6:nhan[' '.join(tu(x))][i]=k
        if ca:L.append(f'slide {i}: in đậm gần cả câu ở {", ".join(dict.fromkeys(ca))}. Đậm cả câu thì không còn gì nổi: chỉ giữ đậm từ khoá, câu quan trọng thì ghi "ket" hoặc "bac": "chinh"')
        elif tong>25 and dam>.4*tong:L.append(f'slide {i}: {dam/tong:.0%} số chữ in đậm, quá nhiều để còn là điểm nhấn')
    van={i:' '.join(tu(' '.join(SACH(t) for _,t,_ in _doan(S)))) for i,S in enumerate(SL,1)};co={' '.join(tu(k)) for k in T}
    for x,o in sorted(nhan.items()):                    # cụm tô màu ở slide này mà để thường ở slide khác
        if 'mau' not in o.values() or x in co:continue
        kh=[i for i,t in van.items() if re.search(rf'(?<!\w){re.escape(x)}(?!\w)',t) and o.get(i)!='mau']
        if kh:L.append(f'"{x}" tô màu ở slide {", ".join(str(i) for i,k in o.items() if k=="mau")} nhưng slide {", ".join(map(str,kh))} thì không. Là khái niệm xuyên suốt thì khai vào "tu_mau" của bài')
    p=V and V+'/ppt.pptx'
    if p and os.path.exists(p):
        P=ppt_nhan(p);mat=[];mau=[]
        for i,S in enumerate(SL,1):
            if S.get('ngoai_ppt') or i not in P:continue
            co_dam=' | '.join(' '.join(tu(x)) for _,t,_ in _doan(S) for x,_ in _dam(t))+' | '+' | '.join(' '.join(tu(str(b.get(k) or ''))) for b in S.get('khoi') or [] for k in('nhan','trong_tam','the'))+' | '+' | '.join(co)
            m=[x for x in P[i][0] if ' '.join(tu(x)) in van[i] and ' '.join(tu(x)) not in co_dam]
            if m:mat.append(f'slide {i}: '+', '.join(f'"{x[:40]}"' for x in m[:4]))
            c=[x for x,_ in P[i][1] if ' '.join(tu(x)) in van[i] and ' '.join(tu(x)) not in co_dam and not any(re.search(rf'\b{re.escape(k)}\b',' '.join(tu(x))) for k in co)]
            if c:mau.append(f'slide {i}: '+', '.join(f'"{x[:40]}"' for x in c[:4]))
        if mat:L.append('PPT in đậm nhưng bài thì không: '+'; '.join(mat)+'. Là từ khoá thì thêm **...**')
        if mau:L.append('PPT tô màu riêng: '+'; '.join(mau)+'. Mở PPT xem màu đó có nghĩa (nhấn khái niệm) hay chỉ là dấu vết sửa bài. Có nghĩa thì dùng "tu_mau" hoặc ~...~')
    return L
