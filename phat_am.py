"""Kiểm từ tiếng Anh trong file giọng: đọc đúng chưa, có phải giọng Anh-Anh không. Máy tự nghe hết, chỉ đưa ra những chỗ đáng nghi.
  python3 phat_am.py <thư mục đầu vào> [mã bài] [thư mục kết quả]
Từ tiếng Anh lấy ở loi_doc.json nếu có, không thì ở Ghi chú của PPT hoặc kịch bản. Kết quả: <mã>_PHAT_AM.html, chỉ có các chỗ cần nghe lại, bấm là nghe.
Cách đọc kết quả, giới hạn: PHAT_AM.md"""
import sys,os,re,json,glob,html,base64,shutil,subprocess
import numpy as np
from chung import *
sys.path.insert(0,C+'/bo_sua/scripts')
NHA=KHO+'/phat-am';AM='sherpa-onnx-kws-zipformer-zh-en-3M-2025-12-20';DOC='kokoro-int8-multi-lang-v1_0'
MAU=(('GB','gb',21),('GB','gb',20),('GB','gb',26),('US','us',3),('US','us',2),('US','us',16))      # giọng mẫu: ba Anh-Anh, ba Anh-Mỹ
XA=.73                     # khoảng cách tới mọi giọng mẫu từ mức này thì gần như chắc là sai. Số đo để chọn các mức: PHAT_AM.md
LECH,LECH_CHAT,NHIEU=-4.5,-6,.2   # có một âm lệch từ LECH thì nghe lại; giọng khó nghe làm quá NHIEU số từ bị nghi thì chỉ giữ từ lệch tới LECH_CHAT
NGHI=2.8                   # dùng thay cho LECH khi không có mô hình nghe kĩ
MY,MO=-.045,-.025          # độ nghiêng trung bình cả bài: dưới MY là Anh-Mỹ, trên MO là Anh-Anh, ở giữa thì chưa kết luận
# ---------- tải mô hình khi cần ----------
def tai(ten,loai,mb):
    d=f'{NHA}/{ten}'
    if os.path.isfile(d+'/tokens.txt'):return d
    import tarfile;from cai_dat_win import tai as t,dat
    print(f'  Tải mô hình {ten} ({mb} MB, chỉ một lần)',flush=True);T=tam();f=t(f'https://github.com/k2-fsa/sherpa-onnx/releases/download/{loai}/{ten}.tar.bz2',T+'/a.tar.bz2')
    with tarfile.open(f) as z:z.extractall(T,filter='data')
    dat(f'{T}/{ten}',d);return d
# ---------- máy nghe từng âm ----------
def pho(x):
    """phổ mel 80 dải, cùng cách tính với Kaldi mà mô hình đã học"""
    n=(len(x)+80)//160;i=np.arange(n)[:,None]*160+80-200+np.arange(400);L=len(x);i=np.where(i<0,-i-1,i);i=np.where(i>=L,2*L-1-i,i);F=x[np.clip(i,0,L-1)].astype(np.float64)
    F-=F.mean(1,keepdims=True);F=np.concatenate([F[:,:1]*(1-.97),F[:,1:]-.97*F[:,:-1]],1);P=np.abs(np.fft.rfft(F*(.5-.5*np.cos(2*np.pi*np.arange(400)/399))**.85,512))[:,:256]**2
    mel=lambda f:1127*np.log(1+f/700);a,b=mel(20),mel(7600);d=(b-a)/81;m=mel(np.arange(256)*31.25);c=a+d*np.arange(80)[:,None];W=np.maximum(0,np.minimum((m-c)/d,(c+2*d-m)/d))
    return np.log(np.maximum(P@W.T,np.finfo(np.float32).eps)).astype(np.float32)
class May:
    def __init__(s):
        import onnxruntime as ort
        d=tai(AM,'kws-models',33);o=ort.SessionOptions();o.log_severity_level=3;o.intra_op_num_threads=2
        s.enc,s.dec,s.joi=(ort.InferenceSession(f'{d}/{k}-epoch-13-avg-2-chunk-16-left-64{e}.onnx',o,providers=['CPUExecutionProvider']) for k,e in(('encoder','.int8'),('decoder',''),('joiner','.int8')))
        s.TK={a:int(b) for a,b in(l.split() for l in doc(d+'/tokens.txt').splitlines() if len(l.split())==2)};s.lop={};s.nho={}
        for k,v in s.TK.items():
            if re.fullmatch('[A-Z]{1,2}[012]?',k):s.lop.setdefault(k.rstrip('012'),[]).append(v)
    def ma(s,x):
        """mỗi 0,04 giây một vectơ đặc trưng"""
        x=np.concatenate([np.zeros(3200,np.float32),x,np.zeros(9600,np.float32)]);F=pho(x);I=s.enc.get_inputs();dt={'tensor(int64)':np.int64};O=[]
        st={i.name:np.zeros([1 if isinstance(d,str) else d for d in i.shape],dt.get(i.type,np.float32)) for i in I[1:]}
        for a in range(0,len(F)-44,32):
            r=s.enc.run(None,{'x':F[None,a:a+45],**st});O.append(r[0][0]);st={i.name:v for i,v in zip(I[1:],r[1:])}
        return np.concatenate(O)[5:]
    def xac(s,E,c):
        if c not in s.nho:s.nho[c]=s.dec.run(None,{'y':np.array([c],np.int64)})[0]
        z=s.joi.run(None,{'encoder_out':E,'decoder_out':np.repeat(s.nho[c],len(E),0)})[0];m=z.max(1,keepdims=True);return z-m-np.log(np.exp(z-m).sum(1,keepdims=True))
    def canh(s,E,tu):
        """tu: [dãy âm của từng từ] theo thứ tự đọc. Tìm chỗ từng từ trong E: [(điểm hụt mỗi âm, khung đầu, khung cuối)]; 0 là máy nghe đúng hệt dãy âm đó"""
        Y=[p for y in tu for p in y];U,T=len(Y),len(E);bien={0};k=0
        for y in tu:k+=len(y);bien.add(k)
        c=(-1,0);B=np.zeros((U+1,T));P=np.zeros((U,T))
        for u in range(U+1):
            L=s.xac(E,c);m=L.max(1)
            if u not in bien:B[u]=L[:,0]-m
            if u<U:P[u]=np.minimum(0,np.logaddexp.reduce(L[:,s.lop[Y[u].rstrip('012')]],1)-m);c=(c[1],s.TK[Y[u]])
        S=np.full(U+1,-1e9);S[0]=0;lui=np.zeros((T,U+1),bool)
        for t in range(T):
            o=S+B[:,t];n=np.full(U+1,-1e9);n[1:]=S[:-1]+P[:,t];lui[t]=n>o;S=np.maximum(o,n)
        G=[0]*U;u=U;D=[0.]*U
        for t in range(T-1,-1,-1):
            if u and lui[t,u]:u-=1;G[u]=t;D[u]+=P[u][t]
            elif u:D[u-1]+=B[u][t]
        r=[];k=0
        for y in tu:r.append((sum(D[k:k+len(y)])/len(y),G[k],G[k+len(y)-1]));k+=len(y)
        return r
# ---------- máy nghe kĩ: mô hình lớn, nghe ra được từ chỉ sai một hai âm ----------
KI='https://huggingface.co/onnx-community/wav2vec2-lv-60-espeak-cv-ft-ONNX/resolve/@/';KI_BAN='c69750f5043e5e1f8a71ab95dd3b98338c280c92';KI_MA='3d1479b5c70836645a4310902479f7f7e8bbc8c16c58745d918804f4f6f9d120'
# âm trong từ điển ứng với những kí hiệu nào của mô hình; gộp các cặp Anh, Mỹ và các âm máy hay lẫn mà tai không coi là sai
LAN={'A':'eɪ','I':'aɪ','O':'oʊ əʊ','Q':'oʊ əʊ','W':'aʊ','Y':'ɔɪ','ʤ':'dʒ','ʧ':'tʃ','a':'æ a','æ':'æ a','ᵊ':'ə ɐ ʌ ɚ ᵻ ɪ','ə':'ə ɐ ʌ ɚ ᵻ ɪ','ɒ':'ɑː ɒ ɔ ɑ ɔː ʌ','ɑː':'ɑː ɑ ɑːɹ','ɑ':'ɑː ɑ ɑːɹ','ɔː':'ɔː ɔ oː ɔːɹ oːɹ ɑ','ɔ':'ɔː ɔ oː ɑ','iː':'iː i','i':'i iː ɪ','uː':'uː u ʉ','u':'uː u','ɜː':'ɜː ɚ','ɾ':'ɾ t','ʌ':'ʌ ə ɐ','ʊ':'ʊ u','t':'t ɾ','l':'l əl','ɪ':'ɪ ᵻ i'}
class MayKi:
    def __init__(s):
        import onnxruntime as ort
        d=NHA+'/nghe-ki';f=d+'/model.onnx'
        if not os.path.isfile(f):
            from cai_dat_win import tai as t
            print('  Tải mô hình nghe kĩ (318 MB, chỉ một lần)',flush=True);T=tam();u=KI.replace('@',KI_BAN);t(u+'vocab.json',T+'/vocab.json');t(u+'onnx/model_quantized.onnx',T+'/model.onnx')
            if sha(T+'/model.onnx')!=KI_MA:raise Dung('mô hình nghe kĩ tải về bị hỏng')
            os.makedirs(d,exist_ok=True);shutil.move(T+'/vocab.json',d+'/vocab.json');shutil.move(T+'/model.onnx',f)
        o=ort.SessionOptions();o.log_severity_level=3;s.m=ort.InferenceSession(f,o,providers=['CPUExecutionProvider']);s.V=json.loads(doc(d+'/vocab.json'));s.N={v:k for k,v in s.V.items()};s.K=s.V['<pad>']
    def am(s,p):
        p=re.sub('[ˈˌ]','',p);return [k for c in re.findall('.ː?',p) for k in [[s.V[x] for x in LAN.get(c,LAN.get(c[0],c[0])).split() if x in s.V]] if k]
    def soi(s,x,P):
        """x: đoạn âm thanh quanh một từ; P: các cách đọc chấp nhận được. (điểm trung bình, điểm của âm tệ nhất, máy nghe ra gì). 0 là đúng hệt, càng âm càng lệch"""
        x=(x-x.mean())/(x.std()+1e-7);L=s.m.run(None,{s.m.get_inputs()[0].name:x[None].astype(np.float32)})[0][0];L=L-np.logaddexp.reduce(L,1,keepdims=True);return max((s.canh(L,s.am(p)) for p in P),key=lambda z:z[0])
    def canh(s,L,y):
        T,U=len(L),len(y);n=2*U+1;m=L.max(1);C=np.zeros((T,n));C[:,2:-1:2]=(L[:,s.K]-m)[:,None]
        for i,k in enumerate(y):C[:,2*i+1]=L[:,k].max(1)-m
        S=np.full(n,-1e9);S[0]=0;S[1]=C[0,1];lui=np.zeros((T,n),int);J=np.arange(n);nhay=np.array([j>1 and j%2==1 and y[j//2]!=y[j//2-1] for j in J])
        for t in range(1,T):
            Q=np.stack([S,np.r_[-1e9,S[:-1]],np.where(nhay,np.r_[-1e9,-1e9,S[:-2]],-1e9)]);b=Q.argmax(0);lui[t]=b;S=Q[b,J]+C[t]
        j=n-1 if S[-1]>=S[-2] else n-2;tong=S[j];D=np.zeros(U);dau=cuoi=None
        for t in range(T-1,-1,-1):
            D[min(U-1,j//2)]+=C[t,j]
            if j%2:cuoi=t if cuoi is None else cuoi;dau=t
            j-=lui[t,j]
        a=L.argmax(1)[dau:cuoi+1] if dau is not None else [];return float(tong/U),float(D.min()),''.join(s.N[k] for i,k in enumerate(a) if k!=s.K and (not i or a[i-1]!=k))
# ---------- cách đọc và giọng mẫu ----------
AR=dict(zip('A I O Q W Y ɑ ɒ ɔ æ a ɛ ɜ ɪ i ʊ u ʌ ə ᵊ ʧ ʤ ŋ θ ð ʃ ʒ ɹ j ɡ h ɾ b d f k l m n p s t v w z'.split(),'EY AY OW OW AW OY AA AA AO AE AE EH ER IH IY UH UW AH AH AH CH JH NG TH DH SH ZH R Y G HH T B D F K L M N P S T V W Z'.split()))
NGUYEN_AM=set('EY AY OW AW OY AA AO AE EH ER IH IY UH UW AH'.split())
def day_am(p):
    """phiên âm trong từ điển thành dãy âm của máy nghe"""
    o=[];st='0'
    for c in p:
        if c in 'ˈˌ':st='1' if c=='ˈ' else '2'
        elif c in AR:
            if AR[c] in NGUYEN_AM:o.append(AR[c]+st);st='0'
            else:o.append(AR[c])
    return o
def ipa(p):return re.sub('[AIOQWYa]',lambda m:dict(A='eɪ',I='aɪ',O='oʊ',Q='əʊ',W='aʊ',Y='ɔɪ',a='æ')[m[0]],p).replace('ʧ','tʃ').replace('ʤ','dʒ').replace('ᵊ','ə').replace('ɹ','r')
def goc_tu(f):
    o={}
    for l in doc(f).splitlines():
        a,_,b=l.partition(' ')
        if b:o.setdefault(a.lower(),b.replace(' ',''))
    return o
class Mau:
    """thư viện từ: cách đọc và đặc trưng của giọng mẫu. Từ chưa có thì tự tạo bằng giọng đọc chạy trên máy, giữ lại cho bài sau"""
    def __init__(s,may):
        s.may=may;s.P=json.loads(doc(C+'/mon/phat_am.json'));s.them=NHA+'/tu_them.json'
        with np.load(C+'/mon/phat_am.npz') as z:s.R={k:z[k] for k in z.files}
        s.chieu=s.R['_chieu'];f=NHA+'/tu_them.npz'
        if os.path.isfile(f) and os.path.isfile(s.them):
            with np.load(f) as z:
                if '_chieu' in z.files and np.array_equal(z['_chieu'],s.chieu):s.R={**{k:z[k] for k in z.files},**s.R};s.P={**json.loads(doc(s.them)),**s.P}      # thư viện của kho đã đổi thì phần tự thêm không còn khớp, tạo lại
    def nen(s,E):return E/np.linalg.norm(E,axis=1,keepdims=True)@s.chieu.T
    def lay(s,w):return [(MAU[i][0],s.R[f'{w}|{i}'].astype(np.float32)/64) for i in range(len(MAU)) if f'{w}|{i}' in s.R]
    def du(s,W):
        """bổ sung các từ chưa có trong thư viện; trả về các từ từ điển cũng không có"""
        thieu=sorted({w for w in W if w not in s.P or not s.lay(w)})
        if not thieu:return []
        CO={l.split(' ',1)[0].lower() for l in doc(f'{NHA}/{AM}/en.phone').splitlines()};la=lambda w:w in s.P or w in CO or any(w[:k] in CO and w[k:] in CO for k in range(3,len(w)-2))
        khong0=[w for w in thieu if not la(w)];thieu=[w for w in thieu if la(w)]      # chữ gõ sai, viết tắt: không có trong từ điển thì khỏi tải thêm
        if not thieu:return khong0
        d=tai(DOC,'tts-models',132);TD=[goc_tu(f'{d}/lexicon-{x}-en.txt') for x in('gb','us')];khong=[]
        for w in thieu:
            if w in s.P:continue
            p=[t.get(w) for t in TD]
            if not all(p):p=next(([t[w[:k]]+t[w[k:]] for t in TD] for k in range(len(w)-3,2,-1) if all(w[:k] in t and w[k:] in t for t in TD)),None)      # từ ghép: neo + pentane
            if p:s.P[w]=p
            else:khong.append(w)
        s.tao([w for w in thieu if w in s.P],d);os.makedirs(NHA,exist_ok=True);G=json.loads(doc(C+'/mon/phat_am.json'))
        ghi(s.them,json.dumps({w:p for w,p in s.P.items() if w not in G},ensure_ascii=False));np.savez_compressed(NHA+'/tu_them.npz',_chieu=s.chieu,**{k:v for k,v in s.R.items() if '|' in k and k.split('|')[0] not in G});return khong0+khong
    def tao(s,W,d):
        import sherpa_onnx as so
        from concurrent.futures import ThreadPoolExecutor
        T=tam();n=max(1,min(4,os.cpu_count() or 1));print(f'  Tạo giọng mẫu cho {len(W)} từ mới, giữ lại cho bài sau',flush=True);KQ={}
        for v,x in((0,'gb'),(1,'us')):
            f=f'{T}/{x}.txt';ghi(f,''.join(f"{w} {' '.join(s.P[w][v])}\n" for w in W)+doc(f'{d}/lexicon-{x}-en.txt'))
            t=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=d+'/model.int8.onnx',voices=d+'/voices.bin',tokens=d+'/tokens.txt',lexicon=f),num_threads=n)))
            for i,(_,y,sid) in enumerate(MAU):
                if y==x:
                    for w in W:
                        g=t.generate(w+'.',sid=sid,speed=1.);a=np.array(g.samples,np.float32)
                        if len(a)>2000:KQ[w,i]=(a,g.sample_rate)
        for (w,i),(a,sr) in KQ.items():s.them_mau(w,i,a,sr)
    def them_mau(s,w,i,a,sr):
        k=round(len(a)*16000/sr);a=np.interp(np.arange(k)*sr/16000,np.arange(len(a)),np.convolve(a,np.hanning(5)/np.hanning(5).sum(),'same') if sr>16000 else a).astype(np.float32)
        q=np.where(np.abs(a)>.02*np.abs(a).max())[0];a=a[q[0]:q[-1]+1];s.R[f'{w}|{i}']=np.clip(np.round(s.nen(s.may.ma(a)[:len(a)//640+3])*64),-127,127).astype(np.int8)
def xa(M,E):
    """khoảng cách từ mẫu M tới đoạn giống nhất trong E (hai đầu E tự do)"""
    D=np.sqrt(np.maximum(0,(M**2).sum(1)[:,None]+(E**2).sum(1)[None]-2*M@E.T));n,m=D.shape;c=D[0].copy();l=np.ones(m)
    for i in range(1,n):
        a,b=c,l;c=np.empty(m);l=np.empty(m);d=D[i];c[0]=a[0]+d[0];l[0]=b[0]+1
        for j in range(1,m):
            x,y=a[j-1],b[j-1]
            if a[j]<x:x,y=a[j],b[j]
            if c[j-1]<x:x,y=c[j-1],l[j-1]
            c[j]=x+d[j];l[j]=y+1
    return float((c/l).min())
def cham(may,mau,x,a,b,tu,ki=None):
    """chấm các từ liền nhau `tu` nằm trong khoảng a..b giây của âm thanh x. [(từ, giây đầu, giây cuối, điểm sai, độ nghiêng Anh-Anh)]"""
    a=max(0,a);E=may.ma(x[int(a*16000):int(b*16000)]);E=E[:int((b-a)/.04)+4];ds=[day_am(mau.P[w][0]) for w in tu]
    if len(E)<sum(map(len,ds)):return [(w,a,b,None,0) for w in tu]
    V=may.canh(E,ds);o=[];N=mau.nen(E)
    for k,(w,(h,p,q)) in enumerate(zip(tu,V)):
        lo=max(0,p-6,V[k-1][2] if k else 0);hi=min(len(E),q+9,*( [V[k+1][1]+2] if k+1<len(V) else []));hi=max(hi,min(len(E),q+3))
        for c in mau.P[w][1:]:
            y=day_am(c)
            if hi-lo>=len(y):h=max(h,may.canh(E[lo:hi],[y])[0][0])
        K=[(g,xa(m,N[lo:hi])) for g,m in mau.lay(w)];gan=lambda g:np.mean(sorted(d for q_,d in K if q_==g)[:2])
        o.append((w,a+lo*.04+.08,a+hi*.04,(min(d for _,d in K),h,*(ki.soi(x[max(0,int((a+lo*.04-.02)*16000)):int((a+hi*.04+.12)*16000)],mau.P[w]) if ki else ())),float(gan('US')-gan('GB'))))
    return o
def muc(d,lech=None):
    """d: (khoảng cách tới giọng mẫu gần nhất, điểm hụt của dãy âm[, điểm trung bình, điểm âm tệ nhất, máy nghe ra gì của mô hình nghe kĩ])"""
    if d is None:return 'không kiểm được'
    if d[0]>=XA:return 'đọc sai'
    return 'nghi đọc sai' if (d[3]<=(LECH if lech is None else lech) if len(d)>2 else (d[0]-.45)/.1-d[1]-1>=NGHI) else 'đạt'
# ---------- tìm từ tiếng Anh trong lời đọc ----------
def loi_chuan(V,ma):
    """{slide: [(đoạn có từ gốc, câu mồi[, đoạn đưa cho AI đọc khi có từ viết theo âm])]}, từ tiếng Anh nằm trong dấu nháy đơn"""
    import loi_doc,giong
    f=next(iter(glob.glob(glob.escape(V)+'/*loi_doc.json')),None)
    if f:return {s['so']:[(d['doc'],d.get('moi',''),loi_doc.doc_theo_am(d)) for d in s['doan']] for s in json.loads(doc(f))['slide']}
    return {i:[(loi_doc.chuan(x,ma),'') for x in loi_doc.doan_goc(t)] for i,(t,_) in giong.loi_goc(V).items()}
def tach(D):
    """[(từ, là tiếng Anh, thứ tự đoạn)]"""
    import moc_audio,loi_doc
    o=[]
    for n,(t,*_) in enumerate(D):
        for k,x in enumerate(loi_doc.TAG.split(t)):
            o+=[(w,1,n) for w in re.findall(r'[^\W\d_]+',x.lower())] if k%2 else [(w,0,n) for w in moc_audio.tach_tu(x)]
    return [(w,1 if e and re.fullmatch('[a-z]+',w) else 0,n) for w,e,n in o]      # có dấu tiếng Việt là lỗi gõ hoặc tên riêng, không phải tiếng Anh
def cho(A,B,dai):
    """chỗ có thể nghe thấy từng cụm tiếng Anh, dựa vào tiếng Việt hai bên. B: [(từ, đầu, cuối)] máy nghe được. [(đầu, cuối, [vị trí trong A])]"""
    import moc_audio
    k=moc_audio.canh_hang([w if not e else '\0' for w,e,_ in A],[w for w,_,_ in B]);k={a:b for a,b in k.items() if not A[a][1] and moc_audio.giong(A[a][0],B[b][0])>=.6};o=[];i=0
    while i<len(A):
        if not A[i][1]:i+=1;continue
        t=next((q for q in range(i-1,-1,-1) if q in k),None);p=next((q for q in range(i,len(A)) if q in k),len(A))      # từ tiếng Việt chắc chắn gần nhất ở hai bên
        L=[q for q in range(i,p) if A[q][1]];o.append((B[k[t]][2]-.12 if t is not None else 0,B[k[p]][1]+.12 if p<len(A) else dai,L));i=p
    return o
def kiem(G,LOI,may=None):
    """G: {slide: giong.Giong}. Trả về [dict(slide, tu, giay, het, diem, nghieng, muc, doan)]"""
    import moc_audio
    T={i:tach(LOI[i]) for i in G if LOI.get(i)};W={w for A in T.values() for w,e,_ in A if e}
    if not W:return [],[]
    may=may or May();mau=Mau(may);khong=mau.du(W);o=[]
    try:ki=MayKi()
    except (Dung,OSError) as e:ki=None;print(f'  Không có mô hình nghe kĩ ({e}). Vẫn kiểm được, nhưng phần lớn từ chỉ sai một hai âm sẽ bị bỏ sót.')
    for i,A in sorted(T.items()):
        if not any(e for _,e,_ in A):continue
        g=G[i];x=moc_audio.giai_ma(g.mp3);dai=len(x)/16000
        B=[(t,a,b) for w,a,b in g.may for t in moc_audio.tach_tu(w)]
        for a,b,L in cho(A,B,dai):
            co=L=[q for q in L if A[q][0] not in khong]
            K=cham(may,mau,x,a,b,[A[q][0] for q in co],ki) if co and b-a>.15 else [(A[q][0],a,b,None,0) for q in co]
            for q,(w,s,e,d,ng) in zip(co,K):
                o.append(dict(slide=i,tu=w,giay=round(s,2),het=round(e,2),diem=d,nghieng=ng,muc=muc(d),doan=A[q][2]))
    if ki and sum(k['muc']=='nghi đọc sai' for k in o)>max(3,NHIEU*len(o)):
        for k in o:k['muc']=muc(k['diem'],LECH_CHAT)
    return o,khong
def giong_nao(K):
    """giọng của cả bài: 'Anh-Mỹ', 'Anh-Anh' hoặc 'chưa rõ'"""
    v=[k['nghieng'] for k in K if k['muc']=='đạt'];m=float(np.mean(v)) if v else 0
    return ('chưa rõ' if len(v)<8 or MY<=m<=MO else 'Anh-Mỹ' if m<MY else 'Anh-Anh'),m
# ---------- báo cáo ----------
def xep(K):
    """gộp theo từ các chỗ cần nghe lại; chắc chắn sai đứng trước"""
    o={}
    for k in K:
        if k['muc']!='đạt':o.setdefault((k['tu'],k['muc']),[]).append(k)
    T=['đọc sai','nghi đọc sai','không kiểm được'];return sorted(o.items(),key=lambda x:(T.index(x[0][1]),x[1][0]['slide']))
def ten_file(g,t):
    """file giọng và giây trong file đó, khi slide có nhiều file ghép lại"""
    import moc_audio,giong
    f={os.path.basename(x):x for x in g.files}
    for n in g.thu_tu:
        d=moc_audio.do_dai_ms(f[n])/1000
        if t<d+giong.NGHI or n==g.thu_tu[-1]:return n,max(0,t)
        t-=d+giong.NGHI
NOI={'đọc sai':'Gần như chắc đọc sai, nên tạo lại','nghi đọc sai':'Có thể đọc sai','không kiểm được':'Máy không kiểm được, nghe giúp'}
CACH_SUA='''<h2>Từ đọc sai thì sửa thế nào</h2><ol><li>Tạo lại đoạn đó vài lần, vẫn giữ câu mồi. Mỗi lần AI đọc một khác, nên chọn lần đúng nhất.</li><li>Vẫn sai thì viết từ đó theo âm trong ô tạo giọng, thử vài cách viết. Đừng sửa lời trong PPT, vì phụ đề lấy từ đó.</li><li>Cắt câu mồi, thay file trong thư mục giọng rồi kiểm lại.</li></ol><p>Máy có thể bỏ sót hoặc báo nhầm. Người làm giọng vẫn phải tự nghe các từ tiếng Anh, kể cả từ máy cho qua ở cuối trang.</p>'''
def dong_giong(K):
    g,m=giong_nao(K);return {'Anh-Mỹ':'Giọng của cả bài nghiêng về Anh-Mỹ. Máy không báo từng từ vì lí do này, các từ bên dưới là nghi sai âm.','Anh-Anh':'Giọng của cả bài: Anh-Anh.','chưa rõ':'Giọng của cả bài: máy chưa kết luận được Anh-Anh hay Anh-Mỹ, nghe thử vài từ.'}[g]
def bao(K,khong,G,LOI,f,ma=''):
    """ghi trang nghe lại, trả về các dòng tóm tắt"""
    def nghe(k):
        n,t=ten_file(G[k['slide']],k['giay']);a=max(0,k['giay']-.35);r=subprocess.run(['ffmpeg','-v','error','-ss','%.2f'%a,'-t','%.2f'%min(6,k['het']-k['giay']+.7),'-i',G[k['slide']].mp3,'-ac','1','-b:a','64k','-f','mp3','-'],capture_output=True).stdout
        return f'<b>Slide {k["slide"]}</b> {e(n)}, giây {t:.1f}',f'<audio controls preload=none src="data:audio/mpeg;base64,{base64.b64encode(r).decode()}"></audio>'
    X=xep(K);P=json.loads(doc(C+'/mon/phat_am.json'));P={**(json.loads(doc(NHA+'/tu_them.json')) if os.path.isfile(NHA+'/tu_them.json') else {}),**P};e=html.escape
    dat=sum(k['muc']=='đạt' for k in K);L=[f'Phát âm: {len(K)} lượt từ tiếng Anh, máy cho qua {dat}, cần nghe lại {len(K)-dat}.',dong_giong(K)]+(['Chữ lạ không có trong từ điển tiếng Anh, máy bỏ qua: '+', '.join(khong)] if khong else []);H=[]
    for (w,m),Q in X:
        ch=[]
        for k in Q:
            cho_,am=nghe(k);d,moi,*r=LOI[k['slide']][k['doan']];d=r[0] if r else d;ch.append(f'<div class=c>{cho_}{"" if not k["diem"] or len(k["diem"])<3 or not k["diem"][4] else ". Máy nghe ra: /"+e(re.sub("[0-9]","",k["diem"][4]))+"/"}{am}<details><summary>Đoạn lời cần tạo lại</summary>{"<p>"+e(moi)+"</p>" if moi else ""}<p>{e(d)}</p></details></div>')
        L.append(f'  {NOI[m]}: {w} ('+', '.join(f'slide {k["slide"]} giây {k["giay"]:.1f}' for k in Q)+')')
        H.append(f'<section class="{"do" if m=="đọc sai" else ""}"><h2>{e(w)} <i>{"/"+e(ipa(P[w][0]))+"/" if w in P else ""}</i></h2><p>{NOI[m]}. <a href="https://dictionary.cambridge.org/pronunciation/english/{w}" target=_blank rel=noopener>Nghe mẫu UK ở Cambridge</a></p>{"".join(ch)}</section>')
    Q=[k for k in K if k['muc']=='đạt'];qua=f'<details class=q><summary>Nghe nốt {len(Q)} lượt từ máy cho qua</summary>'+''.join(f'<div class=c><b>{e(k["tu"])}</b>. {" ".join(nghe(k))}</div>' for k in Q)+'</details>' if Q else ''
    ghi(f,f'''<!DOCTYPE html><html lang=vi><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Phát âm {e(ma)}</title><style>body{{font:16px/1.5 system-ui,sans-serif;max-width:760px;margin:24px auto;padding:0 16px;color:#222;background:#fff}}h1{{font-size:24px}}h2{{font-size:20px;margin:0}}h2 i{{font-weight:400;font-style:normal;color:#555}}section{{border:1px solid #ccc;border-left:6px solid #d99a00;border-radius:6px;padding:12px 16px;margin:14px 0}}section.do{{border-left-color:#c62828}}section p{{margin:4px 0 8px}}.c{{margin:8px 0}}audio{{display:block;height:36px;width:100%;max-width:360px;margin:4px 0}}details{{color:#444}}.q{{margin:24px 0}}.q summary{{font-weight:600;cursor:pointer}}</style><h1>Từ tiếng Anh cần nghe lại {e(ma)}</h1><p>{e(L[0])}<br>{'<br>'.join(e(x) for x in L[1:1+(2 if khong else 1)])}</p>{CACH_SUA}{"".join(H) or "<p>Máy không nghi từ nào.</p>"}{qua}</html>''')
    return L
def thu():
    """thử trên máy này: tạo giọng mẫu cho một từ mới, rồi chấm một bản đọc đúng và một bản đọc nhầm từ khác"""
    may=May();ki=MayKi();mau=Mau(may);w='helicopter'
    if mau.du([w,'oxygen']):raise Dung('không tạo được giọng mẫu')
    import sherpa_onnx as so
    d=NHA+'/'+DOC;t=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=d+'/model.int8.onnx',voices=d+'/voices.bin',tokens=d+'/tokens.txt',lexicon=d+'/lexicon-gb-en.txt'),num_threads=2)))
    g=t.generate(w+'.',sid=24,speed=1.);a=np.array(g.samples,np.float32);k=len(a)*16000//g.sample_rate;x=np.interp(np.arange(k)*g.sample_rate/16000,np.arange(len(a)),a).astype(np.float32)
    A,B=(muc(cham(may,mau,x,0,k/16000,[q],ki)[0][3]) for q in(w,'oxygen'))
    if (A,B)!=('đạt','đọc sai'):raise Dung(f'chấm chưa đúng: bản đọc đúng ra "{A}", bản đọc nhầm ra "{B}"')
    print('KIỂM PHÁT ÂM CHẠY ĐƯỢC TRÊN MÁY NÀY')
def main(A):
    if not A:print(__doc__);sys.exit(2)
    if A[0]=='thu':return thu()
    import giong
    from pptx import Presentation
    V=xuoi(A[0]);ma=A[1] if len(A)>1 else '';R=xuoi(A[2]) if len(A)>2 else V
    if not os.path.isfile(V+'/ppt.pptx'):raise Dung(f'không thấy ppt.pptx trong {V}')
    if not giong.thu_muc(V):raise Dung(f'không thấy thư mục giong trong {V}')
    G,thua,sai=giong.nap(V,len(Presentation(V+'/ppt.pptx').slides))
    for x in sai:print('  XEM LẠI',x)
    LOI=loi_chuan(V,ma);K,khong=kiem(G,LOI)
    if not K:print('Bài không có từ tiếng Anh nào trong lời đọc.');return
    os.makedirs(R,exist_ok=True);f=f'{R}/{ma or "bai"}_PHAT_AM.html';print('\n'.join(bao(K,khong,G,LOI,f,ma)));print('Mở để nghe:',f)
if __name__=='__main__':chinh(main)
