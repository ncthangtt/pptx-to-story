"""Giọng đọc của bài: tìm file theo số slide, máy tự nghe, đối chiếu với lời giảng trong kịch bản, tính giây hiện cho từng khối, gắn vào .story.
Xem trước khi dựng:  python3 giong.py <thư mục đầu vào>
Giọng nằm trong giong/ (hoặc voice/, audio/) của thư mục đầu vào. Tên file có số slide: Slide5.mp3, 05.mp3, Su10_Bai12_5.mp3, Slide5_an.mp3 + Slide5_mac.mp3."""
import sys,os,re,glob,json,subprocess,hashlib,tempfile,shutil
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/bo_sua/scripts']
import moc_audio
from khop_loi import noi_nhac
DUOI=('.mp3','.wav','.m4a','.ogg','.aac','.wma','.flac')
NGHI=.4   # giây nghỉ giữa hai file của cùng một slide
def so_slide(ten):
    """số slide trong tên file; None nếu không có"""
    t=os.path.splitext(ten)[0]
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
def doc_kich_ban(V):
    """{slide: lời giảng} đọc từ kich_ban.docx. Hiểu hai kiểu: mỗi slide một bảng, hoặc một bảng có cột Slide."""
    p=os.path.join(V,'kich_ban.docx')
    if not os.path.exists(p):return {}
    import docx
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
# ---- máy nghe
def nghe(f):
    """[(từ, bắt đầu, kết thúc)] của một file, None nếu máy chưa cài bộ nghe nào"""
    from types import SimpleNamespace
    return moc_audio.lay_loi(f,{},SimpleNamespace(nghe_may=False,model='small',ngon_ngu='vi',gpu=False))
class Giong:
    """giọng của một slide: mp3 (đã ghép nếu nhiều file), từ và giờ, câu phụ đề"""
    def __init__(s,i,files,loi,W):
        s.i=i;s.files=files;s.loi=loi or '';s.cb=[];s.khop=None;P=[]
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
        """khoi: [(chữ, cụm mốc hoặc None)] theo thứ tự hiện. Trả về [(ms, kiểu)], kiểu là 'nghe' (khớp lời) hoặc 'ước' (lời không nhắc tới, chia giữa hai khối bên cạnh)."""
        UV=[]
        for chu,cum in khoi:
            T=moc_audio.tach_tu(cum or chu);L=[]
            if T:L=[(t,min(1,sl/len(T)) if len(T)<=8 else min(1,sl/min(len(T),14))) for t,_,sl,_ in noi_nhac(T,s.am)]
            if len(T)==1:L=[(a,1) for t,a,_ in s.am if t==T[0]][:3]
            UV.append(sorted({round(t,2):d for t,d in L if d>=.45}.items()))
            if cum and not UV[-1]:s.cb.append(f'không tìm thấy cụm mốc "{cum}" trong giọng đọc')
        # chọn dãy mốc tăng dần có tổng điểm cao nhất, khối không khớp thì bỏ trống
        S=[(0,-1.,[])]
        for L in UV:
            N={}
            for d,t,c in S:
                for g,x in [(None,0)]+[(g,x) for g,x in L if g>=t-.05]:
                    k=t if g is None else g;v=(d+x-(0 if g is None else .002*g),k,c+[g])
                    if k not in N or v[0]>N[k][0]:N[k]=v
            S=list(N.values())
        kq=max(S,key=lambda x:x[0])[2]
        for i,L in enumerate(UV):          # lời nói khác thứ tự trên slide: vẫn lấy nếu khớp rất chắc
            if kq[i] is None and L and max(x for _,x in L)>=.8:kq[i]=max(L,key=lambda q:q[1])[0]
        ra=[None if t is None else (max(300,round(t*1000)-moc_audio.SOM),'nghe') for t in kq];het=max(1000,s.ms-1500);n=len(ra)
        for i in range(n):
            if ra[i]:continue
            j=i
            while j<n and ra[j] is None:j+=1
            a=ra[i-1][0] if i else 500;b=ra[j][0] if j<n else max(a+1500*(j-i),min(het,a+4000*(j-i+1)));b=min(b,het) if b>a else a
            k=j-i;buoc=(b-a)/(k+1) if i else (b-a)/k if j<n and b>a else 0
            if not i and j==n:buoc=het*.6/k
            for x in range(i,j):ra[x]=(round(min(het,a+buoc*(x-i+(1 if i else 0)))),'ước')
        return [(min(het,t),k) for t,k in ra]
def nap(V,n,loi=None,khai=None,bo=(),vt=None):
    """nạp giọng cho cả bài: {slide: Giong}. loi: {slide: lời giảng} thắng kịch bản."""
    F,thua=tim(V,n,khai,vt);KB=doc_kich_ban(V);KB={vt[k-1]:v for k,v in KB.items() if k<=len(vt)} if vt else KB;KB.update(loi or {});W=tempfile.mkdtemp();G={};hong=[]
    for i in sorted(F):
        if i in bo:continue
        try:G[i]=Giong(i,F[i],KB.get(i),W)
        except (moc_audio.LoiStory,subprocess.CalledProcessError):hong.append(f'slide {i}: file giọng {", ".join(os.path.basename(f) for f in F[i])} hỏng hoặc rỗng, không đọc được. Xin lại file.')
    loi_=hong
    for i,g in G.items():
        if g.khop is not None and g.khop<.6 and g.noi<.75:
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
    print('Slide chưa có giọng:',', '.join(str(i) for i in range(1,n+1) if i not in G) or 'không');print('File không dùng:',', '.join(thua) or 'không');print('\n'.join(L))
