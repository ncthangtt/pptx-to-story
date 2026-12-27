"""Kiểm cấu trúc file .story so với ngữ pháp học từ file thật.
Dùng: kiem_story.py file.story mau.json [template.story]   (có template thì tách riêng điểm lạ vốn có sẵn trong template)"""
import sys,zipfile,json,re,hashlib,os,collections
from lxml import etree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hoc_mau import loai,di
from lib import b62
z=zipfile.ZipFile(sys.argv[1]);M=json.load(open(sys.argv[2]));N={n for n in z.namelist() if n[-1]!="/"};L=[]
def loi(*a):L.append(' '.join(map(str,a)))
if z.testzip():loi('CRC hỏng',z.testzip())
if len(N)!=sum(n[-1]!="/" for n in z.namelist()):loi('tên file trùng trong gói')
X={}
for n in N:
    if n.endswith(('.xml','.rels','.psmdcp')):
        b=z.read(n)
        if b[:3]!=b'\xef\xbb\xbf':loi('thiếu BOM',n)
        if b'ns0:' in b:loi('ns0:',n)
        X[n]=etree.fromstring(b[3:] if b[:3]==b'\xef\xbb\xbf' else b)
HINH={'rect','oval','roundDiagCorner','upArrow','rightArrow','triangle','pentagonArrow','snipRoundSingleCorner','snipDiagCorner','parallelogram'};KHO={}
def nguphap(k):
    """Các hình khối cùng một kiểu ghi, chỉ khác tên. Hình nào ít gặp trong bài mẫu thì mượn thêm ngữ pháp của roundRect."""
    if k in KHO:return KHO[k]
    g=M.get(k);a,b=k.split('>',1);r=M.get('shapeLst>roundRect') if a=='shapeLst' and b in HINH else M.get('roundRect>'+b) if a in HINH else None
    if r and g:
        s=lambda x:sorted(set(g[x])|set(r[x]));q=lambda x:sorted(set(g[x])&set(r[x]))
        g=dict(n=0,must=q('must'),chm=q('chm'),at={**r['at'],**g['at']},ch=s('ch'),before=[*g['before'],*r['before']])
    KHO[k]=g or r;return KHO[k]
bad=collections.Counter()
for n,r in X.items():
    if not(n.startswith('story/slides/slide') or n in('story/story.xml','story/theme/theme.xml','docProps/summary.xml')):continue
    if n.endswith('.rels'):continue
    for k,e in di(r):
        g=nguphap(k);w=os.path.basename(n)
        if g is None:bad[w,'thẻ lạ '+k]+=1;continue
        a=set(e.attrib)
        for x in set(g['must'])-a:bad[w,f'{k} thiếu @{x}']+=1
        for x in a-set(g['at']):bad[w,f'{k} thuộc tính lạ @{x}']+=1
        for x,v in e.attrib.items():
            s=g['at'].get(x)
            if s and g['n']>60 and v not in s and not(v in('true','false') and set(s)<={'true','false'}) and not re.fullmatch(r'-?[\d.]+(E[+-]?\d+)?|PT[\d.]+S|[0-9A-Fa-f]{6}',v) and not re.search(r'[0-9a-f]{8}-',v) and x not in('name','typeName','fontNm','displayName','originalText','thumbnail','text','note'):bad[w,f'{k} @{x}="{v[:40]}" chưa từng thấy']+=1
        c=[x.tag for x in e if isinstance(x.tag,str)]
        for x in set(g['chm'])-set(c)-({'trig'} if e.tag=='trigLst' else set()):bad[w,f'{k} thiếu con <{x}>']+=1
        B={tuple(q) for q in g['before']}
        if e.tag=='shapeLst':continue
        for i,x in enumerate(c):
            if x not in g['ch']:bad[w,f'{k} con lạ <{x}>']+=1;continue
            for y in c[i+1:]:
                if y in g['ch'] and (x,y) not in B and not any((x,q) in B and (q,y) in B for q in g['ch']):bad[w,f'{k} thứ tự lạ <{x}> trước <{y}>']+=1
for (w,m),c in bad.items():loi(w,m,f'({c} chỗ)')
# quan hệ
def base(n):
    d,f=os.path.split(n);return os.path.join(os.path.dirname(d),f[:-5])
ct=X['[Content_Types].xml'];ov={e.get('PartName') for e in ct if e.get('PartName')};df={e.get('Extension').lower() for e in ct if e.get('Extension')}
for o in ov:
    if o[1:] not in N:loi('Content_Types trỏ file không có',o)
for n in N-{'[Content_Types].xml'}:
    if '/'+n not in ov and n.rsplit('.',1)[-1].lower() not in df:loi('thiếu content type',n)
tro=set()
for n,r in X.items():
    if not n.endswith('.rels'):continue
    ids=[e.get('Id') for e in r]
    if len(ids)!=len(set(ids)):loi('Id trùng trong',n)
    for e in r:
        if e.get('TargetMode')=='External':continue
        t=e.get('Target');t=t[1:] if t[0]=='/' else os.path.normpath(os.path.join(os.path.dirname(base(n)),t))
        tro.add(t)
        if t not in N:loi('rels hỏng',n,t)
for n in N:
    if n not in tro and not n.endswith('.rels') and n!='[Content_Types].xml':loi('file mồ côi, không ai trỏ tới',n)
# media
st=X['story/story.xml'];th=X['story/theme/theme.xml']
md={hashlib.md5(z.read(n)).hexdigest():n for n in N if n.startswith('story/media/')}
D={}
for ten,r,p in(('story',st,'mediaLst/mediaLst'),('theme',th,'assetLst/mediaLst')):
    for m in r.find(p):
        h=m.findtext('md5Checksum/stream');D.setdefault(ten,{})[m.get('g')]=h
        if h not in md:loi(ten,'media không có file',m.get('displayName'))
        elif int(m.get('bytes'))!=z.getinfo(md[h]).file_size:loi(ten,'sai bytes',m.get('displayName'))
if set(D['story'])!=set(D['theme']):loi('danh sách media story và theme lệch',len(set(D['story'])^set(D['theme'])))
rel={e.get('Id'):e.get('Target')[1:] for e in X['story/_rels/story.xml.rels']}
SL=[rel.get(e.text) for e in st.iter('sldId')];g={X[n].get('g'):n for n in SL}
al=[n for n in N if re.fullmatch(r'story/slides/[^/]+\.xml',n)]
if sorted(SL)!=sorted(al):loi('sldIdLst và file slide lệch')
lay={r.get('internalG') for n,r in X.items() if n.startswith('story/slideLayouts/') and not n.endswith('.rels')}
O=set('00000000-0000-0000-0000-000000000000'.split())
for e in st.iter('sldId'):
    if e.text!='R'+b62(X[rel[e.text]].get('g')):loi('mã slide không khớp GUID',e.text)
for n in SL:
    r=X[n]
    if r.get('layoutG') not in lay:loi(n,'layoutG hỏng')
    rm={e.get('Target')[1:] for e in X[n.replace('slides/','slides/_rels/')+'.rels']}
    for e in r.iter():
        a=e.get('assetG')
        if a and a not in O:
            if a not in D['story']:loi(n,'assetG không có trong mediaLst',a)
            elif next((x for x in rm if x.startswith(f'story/media/R{b62(a)}.')),md[D['story'][a]]) not in rm:loi(n,'media thiếu trong rels',a)
        j=e.get('jumpG')
        if j and j not in O and j not in g:loi(n,'jumpG hỏng',j)
    gs=[e.get('g') for e in r.find('shapeLst')];
    if len(gs)!=len(set(gs)):loi(n,'g trùng giữa các đối tượng')
    allg=[e.get('g') for e in r.iter() if e.get('g')];d=[k for k,c in collections.Counter(allg).items() if c>1]
    if d:loi(n,'GUID g trùng',len(d))
    P=set(gs)
    for e in r.find('shapeLst'):
        if e.get('parentG') and e.get('parentG') not in P:loi(n,'parentG hỏng',e.get('name'))
        if e.tag=='group' and any(c.text not in P for c in e.findall('childLst/g')):loi(n,'group trỏ con không có')
# chữ: hai lỗi chỉ lộ ra khi mở bằng Storyline, trình duyệt không thấy
from cong_thuc import rong_dong
from lib import K,PX
for i,n in enumerate(SL,1):
    for e in X[n].iter():
        if not isinstance(e.tag,str):continue
        for d in(e.findtext('text'),e.get('text')):
            if not d or '<Block' not in d:continue
            Bk=list(etree.fromstring(d).iter('Block'));T=[''.join(q.get('Text') or '' for q in b.iter('Span')) for b in Bk]
            for a,b in zip(T,T[1:]):
                if not a.endswith('\n'):loi(f'slide {i}: thiếu dấu xuống dòng giữa hai đoạn, Storyline sẽ nối liền: "{a.strip()[-20:]}{b.strip()[:20]}"')
            lc=e.find('loc')
            if e.tag!='textBox' or lc is None or e.get('wrap')!='true' or 'FontFamily="Cambria Math"' not in d or len(T)>1 or ' ' not in T[0].strip():continue
            m=e.find('textMargin');le=[float(m.get(k)) if m is not None else 0 for k in 'lr'];hop=abs(float(lc.get('r'))-float(lc.get('l')))-sum(10 if v<0 else v for v in le);cao=abs(float(lc.get('b'))-float(lc.get('t')));w=rong_dong(Bk[0]);pt=max(float(q.find('Style').get('FontSize')) for q in Bk[0].iter('Span'))/K
            if w and cao<1.9*pt*PX*1.17 and w*1.03+2>hop:loi(f'slide {i}: ô công thức hẹp, Storyline sẽ tự ngắt dòng: "{T[0].strip()[:40]}" cần {w*1.03+2:.0f}, có {hop:.0f}')
for e in st.iter('tocSlideEntry'):
    if e.get('refG') not in g and not any(a.tag=='deleted' for a in e.iterancestors()):loi('mục lục trỏ slide không có',e.get('refG'))
sm=[e.get('g') for e in X['docProps/summary.xml'].iter('slide')]
if sm!=[X[n].get('g') for n in SL]:loi('summary.xml lệch danh sách slide')
if len(sys.argv)>3:
    import subprocess
    g0=set(subprocess.run([sys.executable,__file__,sys.argv[3],sys.argv[2]],capture_output=True,text=True).stdout.splitlines());cu=[x for x in L if x in g0]
    L=[x for x in L if x not in g0]
    if cu:
        import collections
        D=collections.defaultdict(list)
        for x in cu:D[re.sub(r'(sai bytes) .*',r'\1',x)].append(x)
        print('Có sẵn từ trước (template hoặc bản trước khi sửa), không phải lỗi mới:',*[k if len(v)==1 else f'{k}: {len(v)} chỗ' for k,v in D.items()],sep='\n  ')
print(len(SL),'slide,',len(N),'file.',('KHÔNG LỖI' if not L else f'{len(L)} LỖI'));print('\n'.join(L));sys.exit(bool(L))
