import re,os,copy,uuid,random,hashlib,html
from lxml import etree
from PIL import ImageFont
K=0.8881578947; PX=96/72
HERE=os.path.dirname(os.path.abspath(__file__));FD=os.path.join(HERE,'font','')
FILES={**{('Mulish',k):FD+'Mulish-'+v+'.ttf' for k,v in enumerate(('Regular','Bold','Italic','BoldItalic'))},('Mulish Black',1):FD+'Mulish-Black.ttf',('League Spartan',1):FD+'LeagueSpartan-Bold.ttf',('Arial',0):FD+'LiberationSans-Regular.ttf',('Arial',1):FD+'LiberationSans-Bold.ttf',('Arial',2):FD+'LiberationSans-Italic.ttf',('Arial',3):FD+'LiberationSans-BoldItalic.ttf'}
_c={}
def font(fam,b,i,px):
    k=(fam,(1 if b else 0)+(2 if i else 0))
    if fam in('League Spartan','Mulish Black'):k=(fam,1)
    if (k,px) not in _c:_c[k,px]=ImageFont.truetype(FILES[k],1000)
    return _c[k,px]
def width(t,fam,b,i,px): return font(fam,b,i,px).getlength(t.replace('\r',''))*px/1000
def natural(fam):
    return {'Arial':1.15,'League Spartan':0.92,'Mulish':1.255,'Mulish Black':1.255}[fam]
def G(): return str(uuid.uuid4())
B58='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def key(n=11): return ''.join(random.choice(B58) for _ in range(n))
random.seed(1310)
NHAN='#C2410C'
NS='xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema"'
TU_MAU=[]                                              # [(regex cụm từ, '#màu')]: cùng một khái niệm thì cùng màu ở mọi slide, xem dam_mau.py
def mau_chu(nh,nen):
    """màu của đoạn chữ: nh là màu khái niệm, True là màu nhấn, False là màu thường. Trên nền đậm (chữ trắng) thì giữ chữ trắng"""
    return (nh if nen.startswith('dk1') else nen) if isinstance(nh,str) else NHAN if nh else nen
def runs(s,b=False,i=False):
    """**đậm**, _chỉ số dưới_, ^chỉ số trên^, ~chữ đậm tô màu nhấn~"""
    out=[];bold=b;el='Normal';nh=False;s=re.sub(r'\\([_^~*\\])',lambda m:chr(0xE000+ord(m[1])),s)   # \_ \^ \~ \* là chính ký tự đó
    for t in re.split(r'(\*\*|_|\^|~)',s):
        if t=='**': bold=not bold
        elif t=='~': nh=not nh
        elif t=='_': el='Normal' if el=='Subscript' else 'Subscript'
        elif t=='^': el='Normal' if el=='Superscript' else 'Superscript'
        elif t: out.append((re.sub('[\ue000-\ue0ff]',lambda m:chr(ord(m[0])-0xE000),t),bold or nh,i,el,nh))
    if not TU_MAU or i:return out
    o=[]
    for t,bb,ii,e,nh in out:
        M=sorted(((m.start(),m.end(),c) for q,c in TU_MAU for m in q.finditer(t)),key=lambda x:(x[0],-x[1])) if e=='Normal' and not nh else [];x=0
        for a,z,c in M:
            if a<x:continue
            if a>x:o.append((t[x:a],bb,ii,e,nh))
            o.append((t[a:z],True,ii,e,c));x=z
        if x<len(t):o.append((t[x:],bb,ii,e,nh))
    return o
def doc(paras,fam='Arial',pt=20,color='dk1,00',b=False,i=False,align='Left',ls=21,ul0=False,nl='\n',gian=0):
    """paras: chuỗi hoặc ('*',chuỗi) cho gạch đầu dòng. Mỗi đoạn trừ đoạn cuối phải kết thúc bằng dấu xuống dòng ngay trong Span, thiếu thì Storyline nối liền hai đoạn"""
    o=[f'<Document {NS}>','  <Content>']
    for n,p in enumerate(paras):
        bul=isinstance(p,tuple); s=p[1] if bul else p; fs=pt
        if bul and p[0]!='*': fs=p[0];bul=False
        o+=['    <Block>',f'      <Style FlowDirection="LeftToRight" LeadingMargin="{23.98026 if bul else 0}" TrailingMargin="0" FirstLineMargin="0" Justification="{align}" ListLevel="1" LineSpacingRule="Multiple" LineSpacing="{ls}" SpacingBefore="0" SpacingAfter="0">',
         f'        <ListStyle ListType="{"Bullet" if bul else "None"}" ListTypeFormat="Plain" Start="1" Color="{color}" BulletChar="•" BulletFont="Arial">','          <BulletPicture Size="0x0" />','        </ListStyle>','      </Style>']
        R=runs(s,b,i) or [('',b,i,'Normal',False)]
        for k,(t,bb,ii,el,nh) in enumerate(R):
            cl=mau_chu(nh,color)
            o+=[f'      <Span Text="{html.escape(t)}{"&#xA;" if k==len(R)-1 and n<len(paras)-1 else ""}">',f'        <Style FontFamily="{fam}" FontSize="{fs*K:.6f}" FontIsBold="{bb}" FontIsItalic="{ii}" FontIsUnderline="{ul0 and n==0}" FontIsStrikeout="False" ForegroundColor="{cl}" BackgroundColor="#000000,00" Elevation="{el}" Spacing="{gian}" DisplayCase="AsIs" LinkColor="{color}" />','      </Span>']
        o+=['    </Block>']
    o+=['  </Content>','</Document>']
    return nl.join(o)
SUB=0.65
RONG=[]
def layout(d,w):
    """đo xuống dòng tham lam; trả về (cao, [[dòng]...])"""
    H=0;L=[]
    for bl in etree.fromstring(d).iter('Block'):
        st=bl.find('Style'); ind=float(st.get('LeadingMargin'))/K*PX if st.get('ListStyle') is None and bl.find('Style/ListStyle').get('ListType')=='Bullet' else 0
        toks=[];mx=0
        for s in bl.iter('Span'):
            z=s.find('Style');px=float(z.get('FontSize'))/K*PX;fam=z.get('FontFamily');mx=max(mx,px*natural(fam))
            q=px*(SUB if z.get('Elevation')!='Normal' else 1)
            for part in re.findall(r' +|[^ \n]+',s.get('Text')): toks.append((part,width(part,fam,z.get('FontIsBold')=='True',z.get('FontIsItalic')=='True',q)))
        # gộp token liền nhau thành từ
        words=[];cur=['',0]
        for t,x in toks:
            if t[0]==' ':
                if cur[0]:words.append(tuple(cur));cur=['',0]
                words.append((' ',x))
            else:cur[0]+=t;cur[1]+=x
        if cur[0]:words.append(tuple(cur))
        lines=[['',0]];sp=0
        for t,x in words:
            if t==' ':sp=x;continue
            c=lines[-1]
            if x>w-ind+.5:RONG.append((t,round(x),round(w-ind)))
            if c[0] and c[1]+sp+x>w-ind: lines.append([t,x])
            else:
                c[0]+=(' ' if c[0] else '')+t;c[1]+=(sp if c[1] else 0)+x
        H+=len(lines)*mx*float(st.get('LineSpacing'))/20; L.append(lines)
    return H,L
def reid(e):
    m={}
    for x in e.iter():
        for a in('g','verG'):
            if x.get(a) and x.tag not in('g',): 
                n=G(); 
                if a=='g':m[x.get(a)]=n
                x.set(a,n)
    for x in e.iter():
        for a in('parentG','copiedG','playG'):
            if x.get(a) in m:x.set(a,m[x.get(a)])
    for p in e.iter('prop'):
        if p.findtext('key')=='morphKey':p.find('val/str').text=key()
    return e
def fmt(v): return ('%.4f'%v).rstrip('0').rstrip('.')
def setloc(e,l,t,r,b):
    x=e.find('loc')
    for k,v in zip('ltrb',(l,t,r,b)):x.set(k,fmt(v))
def fill(e,clr):
    b=e.find('bG')
    for k in('solidFill','noFill','gradFill','picFill'):
        for q in b.findall(k):b.remove(q)
    b.insert(0,etree.fromstring(f'<solidFill><clr>{clr}</clr></solidFill>' if clr else '<noFill/>'))
def line(e,clr,w=1):
    b=e.find('bG')
    for k in('solidLine','noLine','gradLine'):
        for q in b.findall(k):b.remove(q)
    b.insert(1,etree.fromstring(f'<solidLine><clr>{clr}</clr></solidLine>' if clr else '<noLine/>'))
    b.find('lineStyle').set('w',str(w)); b.find('lineStyle').set('dash','sld')
RGB=lambda h:f'<srgbClr val="{h}"/>'
SCH=lambda n,g=None:f'<schemeClr val="{n}"/>'+(f'<grad val="{g}"/>' if g else '')
def anim(e,on):
    a=e.find('animEffect')
    for c in list(a):a.remove(c)
    if on:a.append(etree.fromstring('<entr><fade dur="PT0.5S" lvl="none" easingDir="none" easingType="lin" dir="none"/></entr>'))
def settext(e,d):
    t=e.find('text')
    if t is None:
        t=etree.Element('text');e.find('hLink').addnext(t)
    t.text=d
    pl='\n'.join(''.join(s.get('Text') for s in b.iter('Span')).rstrip('\n') for b in etree.fromstring(d).iter('Block'))
    e.find('plain').text=pl
def write(path,root,standalone=True):
    s=etree.tostring(root,encoding='unicode'); s=re.sub(r'(?<! )/>',' />',s)
    h='<?xml version="1.0" encoding="utf-8"'+(' standalone="yes"' if standalone else '')+'?>'
    open(path,'wb').write(b'\xef\xbb\xbf'+(h+s).encode('utf-8'))

A62='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
def b62(g):
    n=(int.from_bytes(uuid.UUID(g).bytes_le[:8],'little')&((1<<62)-1))|(1<<62); o=''
    while n:n,r=divmod(n,62);o=A62[r]+o
    return o
