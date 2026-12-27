"""Giọng đọc của bài: tìm file theo số slide, máy tự nghe, đối chiếu với lời giảng trong kịch bản, tính giây hiện cho từng khối, gắn vào .story.
Xem trước khi dựng:  python3 giong.py <thư mục đầu vào>
Giọng nằm trong giong/ (hoặc voice/, audio/) của thư mục đầu vào. Tên file có số slide: Slide5.mp3, 05.mp3, Su10_Bai12_5.mp3, Slide5_an.mp3 + Slide5_mac.mp3."""
import sys,os,re,glob,json,subprocess,hashlib,tempfile,shutil,collections,atexit
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/bo_sua/scripts']
import moc_audio
DUOI=('.mp3','.wav','.m4a','.ogg','.aac','.wma','.flac')
NGHI=.4   # giây nghỉ giữa hai file của cùng một slide
def so_slide(ten):
    """số slide trong tên file; None nếu không có"""
    t=re.sub(r'(?i)(?<![a-z])[a-z]{2}\d{1,2}B\d+(?=[ _.-]|$)','',os.path.splitext(ten)[0])      # mã bài (LS10B12) không phải số slide
    m=re.match(r'\s*(\d+)',t) or re.search(r'sl?i?d?l?i?d?e?[ _-]*(\d+)',t,re.I) if re.match(r'\s*\d|.*s[lid]{2,4}e?[ _-]*\d',t,re.I) else None
    if m:return int(m[1])
    m=re.findall(r'\d+',t);return int(m[-1]) if m else None
def thu_muc(V):return next((d for x in('giong','voice','audio','Giong','Voice','Audio') for d in [os.path.join(V,x)] if os.path.isdir(d)),None)
def tim(V,n,khai=None,vt=None):
    """số trong tên file là số slide trên PPT; vt: vị trí trong bài của từng slide PPT, khi kế hoạch có chèn thêm slide.
    {slide: [file]}, [file không dùng]. khai: {slide: [tên file]} do file kế hoạch chỉ định, thắng cách đoán theo tên."""
    d=thu_muc(V);o={};thua=[]
    if not d:return o,thua
    khai=khai or {};da=set()
    for i,L in khai.items():
        for f in L or []:
            if not os.path.isfile(os.path.join(d,f)):raise SystemExit(f'DỪNG: slide {i} khai giọng "{f}" nhưng không có file này trong {os.path.basename(d)}/')
            o.setdefault(i,[]).append(os.path.join(d,f));da.add(f)
    for f in sorted(os.listdir(d)):
        if not f.lower().endswith(DUOI) or f in da:continue
        i=so_slide(f)
        if vt and i:i=vt[i-1] if i<=len(vt) else None
        if i and 1<=i<=n and i not in khai:o.setdefault(i,[]).append(os.path.join(d,f))
        else:thua.append(f)
    return o,thua
# ---- lời giảng trong kịch bản
def sach(t):
    """bỏ dấu ngắt giọng // và / đứng riêng, chỉ dẫn trong ngoặc vuông"""
    t=re.sub(r'\[[^\]]*\]',' ',t);t=re.sub(r'(?<!\S)/{1,3}(?!\S)|//+',' ',t);return re.sub(r'[ \t\u00a0]+',' ',t).strip()
def doc_kich_ban(V,nguyen_van=False):
    """{slide: lời giảng} đọc từ kich_ban.docx. Hiểu hai kiểu: mỗi slide một bảng, hoặc một bảng có cột Slide."""
    p=os.path.join(V,'kich_ban.docx')
    if not os.path.exists(p):return {}
    import docx
    sach=(lambda x:x.strip()) if nguyen_van else globals()['sach']
    o={};thu=0
    for t in docx.Document(p).tables:
        dau=[c.text.strip().lower() for c in t.rows[0].cells];j=next((k for k,x in enumerate(dau) if 'lời giảng' in x or 'lời thoại' in x or 'lời đọc' in x),None)
        if j is None:continue
        cs=next((k for k,x in enumerate(dau) if re.match(r'(slide|stt|số)\b',x)),None)
        if cs is None:
            thu+=1;o[thu]=sach('\n'.join(r.cells[j].text for r in t.rows[1:]))
        else:
            for r in t.rows[1:]:
                m=re.search(r'\d+',r.cells[cs].text)
                if m:o[int(m[0])]=sach((o.get(int(m[0]),'')+'\n'+r.cells[j].text).strip())
    return {k:v for k,v in o.items() if v}
def ghi_chu_ppt(V):
    """{slide: lời trong phần Ghi chú của PPT}, chép nguyên văn"""
    p=os.path.join(V,'ppt.pptx')
    if not os.path.exists(p):return {}
    from pptx import Presentation
    o={i:s.notes_slide.notes_text_frame.text.replace('\v','\n').strip() for i,s in enumerate(Presentation(p).slides,1) if s.has_notes_slide and s.notes_slide.notes_text_frame is not None}
    return {i:t for i,t in o.items() if t}
def loi_goc(V):
    """{slide: (lời nguyên văn, nguồn)}: Ghi chú của PPT trước, trống thì kịch bản. Danh sách cho thiết kế, file lời đọc và bước soát đều lấy ở đây"""
    try:K=doc_kich_ban(V,True)
    except Exception as e:print(f'  Không đọc được kich_ban.docx ({type(e).__name__})');K={}
    return {**{i:(t,'kịch bản') for i,t in K.items()},**{i:(t,'phần Ghi chú của PPT') for i,t in ghi_chu_ppt(V).items()}}
# ---- máy nghe
def nghe(f):
    """[(từ, bắt đầu, kết thúc)] của một file, None nếu máy chưa cài bộ nghe nào"""
    from types import SimpleNamespace
    return moc_audio.lay_loi(f,{},SimpleNamespace(nghe_may=False,model='small',ngon_ngu='vi',gpu=False))
# ---- lúc hiện của từng khối
HU=set('và của các có là được với trong cho khi một những này đó thì ở từ đến ra vào như về để theo bằng do cũng còn đã sẽ rất hay hoặc các em chúng ta'.split())
TAN=.93
def diem_moc(KH,am,giong):
    """KH: [(từ của khối, từ của nhãn)]. am: [(từ, bắt đầu, kết thúc)] của lời giảng. Trả về cho mỗi khối: [(giây, điểm 0..1)].
    Từ có ở nhiều khối, hay lặp trong lời, và từ nằm cuối khối thì nhẹ cân: một cụm lặp lại như "đời sống" không đủ để đặt mốc."""
    N=[t for t,_,_ in am];dem=collections.Counter(N);df=collections.Counter(t for T,L in KH for t in set(T)|set(L));ra=[]
    for T,L in KH:
        tat=L+[t for t in T if t not in L] if L else T;w={}
        for p,t in enumerate(tat):
            if t not in w:w[t]=(.25 if t in HU else 1)/df[t]/max(1,dem[t])**.35/(1+p/14)
        if not w:ra.append([]);continue
        # từ của khối ứng với từ trong lời (máy nghe có thể lệch một dấu)
        ung=[next((t for t in ([x] if x in w else [y for y in w if len(y)>2 and giong(x,y)>=.8])),None) for x in N]
        mau=.72*sum(x*TAN**p for p,x in enumerate(sorted(w.values(),reverse=True)[:14]));dai=min(44,max(5,round(len(tat)*1.7)));lon=max(w.values());uv=[]
        thu={t:p for p,t in reversed(list(enumerate(tat)))}
        for j,t in enumerate(ung):
            if t is None or w[t]<.12*lon and t in HU:continue
            if len(w)>2 and not any(ung[q] and ung[q]!=t for q in range(j+1,min(len(N),j+5))):continue
            thay=set();d=0;ke=None;het=j
            for q in range(j,min(len(N),j+dai)):
                x=ung[q]
                if x is None:
                    if q-het>12:break
                    continue
                het=q
                if x not in thay:thay.add(x);d+=w[x]*TAN**(q-j)*(1 if ke is None or thu[x]>ke-1 else .7)
                ke=thu[x]
            uv.append((am[j][1],min(1,d/mau)))
        ra.append(uv)
    return ra
def chon_moc(UV,phat=.012):
    """dãy mốc tăng dần có tổng điểm cao nhất; khối không đủ điểm thì bỏ trống"""
    # cùng một ý được nhắc nhiều lần thì ưu tiên lần đầu
    tre=lambda L:(lambda g0:{g:min(.3,phat*max(0,g-g0)) for g,_ in L})(min([g for g,x in L if x>=.6*max(y for _,y in L)] or [0]))
    S=[(0,-1.,[])];UV=[[(g,x) for g,x in L if x>=.33] for L in UV]
    for L in UV:
        T=tre(L);N={}
        for d,t,c in S:
            for g,x in [(None,0)]+[(g,x) for g,x in L if g>t+.3]:
                k=t if g is None else g;v=(d+x-(0 if g is None else T[g]),k,c+[None if g is None else (g,x)])
                if k not in N or v[0]>N[k][0]:N[k]=v
        S=list(N.values())
    kq=max(S,key=lambda x:x[0])[2]
    for i,L in enumerate(UV):          # lời nói khác thứ tự trên slide
        if L:
            T=tre(L);b=max(L,key=lambda q:q[1]-T[q[0]])
            if b[1]>=.7 and (kq[i] is None or b[1]-kq[i][1]>.35):kq[i]=b
    return kq
def do_am(f):
    """(độ to LUFS, [(bắt đầu, kết thúc) khoảng lặng], độ dài giây). Không đo được thì (None, [], 0)"""
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','silencedetect=noise=-42dB:d=0.9,ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
    to=re.findall(r'I:\s+(-?[\d.]+) LUFS',r);a=[float(x) for x in re.findall(r'silence_start: (-?[\d.]+)',r)];b=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',r)];d=moc_audio.do_dai_ms(f)/1000
    return (float(to[-1]) if to and float(to[-1])>-69 else None),[(max(0,x),y) for x,y in zip(a,b+[d]*(len(a)-len(b)))],d
def soi_am(G,lech=2.5,dau=.9,giua=1.5):
    """so độ to giữa các slide, tìm khoảng lặng dài. Ghi vào phần XEM LẠI của từng slide, trả về các dòng cần nói ngay"""
    D={i:do_am(g.mp3) for i,g in G.items()};T=sorted(v[0] for v in D.values() if v[0] is not None);o=[]
    if not T:return o
    m=T[len(T)//2]
    for i,(to,L,d) in D.items():
        c=[]
        if to is not None and abs(to-m)>lech:c.append(f'giọng {"to" if to>m else "nhỏ"} hơn các slide khác khoảng {abs(to-m):.0f} dB')
        for a,b in L:
            if a<.05 and b>=dau:c.append(f'lặng {b:.1f} giây đầu trước khi đọc')
            elif b>=d-.1:
                if b-a>=giua:c.append(f'lặng {b-a:.1f} giây cuối, slide bị kéo dài thêm chừng đó')
            elif b-a>=giua:c.append(f'nghỉ {b-a:.1f} giây lúc {a:.1f} giây')
        G[i].cb+=c;o+=[f'slide {i}: {x}' for x in c]
    if m<-24:o.append(f'cả bài đọc nhỏ ({m:.0f} LUFS), nên thu hoặc chỉnh to hơn')
    return o
class Giong:
    """giọng của một slide: mp3 (đã ghép nếu nhiều file), từ và giờ, câu phụ đề"""
    def __init__(s,i,files,loi,W):
        s.i=i;s.thieu_dai=0;s.files=files;s.loi=loi or '';s.cb=[];s.khop=None;P=[]
        for f in files:
            d=nghe(f)
            if d is None:raise SystemExit('DỪNG: máy chưa có bộ nghe giọng. Chạy: bash cai_dat.sh')
            P.append((f,d))
        A=moc_audio.tach_tu(s.loi)
        if len(P)>1:P.sort(key=lambda x:s._vi_tri(A,x[1]))
        s.thu_tu=[os.path.basename(f) for f,_ in P];s.mp3=os.path.join(W,f'Slide{i:02d}.mp3');s.nguon=P[0][1].nguon
        if len(P)==1 and P[0][0].lower().endswith('.mp3'):shutil.copy(P[0][0],s.mp3)
        else:
            L=[];n=len(P)
            for f,_ in P:L+=['-i',f]
            F=''.join(f'[{k}:a]aresample=44100,aformat=channel_layouts=mono{",apad=pad_dur=%s"%NGHI if k<n-1 else ""}[a{k}];' for k in range(n))+''.join(f'[a{k}]' for k in range(n))+f'concat=n={n}:v=0:a=1[o]'
            subprocess.run(['ffmpeg','-v','error','-y',*L,'-filter_complex',F,'-map','[o]','-b:a','128k',s.mp3],check=True)
        s.ms=moc_audio.do_dai_ms(s.mp3);t0=0;s.may=[]
        for f,d in P:s.may+=[(w,a+t0,b+t0) for w,a,b in d.tu];t0+=moc_audio.do_dai_ms(f)/1000+NGHI
        B=moc_audio.LoiDoc(s.may,s.nguon,True).am()
        if A:
            k=moc_audio.canh_hang(A,[t for t,_,_ in B]);tot={a:b for a,b in k.items() if moc_audio.giong(A[a],B[b][0])>=.5};s.khop=len(tot)/len(A)
            s.noi=len(set(tot.values()))/max(1,len(B))   # phần giọng có trong lời giảng
            if s.khop>=.6:
                s.tu=moc_audio.gio_tung_tu(s.loi,B,k);thieu=moc_audio.cum([a for a in range(len(A)) if a not in k],5);thua=moc_audio.cum([b for b in range(len(B)) if b not in set(k.values())],5)
                s.thieu_dai=max([b-a for a,b in thieu] or [0])
                for a,b in thieu:s.cb.append('giọng không đọc đoạn: "'+' '.join(A[a:b])[:110]+'"')
                for a,b in thua:s.cb.append(f'giọng đọc thêm lúc {B[a][1]:.1f} giây, không có trong lời giảng: "'+' '.join(x[0] for x in B[a:b])[:110]+'"')
                for q in moc_audio.soi_lap(B,s.ms,A):s.cb.append(f'có thể đọc lặp lúc {q["tu"]:.1f} đến {q["den"]:.1f} giây: "{q["nghe"][:90]}"')
        if not hasattr(s,'tu'):
            s.tu=[(w.lower(),a,b) for w,a,b in s.may]
            if s.khop is None:s.cb.append('không có lời giảng để đối chiếu: phụ đề lấy từ máy nghe, chưa có dấu câu, cần đọc lại')
        s.am=[(t,a,b) for w,a,b in s.tu for t in moc_audio.tach_tu(w)]
    def _vi_tri(s,A,d):
        """chỗ file này nằm trong lời giảng, để ghép nhiều file đúng thứ tự"""
        if not A:return 0
        B=[t for t,_,_ in d.am()][:40];k=moc_audio.canh_hang(B,A);v=sorted(b for a,b in k.items() if moc_audio.giong(B[a],A[b])>=.6);return v[len(v)//2] if v else 0
    def vtt(s):return moc_audio.ghi_vtt(moc_audio.chia_cau(s.tu))
    def tu_sach(s):return [[re.sub(r'^\W+|\W+$','',w) or w,round(a,3),round(b,3)] for w,a,b in s.tu if moc_audio.tach_tu(w)]
    def moc(s,khoi):
        """khoi: [(chữ, cụm mốc hoặc None, nhãn hoặc None)] theo thứ tự hiện. Trả về [(ms, kiểu)], kiểu là 'nghe' (khớp chắc với lời), 'đoán' (khớp yếu, phải nghe lại) hoặc 'ước' (lời không nhắc tới, chia giữa hai khối bên cạnh)."""
        N=[t for t,_,_ in s.am];KH=[];UV=[]
        for chu,cum,nhan in khoi:KH.append((moc_audio.tach_tu(cum or chu),[] if cum else moc_audio.tach_tu(nhan or '')))
        UV=diem_moc(KH,s.am,moc_audio.giong)
        tim=lambda T:[s.am[j][1] for j in range(len(N)-len(T)+1) if T and all(moc_audio.giong(a,b)>=.8 for a,b in zip(T,N[j:]))]
        for i,(chu,cum,nhan) in enumerate(khoi):
            L=KH[i][1]                               # nhãn của khối được đọc nguyên văn: lúc đó là lúc nên hiện
            if len(L)>1:UV[i]=sorted({**dict(UV[i]),**{g:max(.95,dict(UV[i]).get(g,0)) for g in tim(L)}}.items())
            # cụm mốc do người viết kế hoạch chỉ định: tìm đúng nguyên cụm
            if not cum:continue
            g=tim(KH[i][0])
            if g:UV[i]=[(x,1.5) for x in g]
            else:s.cb.append(f'không tìm thấy cụm mốc "{cum}" trong giọng đọc');UV[i]=diem_moc([(moc_audio.tach_tu(chu),[])],s.am,moc_audio.giong)[0]
        kq=chon_moc(UV)
        ra=[None if q is None else (max(300,round(q[0]*1000)-moc_audio.SOM),'nghe' if q[1]>=.6 else 'đoán') for q in kq];het=max(1000,s.ms-1500);n=len(ra)
        for i in range(n):
            if ra[i]:continue
            j=i
            while j<n and ra[j] is None:j+=1
            a=ra[i-1][0] if i else 500;b=ra[j][0] if j<n else max(a+1500*(j-i),min(het,a+4000*(j-i+1)));b=min(b,het) if b>a else a
            k=j-i;buoc=(b-a)/(k+1) if i else (b-a)/k if j<n and b>a else 0
            if not i and j==n:buoc=het*.6/k
            for x in range(i,j):ra[x]=(round(min(het,a+buoc*(x-i+(1 if i else 0)))),'ước')
        return [(min(het,t),k) for t,k in ra]
tu_loi=lambda t:moc_audio.tach_tu(t)
def nap(V,n,loi=None,khai=None,bo=(),vt=None,du=()):
    """nạp giọng cho cả bài: {slide: Giong}. loi: {slide: lời giảng} thắng kịch bản. du: các slide mà người làm đã nghe lại và xác nhận giọng đúng."""
    F,thua=tim(V,n,khai,vt);KB=doc_kich_ban(V);GC={i:sach(t) for i,t in ghi_chu_ppt(V).items()};doi=lambda K:{vt[k-1]:v for k,v in K.items() if k<=len(vt)} if vt else K;KB,GC=doi(KB),doi(GC);phu={i:t for i,t in KB.items() if i in GC and tu_loi(t)!=tu_loi(GC[i]) and i not in(loi or {})};KB.update(GC);KB.update(loi or {});W=tempfile.mkdtemp(prefix='pptx_to_story_');atexit.register(shutil.rmtree,W,True);G={};hong=[]
    for i in sorted(F):
        if i in bo:continue
        try:
            G[i]=Giong(i,F[i],KB.get(i),W)
            if i in phu and (G[i].khop or 0)<.9:          # Ghi chú và kịch bản khác nhau: theo bản nào giọng đọc đúng hơn
                h=Giong(i,F[i],phu[i],W)
                if (h.khop or 0)>(G[i].khop or 0):h.cb.append('giọng đọc theo kịch bản, không theo Ghi chú của PPT');G[i]=h;KB[i]=phu[i]
        except (moc_audio.LoiStory,subprocess.CalledProcessError):hong.append(f'slide {i}: file giọng {", ".join(os.path.basename(f) for f in F[i])} hỏng hoặc rỗng, không đọc được. Xin lại file.')
    loi_=hong
    for i,g in G.items():
        if g.khop is None or i in du:continue
        if g.khop>=.6:
            if g.thieu_dai>=12:print(f'  CẦN NGHE LẠI slide {i}: giọng bỏ một đoạn {g.thieu_dai} từ của lời giảng. '+max((c for c in g.cb if c.startswith('giọng không đọc')),key=len))
            continue
        if g.noi>=.75:
            loi_.append(f'slide {i}: giọng {", ".join(g.thu_tu)} mới đọc {g.khop*100:.0f}% lời giảng, còn thiếu một đoạn. Thiếu file giọng, hoặc kịch bản đã đổi sau khi thu.');continue
        if g.khop<.6:
            c={k:len(set(t for t,_,_ in g.am)&set(moc_audio.tach_tu(v)))/max(1,len(set(moc_audio.tach_tu(v)))) for k,v in KB.items()};k=max(c,key=c.get)
            loi_.append(f'slide {i}: giọng {", ".join(g.thu_tu)} chỉ khớp {g.khop*100:.0f}% lời giảng'+(f', giống lời của slide {k} hơn' if k!=i and c[k]>.6 else '')+'. Có thể nhầm file.')
    return G,thua,loi_
def gan(story,G,ra):
    """gắn giọng, phụ đề và mốc từng từ vào file .story"""
    W=tempfile.mkdtemp();os.mkdir(W+'/phu_de');viec=[]
    for i,g in sorted(G.items()):
        t=f'Slide{i:02d}';shutil.copy(g.mp3,f'{W}/{t}.mp3');open(f'{W}/phu_de/{t}.vtt','w',encoding='utf-8',newline='\n').write(g.vtt());json.dump(g.tu_sach(),open(f'{W}/phu_de/{t}.json','w',encoding='utf-8'),ensure_ascii=False)
        viec.append(dict(lam='audio',slide=i,file=t+'.mp3'))
    json.dump(viec,open(W+'/viec.json','w'));r=subprocess.run([sys.executable,HERE+'/bo_sua/scripts/sua_story.py',story,'--viec',W+'/viec.json','--ra',ra],capture_output=True,text=True)
    if r.returncode or not os.path.exists(ra):raise SystemExit('DỪNG: không gắn được giọng\n'+r.stdout[-1500:]+r.stderr[-1500:])
    shutil.rmtree(W)
if __name__=='__main__':
    from pptx import Presentation
    V=sys.argv[1];n=len(Presentation(V+'/ppt.pptx').slides);G,thua,L=nap(V,n)
    for i,g in G.items():
        print(f'slide {i}: {" + ".join(g.thu_tu)}, {g.ms/1000:.1f} giây, '+('chưa có lời giảng' if g.khop is None else f'khớp {g.khop*100:.0f}% lời giảng'));[print('   xem lại:',c) for c in g.cb]
    print('Âm lượng và khoảng lặng:','; '.join(soi_am(G)) or 'đều')
    print('Slide chưa có giọng:',', '.join(str(i) for i in range(1,n+1) if i not in G) or 'không');print('File không dùng:',', '.join(thua) or 'không');print('\n'.join(L))
