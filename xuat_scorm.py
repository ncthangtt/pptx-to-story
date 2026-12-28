"""Đọc một file .story và chuyển thành gói SCORM 1.2 (HTML). Chỉ dùng dữ liệu nằm trong file .story, không đọc nguồn nào khác.
Dùng:    python3 xuat_scorm.py bai.story goi.zip
Đối chiếu: python3 xuat_scorm.py --doi-chieu bai.story goi.zip   (dựng lại từ .story rồi so từng file với gói)
Đây không phải gói do Articulate Storyline publish."""
from PIL import Image
import copy,math,sys,zipfile,hashlib,html,re,json,os,io,collections
from lxml import etree
from cong_thuc import rong_dong
HERE=os.path.dirname(os.path.abspath(__file__));K=0.8881578947;PXPT=96/72
NAT={'Arial':1.15,'League Spartan':.92,'Mulish':1.255,'Cambria Math':1.17}
FONTS={'League Spartan':{(700,'normal'):'LeagueSpartan-Bold.ttf',(400,'normal'):'LeagueSpartan-Regular.ttf'},
 'Mulish':{(400,'normal'):'Mulish-Regular.ttf',(700,'normal'):'Mulish-Bold.ttf',(400,'italic'):'Mulish-Italic.ttf',(700,'italic'):'Mulish-BoldItalic.ttf',(900,'normal'):'Mulish-Black.ttf'}}
FDIR=[os.path.join(HERE,'font'),os.path.expanduser('~/.fonts/du_an')]
ZERO='00000000-0000-0000-0000-000000000000'
class Story:
    def __init__(s,path):
        s.raw=open(path,'rb').read();s.ten=os.path.basename(path);s.sha=hashlib.sha256(s.raw).hexdigest()
        s.z=zipfile.ZipFile(io.BytesIO(s.raw));s.tk=collections.Counter();s.cb=collections.Counter()
        s.st=s.x('story/story.xml')
        md={hashlib.md5(s.z.read(n)).hexdigest():n for n in s.z.namelist() if n.startswith('story/media/')}
        s.media={};s.alt={}
        for m in s.st.find('mediaLst/mediaLst'):
            s.media[m.get('g')]=md.get(m.findtext('md5Checksum/stream'))
        s.out={};s.da_nen={};s.fonts=set()
        rel={e.get('Id'):e.get('Target').lstrip('/') for e in s.x('story/_rels/story.xml.rels')}
        s.slides=[s.x(rel[e.text]) for e in s.st.find('sceneLst').iter('sldId')]
        s.maG={};s.cc={};s.bien={v.get('g'):(v.get('name'),v.get('dataType'),v.get('val')) for v in s.st.iter('var')}
        for m in s.st.find('mediaLst/mediaLst'):
            if m.get('ClosedCaptionsAssetGuid'):s.cc[m.get('g')]=m.get('ClosedCaptionsAssetGuid')
        s.idx={r.get('g'):i for i,r in enumerate(s.slides)}
        s.lay={}
        for n in s.z.namelist():
            if re.fullmatch(r'story/slideLayouts/[^/]+\.xml',n):
                r=s.x(n);s.lay[r.get('internalG')]=r
        s.sch=dict(dk1='000000',lt1='FFFFFF',dk2='1F497D',lt2='EEECE1',accent1='4F81BD',accent2='C0504D',accent3='9BBB59',accent4='8064A2',accent5='4BACC6',accent6='F79646',custom1='277FCD',custom2='00E4EE',incorrect='800000')          # ba màu cuối đo từ ảnh nhỏ do Storyline chụp, dùng khi template không khai
        s.goc=dict(s.sch)
    def x(s,n):return etree.fromstring(s.z.read(n).lstrip(b'\xef\xbb\xbf'),etree.XMLParser(huge_tree=True))
    def dem(s,w,ok=True):(s.tk if ok else s.cb)[w]+=1
    # ---- media
    def url(s,g):
        n=s.media.get(g)
        if not n:s.dem('media không tìm thấy trong gói',False);return ''
        b=s.z.read(n);e=os.path.splitext(n)[1].lower()
        for k,v in((b'\x89PNG','.png'),(b'GIF8','.gif'),(b'\xff\xd8','.jpg'),(b'ID3','.mp3')):
            if b.startswith(k):e=v
        o='media/'+os.path.splitext(os.path.basename(n))[0]
        if o in s.da_nen:return s.da_nen[o]
        if e=='.png' and len(b)>300_000:             # ảnh chụp lưu PNG rất nặng: ảnh không trong suốt thì đóng gói bằng JPEG
            im=Image.open(io.BytesIO(b));k=im.convert('RGBA')
            if k.getextrema()[3][0]==255:
                q=io.BytesIO();k.convert('RGB').save(q,'JPEG',quality=90,subsampling=0)
                if q.tell()<len(b)*.7:b=q.getvalue();e='.jpg';s.tk['ảnh PNG lớn đóng gói bằng JPEG (file .story giữ ảnh gốc)']+=1
        s.da_nen[o]=o+e;s.out[o+e]=b;return o+e
    # ---- màu
    def shade(s,h,g):
        r=[int(h[i:i+2],16)/255 for i in(0,2,4)];g=int(g)
        if h.upper()=='FFFFFF' and g:f={6:.95,7:.85,8:.75,9:.65,10:.5}.get(g,1);r=[f]*3
        elif g in(6,7,8):f={6:.8,7:.6,8:.4}[g];r=[c+(1-c)*f for c in r]
        elif g in(9,10):f={9:.75,10:.5}[g];r=[c*f for c in r]
        return ''.join('%02X'%round(c*255) for c in r)
    def col(s,e,ph=None):
        if e is None:return None
        c=e.find('.//srgbClr')
        if c is not None:h=c.get('val')
        else:
            c=e.find('.//schemeClr')
            if c is None:return None
            v=c.get('val')
            if v not in s.sch:s.dem('màu theme chưa đọc được: '+v,False)
            h=s.sch.get(v,'888888');g=e.find('.//grad')
            if g is not None:h=s.shade(h,g.get('val'))
        sh=e.find('.//shade')
        if sh is not None:f=int(sh.get('val'))/100000;h=''.join('%02X'%round(int(h[i:i+2],16)*f) for i in(0,2,4))
        a=e.find('.//alpha');return '#'+h+('' if a is None else '%02X'%round(int(a.get('val'))/100000*255))
    def tcol(s,v):
        if not v or v.startswith('#'):return (v or '#000')[:7]
        n,_,g=v.partition(',');h=s.sch.get(n)
        if h is None:s.dem('màu chữ chưa đọc được: '+n,False);h='000000'
        g=int(g or '0',16);return '#'+(s.shade(h,g) if g else h)
    # ---- chữ
    def doc(s,d,W=0,H=0):
        """W, H: chỗ dành cho chữ. Đoạn mà công cụ tính là vừa một dòng thì cấm trình duyệt tự ngắt, để máy người xem có font rộng hơn cũng không gãy công thức"""
        o='';d=re.sub(r'^<\?xml.*?\?>','',d.replace('\r',''))
        for b in etree.fromstring(d).iter('Block'):
            z=b.find('Style');a=z.attrib if z is not None else {};lt=b.find('Style/ListStyle')
            bul=lt is not None and lt.get('ListType') not in(None,'None');mx=0;h=''
            if bul and lt.get('ListType')!='Bullet':s.dem('danh sách đánh số',False)
            for q in b.iter('Span'):
                y=q.find('Style');y=y.attrib if y is not None else {};px=float(y.get('FontSize','12'))/K*PXPT;fam=y.get('FontFamily') or 'Arial'
                base='Mulish' if fam.startswith('Mulish') else 'League Spartan' if fam.startswith('League Spartan') else fam
                w=700 if y.get('FontIsBold')=='True' else 400
                if 'Black' in fam:w=900
                if 'Extra' in fam:w=700
                it='italic' if y.get('FontIsItalic')=='True' else 'normal'
                s.fonts.add((base,w,it));mx=max(mx,px*NAT.get(base,1.2))
                e={'Subscript':'font-size:.65em;vertical-align:-.22em;line-height:0','Superscript':'font-size:.65em;vertical-align:.42em;line-height:0'}.get(y.get('Elevation'),'')
                t=html.escape(q.get('Text').rstrip('\n').replace('\n',' '));t=f'<span style="{e}">{t}</span>' if e else t
                ho="'Cong thuc','Cong thuc 2','Cambria Math'" if base=='Cambria Math' else f"'{base}'"
                h+=f'<span style="font-family:{ho},Arial,\'Arial du phong\',sans-serif;font-size:{px:.2f}px;color:{s.tcol(y.get("ForegroundColor"))};font-weight:{w}'+(';font-style:italic' if it=='italic' else '')+(f';letter-spacing:{float(y.get("Spacing") or 0)/K*PXPT:.2f}px' if float(y.get('Spacing') or 0) else '')+(';text-decoration:underline' if y.get('FontIsUnderline')=='True' else '')+f'">{t}</span>'
            mx=mx or 16
            ls=float(a.get('LineSpacing') or 20);lh=ls/K*PXPT if a.get('LineSpacingRule')=='Exactly' else mx*ls/20
            rg=rong_dong(b) if W else None;cam=rg is not None and (rg<=W-float(a.get('LeadingMargin') or 0)/K*PXPT or H<1.9*mx and all(q.find('Style[@FontFamily="Cambria Math"]') is not None for q in b.iter('Span') if q.get('Text').strip()))
            m=[float(a.get(k) or 0)/K*PXPT for k in('SpacingBefore','SpacingAfter','LeadingMargin','FirstLineMargin')]
            o+=f'<div class="b" style="line-height:{lh:.2f}px;text-align:{(a.get("Justification") or "Left").lower()};padding:{m[0]:.1f}px 0 {m[1]:.1f}px {m[2]:.1f}px;font-size:{mx/1.2:.1f}px{";white-space:pre" if cam else ""}">'+(f'<i class="u" style="left:{max(0,m[2]-20):.1f}px">{html.escape(lt.get("BulletChar") or "•")}</i>' if bul else '')+(h or '&nbsp;')+'</div>'
        return o
    # ---- một đối tượng -> html
    def shp(s,x,ox=0,oy=0,trong_state=False):
        t0=x.tag;lc=x.find('loc');l,t,r,b=[float(lc.get(k)) for k in 'ltrb'];fx=l>r;fy=t>b
        l,r=min(l,r),max(l,r);t,b=min(t,b),max(t,b);w,h=r-l,b-t;L,T=l+ox,t+oy;rot=float(x.get('rot') or 0)
        tf=(['rotate(%sdeg)'%x.get('rot')] if rot>0 else [])+(['scaleX(-1)'] if fx else [])+(['scaleY(-1)'] if fy else [])
        pos=f'left:{L:.2f}px;top:{T:.2f}px;width:{w:.2f}px;height:{h:.2f}px;'
        bg=x.find('bG');f=s.col(bg.find('solidFill'));sl=bg.find('solidLine');ln=s.col(sl);ls=bg.find('lineStyle');lw=float(ls.get('w'))*float(ls.get('scale')) if ln else 0
        gr=bg.find('gradFill')
        if gr is not None:
            q=[(int(k.get('pos')),s.col(k)) for k in gr.find('stops')];f=None;grad='linear-gradient(%sdeg,%s)'%(90+float(gr.get('angle') or 0),','.join(f'{c} {p}%' for p,c in sorted(q)))
        else:grad=''
        stl='';sd=bg.find('shdw');pv=sd.find('preset').get('val') if sd is not None and sd.find('preset') is not None else 'noShdw'
        bong=''
        if pv not in('noShdw','cstm'):
            g=math.radians(float(sd.get('angle')));d=float(sd.get('dist'));bong=f"filter:drop-shadow({d*math.cos(g):.1f}px {d*math.sin(g):.1f}px {float(sd.get('blur'))/2:.1f}px {s.col(sd) or '#0005'});"
        if t0=='group' or t0=='sound':return ''
        if t0 in('pic','svgimage'):
            s.dem('ảnh GIF' if (s.media.get(x.get('assetG')) or '').lower().endswith('.gif') else 'ảnh')
            u=s.url(x.get('assetG'));al=x.find('altTextGenerationData');al=html.escape(al.get('originalText') or '') if al is not None else ''
            c=x.find('crop/rect');n=s.media.get(x.get('assetG'))
            if c is not None and n:                      # vùng cắt tính bằng điểm ảnh của ảnh gốc: đặt ảnh lớn trong khung che phần thừa
                W,H=Image.open(io.BytesIO(s.z.read(n))).size;a,b,r_,d=(float(c.get(k)) for k in 'ltrb')
                if r_-a>1 and d-b>1 and r_<=W*1.02 and d<=H*1.02:
                    if a>.5 or b>.5 or r_<W-.5 or d<H-.5:
                        kx,ky=w/(r_-a),h/(d-b);return f'<div class="s" style="{pos}overflow:hidden;{bong}{"transform:"+" ".join(tf)+";" if tf else ""}"><img alt="{al}" src="{u}" style="position:absolute;max-width:none;left:{-a*kx:.2f}px;top:{-b*ky:.2f}px;width:{W*kx:.2f}px;height:{H*ky:.2f}px"></div>'
                else:s.dem('ảnh có vùng cắt (crop) không đọc được: vẽ nguyên ảnh',False)
            return f'<img alt="{al}" src="{u}" style="{pos}{bong}{"transform:"+" ".join(tf)+";" if tf else ""}">'
        if t0=='table':
            s.dem('bảng');tb=x.find('table');cs=[float(c.get('width')) for c in tb.find('columns')];y=0;o=''
            for ro in tb.find('rows'):
                xx=0;hh=float(ro.get('height'))
                for c,cw in zip(ro.find('cells'),cs):
                    if c.get('rowSpan','1') not in('1','0') or c.get('columnSpan','1') not in('1','0'):s.dem('ô bảng gộp',False)
                    m=c.find('style/margins');bc=s.col(c.find('style/topBorder')) or 'transparent';va={'Top':'flex-start','Bottom':'flex-end'}.get(c.find('style').get('verticalAlign'),'center')
                    o+=f'<div class="c" style="left:{xx:.2f}px;top:{y:.2f}px;width:{cw:.2f}px;height:{hh:.2f}px;align-items:{va};background:{s.col(c.find("style/background/fillColor")) or "transparent"};box-shadow:0 0 0 .5px {bc},inset 0 0 0 .5px {bc}"><div style="width:100%;padding:{m.get("t")}px {m.get("r")}px {m.get("b")}px {m.get("l")}px">{s.doc(c.get("text"),cw-float(m.get("l"))-float(m.get("r")),hh)}</div></div>';xx+=cw
                y+=hh
            return f'<div class="s" style="{pos}">{o}</div>'
        if t0=='clkAreaRect':s.dem('vùng bấm');return f'<div class="s" style="{pos}"></div>'
        n=lambda *p:'clip-path:polygon('+','.join(f'{a}% {b}%' for a,b in p)+');'
        P={'rightArrow':n((0,25),(50,25),(50,0),(100,50),(50,100),(50,75),(0,75)),'leftArrow':n((100,25),(50,25),(50,0),(0,50),(50,100),(50,75),(100,75)),
           'upArrow':n((25,100),(25,50),(0,50),(50,0),(100,50),(75,50),(75,100)),'downArrow':n((25,0),(25,50),(0,50),(50,100),(100,50),(75,50),(75,0)),
           'pentagonArrow':n((0,0),(100-25*h/w if w else 75,0),(100,50),(100-25*h/w if w else 75,100),(0,100))}
        m=min(w,h);rad=''
        if t0=='roundRect':
            rc=x.find('rndC');pr=x.find('prstGeom/roundRect');v=.16666667
            if rc is not None:
                k=1 if rc.get('usePc')=='false' else m;rad='border-radius:%s;'%' '.join('%.1fpx'%(float(rc.get(q))*k) for q in('rTL','rTR','rBR','rBL'))
            else:rad='border-radius:%.1fpx;'%(float(pr.get('radius'))*m if pr is not None and pr.get('radius') else v*m)
        elif t0=='roundDiagCorner':rad=f'border-radius:{m*.17:.1f}px 0 {m*.17:.1f}px 0;'
        elif t0=='oval':rad='border-radius:50%;'
        elif t0 in P:rad=P[t0]
        elif t0=='arrow':
            s.dem('đường kẻ có mũi tên');X1,Y1,X2,Y2=(w if fx else 0),(h if fy else 0),(0 if fx else w),(0 if fy else h);dx,dy=X2-X1,Y2-Y1;v=(dx*dx+dy*dy)**.5 or 1;dx/=v;dy/=v;z=max(4.,lw*3)
            return f'<svg class="s" style="{pos}min-width:1px;min-height:1px;overflow:visible"><path d="M{X1:.2f} {Y1:.2f}L{X2:.2f} {Y2:.2f}M{X2-z*dx+z*.6*dy:.2f} {Y2-z*dy-z*.6*dx:.2f}L{X2:.2f} {Y2:.2f}L{X2-z*dx-z*.6*dy:.2f} {Y2-z*dy+z*.6*dx:.2f}" fill="none" stroke="{ln}" stroke-width="{lw}" stroke-linejoin="round" stroke-linecap="round"/></svg>'
        elif t0=='line':
            s.dem('đường kẻ');return f'<svg class="s" style="{pos}min-width:1px;min-height:1px;overflow:visible"><line x1="{w if fx else 0}" y1="{h if fy else 0}" x2="{0 if fx else w}" y2="{0 if fy else h}" stroke="{ln}" stroke-width="{lw}"/></svg>'
        elif t0 not in('rect','textBox'):
            s.dem('hình chưa hỗ trợ: '+t0,False)
            if x.findtext('text') is None or '<Span' not in x.findtext('text'):return ''
            f=ln=None;grad=''
        s.dem({'textBox':'hộp chữ'}.get(t0,'hình khối'))
        pf=bg.find('picFill')
        if pf is not None and pf.get('assetG'):stl+=f'background:url({s.url(pf.get("assetG"))}) center/100% 100%;'
        if f:stl+=f'background:{f};'
        if grad:stl+=f'background:{grad};'
        if ln and lw:
            if ls.get('dash') not in('sld','cstm','def'):stl+=f'outline:{lw}px dashed {ln};outline-offset:-{lw/2}px;'
            else:stl+=f'box-shadow:0 0 0 {lw/2}px {ln},inset 0 0 0 {lw/2}px {ln};'
        inner='';tx=x.findtext('text')
        if tx and '<Span' in tx:
            q=x.find('textMargin');M=[(d if float(q.get(k))<0 else float(q.get(k))) for k,d in(('l',10),('t',5),('r',10),('b',5))] if q is not None else [0]*4
            va=x.get('vertAlign');va='flex-start' if va=='t' or(va!='m' and t0=='textBox') else 'flex-end' if va=='b' else 'center'
            inner=s.doc(tx,w-M[0]-M[2],h-M[1]-M[3])
        hinh=f'<div class="s" style="inset:0;{stl}{rad}{bong}{"transform:"+" ".join(q for q in tf if "scale" in q)+";" if fx or fy else ""}"></div>' if stl else ''
        chu=f'<div class="t" style="padding:{M[1]}px {M[2]}px {M[3]}px {M[0]}px;justify-content:{va}">{inner}</div>' if inner else ''
        return f'<div class="s" style="{pos}{"transform:rotate("+x.get("rot")+"deg);" if rot>0 else ""}">{hinh}{chu}</div>'
    # ---- trigger
    VIEC=('jumpToSlide','CompleteCourse','exitProject','showSubSlide','hideSubSlide','changeShapeState','adjustVar')
    SK={'OnClick','OnStart','OnEnd','OnMouseHover','OnTimelineEvent','OnNextButtonClick','OnPreviousButtonClick','OnStateChange','OnVarChange','OnVariableChange','OnMediaComplete','OnDrop','OnHover','OnStopIntersect','OnClicksOutSide'}
    THA=dict(OnDrop='dropLst',OnHover='hoverLst',OnStopIntersect='stopIntersectLst')
    def ma(s,g):return s.maG.setdefault(g,len(s.maG))
    def dk(s,c):
        """một điều kiện: ['s', vật, bằng?, tên trạng thái, nối] hoặc ['v', biến, phép so, giá trị, biến khác, nối]"""
        q=c.find('shapeState');noi=1 if c.get('andOr')=='or' else 0
        if c.get('dataType')=='state':return ['s',s.ma(q.get('shapeG')),1 if q.get('op')=='eq' else 0,q.get('name'),noi]
        v=s.bien.get(c.get('varG'))
        if v is None:s.dem('điều kiện dùng biến không có trong bài',False);return None
        if c.get('dataType')!='value' or c.get('op') not in('eq','noteq','gt','gte','lt','lte'):s.dem(f'điều kiện {c.get("dataType")} {c.get("op")}',False);return None
        gt=float(c.get('floatVal1') or 0) if v[1] in('num','number','double','int') else (c.get('boolVal') or '').lower()=='true' if v[1]=='bool' else c.get('strVal1') or ''
        if v[0].split('.')[0] in('Player','Project','Slide','Scene','Menu','MenuSection','Question','Results'):s.dem('điều kiện dùng biến có sẵn của Storyline: '+v[0],False);return None
        return ['v',v[0],c.get('op'),gt,None,noi]
    def trig(s,t,i):
        d=t.find('data');a=d.get('action');ev=d.get('event')
        if d.get('enabled')=='false':return None
        o=dict(ev=ev,a=a)
        if a=='playMedia' and d.find('audio') is not None and d.find('audio').get('playG') in s.nhac:return None   # nhạc nền, đã đọc ở slide()
        if a=='playMedia' and ev in('OnStart','OnMediaComplete'):s.dem('trigger phát nhạc '+ev,False);return None
        if a not in s.VIEC or ev not in s.SK:s.dem(f'trigger {a} khi {ev}',False);return None
        if a=='jumpToSlide':
            j=d.find('slide').get('jumpG') if d.find('slide') is not None else None;q=d.get('actSubType')
            o['to']=s.idx.get(j) if q=='spec' else i+1 if q=='next' else i-1 if q in('prev','previous') else None
            if o['to'] is None:s.dem('trigger chuyển tới slide không có trong bài',False);return None
            o['nav']=d.get('NavigationIntent')
        elif a in('showSubSlide','hideSubSlide'):
            l=d.find('sldLayer');h,g=l.get('hideG'),l.get('showG')
            if a=='showSubSlide' and not g:s.dem('trigger mở lớp không ghi lớp nào',False);return None
            if g and a=='showSubSlide':o['lop']=s.ma(g)
            if a=='hideSubSlide':o['lop']=s.ma(h) if h else None
        elif a=='changeShapeState':o['vat']=s.ma(d.find('shape').get('setStateG'));o['st']=d.find('shape').get('setStateName')
        elif a=='adjustVar':
            q=d.find('other');v=s.bien.get(q.get('varG'))
            if v is None:s.dem('trigger đổi biến không có trong bài',False);return None
            if q.get('op') not in('ass','add','minus','sub','mul','div') or q.get('useVar')=='true' or q.get('useRandom')=='true':s.dem(f'phép tính biến {q.get("op")}'+(' với biến khác' if q.get('useVar')=='true' else ''),False);return None
            o.update(bien=v[0],op=q.get('op'),gt=(q.get('boolVal') or '').lower()=='true' if v[1]=='bool' else float(q.get('dblVal') or 0) if v[1] in('num','number','double','int') else q.get('varVal1') or '')
        if ev in s.THA:
            g=[x.text for x in d.find('shape/'+s.THA[ev])]
            if not g:s.dem(f'trigger {ev} không ghi đích',False);return None
            o['dich']=[s.ma(x) for x in g];s.dem('trigger kéo thả '+ev)
        if ev=='OnClicksOutSide':o['tru']=[s.ma(x.text) for x in d.find('clickLst')]
        if ev=='OnTimelineEvent':
            m=re.fullmatch(r'PT(?:(\d+)M)?([\d.]+)S',d.find('other').get('time') or '')
            if not m:s.dem('trigger theo mốc cue point',False);return None
            o['luc']=round((int(m[1] or 0)*60+float(m[2]))*1000)
        if ev=='OnStateChange':
            q=d.find('shape').get('stateName');g=[x.text or x.get('g') for x in d.find('shape/stateLst')] if d.find('shape/stateLst') is not None else []
            if not q or not any(g):s.dem('trigger khi đổi trạng thái: chưa đọc được vật nào',False);return None
            o['nghe']=[s.ma(x) for x in g if x];o['khi']=q
        if ev in('OnVarChange','OnVariableChange','OnMediaComplete'):s.dem(f'trigger {a} khi {ev}',False);return None
        C=[s.dk(c) for c in t.findall('condLst/trigCond')]
        if None in C:s.dem('trigger bị bỏ vì có điều kiện chưa đọc được: '+a,False);return None
        if C:o['neu']=C;s.dem('điều kiện của trigger',True)
        s.dem('trigger '+a);return o
    def order(s,L):
        kids={};G={x.get('g') for x in L if isinstance(x.tag,str)}
        for x in L:
            if isinstance(x.tag,str):p=x.get('parentG');kids.setdefault(p if p in G else None,[]).append(x)
        def go(k,cha):
            for x in sorted(kids.get(k,[]),key=lambda e:int(e.get('zOrder'))):
                yield x,cha
                if x.tag=='group':yield from go(x.get('g'),cha+[x])
        return go(None,[])
    def tg(s,x):
        c=x.find('tmCtxLst');c=c[0] if c is not None and len(c) else None
        return (float(c.get('start')),float(c.get('dur')),c.get('untilEnd')=='true' or c.get('alwysShw')=='true') if c is not None else (0,0,True)
    def fx(s,x):
        a=x.find('animEffect');q={}
        for k in('entr','exit'):
            e=a.find(k) if a is not None else None
            if e is None or not len(e):continue
            n=e[0]
            if n.tag!='fade':s.dem(f'hiệu ứng {k} {n.tag}: thay bằng hiện ngay',False);continue
            m=re.fullmatch(r'PT([\d.]+)S',n.get('dur') or '');q[k]=float(m.group(1))*1000 if m else 500;s.dem('hiệu ứng Fade '+('vào' if k=='entr' else 'ra'))
        return q
    def bangmau(s,*rs):
        s.sch=dict(s.goc)
        for r in rs:
            if r is None:continue
            for e in r.findall('clrLst/*'):
                c=e.find('.//srgbClr')
                if c is not None:s.sch[e.tag]=c.get('val')
    def trang(s,x,ox,oy):
        """{tên trạng thái: html}. Trạng thái không ghi chữ thì dùng chữ của Normal; hình chính của trạng thái co theo cỡ vật ngoài, đúng cách file thật ghi."""
        S={q.get('name'):q for q in x.findall('stateLst/state')};o={};lc=x.find('loc');w,h=abs(float(lc.get('r'))-float(lc.get('l'))),abs(float(lc.get('b'))-float(lc.get('t')));n=S.get('Normal');goc=None
        if n is not None and n.find('shapeLst') is not None:goc=next((q for q in n.find('shapeLst') if isinstance(q.tag,str) and q.get('g')==n.get('defG')),None)
        for ten,q in S.items():
            if q.find('shapeLst') is None:continue
            H='';snd=None
            for y,_ in s.order(q.find('shapeLst')):
                if y.tag=='sound':
                    if y.get('assetG') and s.media.get(y.get('assetG')):snd=s.url(y.get('assetG'))
                    continue
                if y.get('g')==q.get('defG'):
                    y=copy.deepcopy(y);l=y.find('loc');cu=(abs(float(l.get('r'))-float(l.get('l'))),abs(float(l.get('b'))-float(l.get('t'))))
                    if y.tag not in('pic','svgimage') or cu==(0,0) or ten!='Normal' and goc is not None:
                        x0,y0=min(float(l.get('l')),float(l.get('r'))),min(float(l.get('t')),float(l.get('b')))
                        if y.tag not in('pic','svgimage'):
                            for k,v in zip('ltrb',(x0,y0,x0+w,y0+h)):l.set(k,str(v))
                    if y.find('text') is None:
                        g_=goc.find('text') if goc is not None and goc.find('text') is not None else x.find('text')
                        if g_ is not None and y.tag not in('pic','svgimage'):y.append(copy.deepcopy(g_))
                H+=s.shp(y,ox,oy,True)
            o[ten]=dict(h=H,**({'snd':snd} if snd else {}))
        return o
    def lop_vat(s,i,r,q,O,sounds,Y=None):
        """đọc mọi vật của một slide, layout hoặc lớp vào O và sounds; trả về lúc kết thúc"""
        end=0
        for x,cha in s.order(q.find('shapeLst')):
            if x.tag=='ph' and q is Y:s.dem('chữ gợi ý của layout: bỏ qua, khi chạy không hiện');continue
            if x.tag=='sound' and x.get('g') in s.nhac:continue
            a,d,ue=s.tg(x) if q is not Y else (0,0,True);f=s.fx(x)
            if q is not Y:end=max(end,a+d)
            for g in cha:
                ga,gd,gu=s.tg(g);a=max(a,ga) if q is not Y else 0;gf=g.find('animEffect/entr/fade')
                if gf is not None and 'entr' not in f:m=re.fullmatch(r'PT([\d.]+)S',gf.get('dur'));f['entr']=float(m.group(1))*1000
            T=[s.trig(t,i) for t in x.findall('trigLst/trig')];T=[t for t in T if t]
            if x.tag=='sound':
                s.dem('âm thanh');z=dict(u=s.url(x.get('assetG')),s=a,d=d,**s.am_luong(x));c=x.find('sndProps');c=s.phu_de(c.get('ccG') if c is not None else None,x.get('assetG'))
                if c:z['cc']=c
                sounds.append(z);continue
            if x.tag=='group':continue
            for g in cha:T+=[q_ for q_ in (s.trig(t,i) for t in g.findall('trigLst/trig')) if q_]
            if x.tag=='dragDropIntr':
                k=x.find('dragDrop')
                if k.get('revealDrag')=='true' or k.get('snapLoc') not in('cntr','free'):s.dem(f'kéo thả kiểu {k.get("snapLoc")}',False)
                s.keo.append(dict(the=[s.ma(c.get('shpG')) for c in x.findall('choices/*')],dich=[s.ma(g) for g in dict.fromkeys(c.get('matchShpG') for c in x.findall('choices/*')) if g and g!=ZERO],giua=k.get('snapLoc')=='cntr',mot=k.get('onlyOne')=='true',ve=k.get('returnStart')=='true'));s.dem('bài kéo thả');continue
            if x.tag=='textEntry':
                h=s.o_nhap(x)
                if h:O.append(dict(id=s.ma(x.get('g')),h=h[0],s=round(a),nhap=h[1],**({} if ue else {'e':round(a+d)}),**({'f':round(f['entr'])} if 'entr' in f else {})));s.dem('ô nhập chữ')
                continue
            if x.tag=='video':s.dem('đối tượng chưa hỗ trợ: video',False);continue
            base=s.shp(x);lc=x.find('loc');ox,oy=min(float(lc.get('l')),float(lc.get('r'))),min(float(lc.get('t')),float(lc.get('b')))
            ini=x.get('initState') or '';S=s.trang(x,ox,oy)
            if S.get(ini or 'Normal',{}).get('h'):base=S[ini or 'Normal']['h']
            if not base and not S:continue
            o=dict(id=s.ma(x.get('g')),h=base,s=round(a))
            if not ue:o['e']=round(a+d)
            if 'entr' in f:o['f']=round(f['entr'])
            if 'exit' in f:o['x']=round(f['exit'])
            if T:o['t']=T
            if S:o['st']=S
            if re.fullmatch(r'(O|The|Nhom|Dong|Đúng|Sai) \d+',x.get('name') or ''):o['ten']=x.get('name')
            if x.get('name') in('Khoa dap an','Khoa bai lam'):o['chan']=1;s.dem('tấm khoá đáp án khi đang đọc đề')
            if ini and ini!='Normal':o['ini']=ini
            if cha:o['nhom']=[[s.ma(g.get('g')),g.get('initState') or 'Normal'] for g in cha]
            O.append(o)
        return end
    def o_nhap(s,x):
        """ô gõ chữ: (html, tên biến). Giá trị ghi vào biến khi rời ô, như trigger OnLostFocus của Storyline"""
        lc=x.find('loc');v=s.bien.get(x.get('createVarG'));f=x.find('bG/defaultFont')
        if v is None:s.dem('ô nhập chữ không gắn với biến nào',False);return None
        l,t,r,b=[float(lc.get(k)) for k in 'ltrb'];ten=f.get('name') if f is not None else 'Arial';pt=float(f.get('sz'))/K if f is not None else 20;s.fonts.add((ten,400,'normal'))
        return f'<input class="s" autocomplete="off" spellcheck="false" aria-label="Ô điền" style="left:{l:.1f}px;top:{t:.1f}px;width:{r-l:.1f}px;height:{b-t:.1f}px;font:{pt*PXPT:.1f}px \'{ten}\',\'Arial du phong\',Arial;text-align:center">',v[0]
    def phu_de(s,g,am):
        """phụ đề VTT gắn với âm thanh: [[bắt đầu ms, kết thúc ms, câu]]"""
        n=s.media.get(g or '') or s.media.get(s.cc.get(am,''))
        if not n:return None
        o=[];ms=lambda x:round(sum(float(v)*60**k for k,v in enumerate(reversed(x.replace(',','.').split(':'))))*1000)
        for a,b,c in re.findall(r'((?:\d+:)?\d+:\d+[.,]\d+)\s*-->\s*((?:\d+:)?\d+:\d+[.,]\d+)[^\n]*\n(.*?)(?:\n\s*\n|$)',s.z.read(n).decode('utf-8-sig','replace').replace('\r','')+'\n\n',re.S):o.append([ms(a),ms(b),' '.join(re.sub(r'<[^>]+>','',c).split())])
        if o:s.dem('phụ đề')
        return o or None
    def am_luong(s,x):
        """Storyline ghi 0..100, mặc định 50. Trình duyệt không phát to hơn bản ghi nên chỉ giảm."""
        p=x.find('sndProps');v=0 if p is not None and p.get('mute')=='true' else float(p.get('volume') or 50) if p is not None else 50
        return dict(v=round(v/50,3)) if v<50 else {}
    def slide(s,i,r):
        A={t.find('data/audio').get('playG') for t in r.findall('trigLst/trig') if t.find('data').get('action')=='playMedia' and t.find('data').get('event')=='OnStart' and t.find('data').get('enabled')!='false' and t.find('data/audio') is not None and not t.findall('condLst/trigCond')}
        N=[x for x in r.find('shapeLst') if x.tag=='sound' and x.get('g') in A and x.find('sndProps') is not None and x.find('sndProps').get('advMode')=='user'][:1];s.nhac={x.get('g') for x in N}
        s.bangmau(s.lay.get(r.get('layoutG')),r);s.keo=[]
        O=[];sounds=[];end=0;Y=s.lay.get(r.get('layoutG'));nen=''
        for q in(r,Y):
            if q is None or nen:continue
            a=q.find('bg/picFill');c=s.col(q.find('bg/solidFill'))
            if a is not None and a.get('assetG') not in(None,ZERO):nen=f'url({s.url(a.get("assetG"))}) center/100% 100%'
            elif c:nen=c
        if Y is None:s.dem('slide không tìm thấy layout',False)
        for q in(Y,r):
            if q is not None:end=max(end,s.lop_vat(i,r,q,O,sounds,Y))
        LP=[]
        for l in r.findall('sldLayerLst/sldLayer'):
            if l.find('shapeLst') is None:continue
            s.dem('lớp (layer)');lo,ls_=[],[];e=s.lop_vat(i,r,l,lo,ls_);T=[s.trig(t,i) for t in l.findall('trigLst/trig')];b=s.col(l.find('bg/solidFill')) if l.find('bg/solidFill') is not None else None
            LP.append(dict(id=s.ma(l.get('g')),n=l.get('name'),o=lo,snd=ls_,dur=round(max(e,float(l.find('tmProps').get('min') or 0),250)),modal=l.get('modal')=='true',mot=l.get('stop')=='true',tat=l.get('hideEnd')=='true',dung=l.get('pause')=='true',moi=l.get('resetMode')!='n',t=[t for t in T if t],**({'nen':b} if b else {})))
        tr=r.find('trans')
        if tr is not None and [c for c in tr if c.tag!='none']:s.dem('hiệu ứng chuyển slide',False)
        T=[s.trig(t,i) for t in r.findall('trigLst/trig')];T=[t for t in T if t];nv=r.find('navData');nv={} if nv is None else nv
        g={k:next((t['to'] for t in T if t['a']=='jumpToSlide' and (t.get('nav')==v or t['ev']==w)),None) for k,v,w in(('prev','Previous','OnPreviousButtonClick'),('next','Next','OnNextButtonClick'))}
        S=dict(n=r.get('name'),nen=nen or '#fff',o=O,snd=sounds,dur=round(max(end,1000)),prev=g['prev'] if nv.get('prev')=='true' else None,next=g['next'] if nv.get('next')=='true' else None,menu=nv.get('menu')=='true',seek=nv.get('seek')=='true',t=[t for t in T if t['ev'] in('OnStart','OnEnd','OnTimelineEvent','OnStateChange') and t.get('nav') not in('Previous','Next')])
        if LP:S['lop']=LP
        if s.keo:S['keo']=s.keo
        if r.get('resetMode')=='n':S['giu']=1                  # quay lại slide thì giữ nguyên trạng thái đã làm
        for x in N:S['nhac']=dict(u=s.url(x.get('assetG')),lap=any(t.find('data').get('action')=='playMedia' and t.find('data').get('event')=='OnMediaComplete' for t in x.findall('trigLst/trig')) or x.find('sndProps').get('loop')=='true',**s.am_luong(x));s.dem('nhạc nền')
        return S
    def toc(s,L):
        o=[]
        for e in L.findall('entryLst/*'):
            i=s.idx.get(e.get('refG'));k=s.toc(e)
            if i is None:o+=k
            elif s.slides[i].get('hideToc')!='true':o.append(dict(i=i,k=k))
        return o
    def player(s):
        t=s.z.read('story/playerProps.xml').decode('utf-8-sig')
        g=lambda p,d='':(html.unescape(html.unescape(m.group(1))) if (m:=re.search(p,t)) else d)
        c=re.search(r'<color name="btn_icon_color">\s*(?:<colors>)?.*?rgb="0x([0-9A-Fa-f]{6})"',t,re.S)
        return dict(ten=g(r'name="title_text" value="([^"]*)"'),tiep=g(r'<string id="next"[^>]*>([^<]*)','Next'),lui=g(r'<string id="prev"[^>]*>([^<]*)','Prev'),muc=g(r'<string id="outline"[^>]*>([^<]*)','Mục lục') or 'Mục lục',mau='#'+(c.group(1) if c else '558ED5'),menu='name="outline" index="1"' in t or bool(re.search(r'name="outline"[^>]*value="true"',t)),seek=g(r'name="seekbar"[^>]*value="(\w+)"','true')=='true')
    def _dk(s,q):
        if isinstance(q,dict):
            for k,v in q.items():
                if k=='neu':yield from (c for c in v if c[0]=='v')
                else:yield from s._dk(v)
        elif isinstance(q,list):
            for v in q:yield from s._dk(v)
    def dung(s):
        D=dict(player=s.player(),slides=[s.slide(i,r) for i,r in enumerate(s.slides)],toc=s.toc(s.st.find('toc')))
        dung_=set(re.findall(r'"bien": "([^"]*)"',json.dumps(D,ensure_ascii=False)))|{c[1] for q in D['slides'] for c in s._dk(q)};q=json.dumps(D,ensure_ascii=False);dung_|=set(re.findall(r'"nhap": "([^"]*)"',q))|{v[0] for v in s.bien.values() if v[0] and f'%{v[0]}%' in q}
        D['bien']={n:(v or '').lower()=='true' if t_=='bool' else float(v or 0) if t_ in('num','number','double','int') else v or '' for n,t_,v in s.bien.values() if n in dung_}
        D['nguon']=dict(file=s.ten,sha256=s.sha,so_slide=len(s.slides))
        css=''
        s.fonts|={('Mulish',400,'normal'),('Mulish',700,'normal')}
        if any(b=='Arial' for b,_,_ in s.fonts):
            for w,i,d in((400,'normal','Regular'),(700,'normal','Bold'),(400,'italic','Italic'),(700,'italic','BoldItalic')):
                p=[os.path.join(q,f'LiberationSans-{d}.ttf') for q in FDIR+['/usr/share/fonts/truetype/liberation'] if os.path.exists(os.path.join(q,f'LiberationSans-{d}.ttf'))]
                if p:s.out[f'font/DuPhong-{d}.ttf']=open(p[0],'rb').read();css+=f"@font-face{{font-family:'Arial du phong';font-weight:{w};font-style:{i};src:url(font/DuPhong-{d}.ttf)}}\n"
        for b,w,i in sorted(s.fonts):
            f=FONTS.get(b,{}).get((w,i)) or FONTS.get(b,{}).get((w,'normal'))
            p=next((os.path.join(d,f) for d in FDIR if f and os.path.exists(os.path.join(d,f))),None)
            if p:s.out['font/'+f]=open(p,'rb').read();css+=f"@font-face{{font-family:'{b}';font-weight:{w};font-style:{i};src:url(font/{f})}}\n"
            elif b=='Cambria Math':              # font của Microsoft không được kèm, thay bằng CongThuc (cùng bề rộng) và Liberation Serif
                d_='Bold' if w>=700 else 'Regular'
                for ten_,f in(('Cong thuc',f'CongThuc-{d_}.ttf'),('Cong thuc 2',f'LiberationSerif-{d_}.ttf')):
                    p=next((os.path.join(d,f) for d in FDIR if os.path.exists(os.path.join(d,f))),None)
                    if p:s.out['font/'+f]=open(p,'rb').read();q=f"@font-face{{font-family:'{ten_}';font-weight:{w};src:url(font/{f})}}\n";css+=q if q not in css else ''
            elif b not in('Arial',):s.dem(f'font {b} {w} {i}: gói không kèm, dùng font của máy',False)
        ten=D['player']['ten'] or s.ten
        s.out['index.html']=open(HERE+'/khung_xem.html',encoding='utf-8').read().replace('/*FONT*/',css).replace('{{TEN}}',html.escape(ten)).encode()
        s.out['bai.js']=('window.BAI='+json.dumps(D,ensure_ascii=False,sort_keys=True).replace('</','<\\/')+';').encode()
        L=[f'NGUỒN: {s.ten}',f'SHA-256: {s.sha}',f'Số slide: {len(s.slides)}','','Gói này do công cụ xuat_scorm.py đọc trực tiếp từ file .story nói trên. Đây KHÔNG phải gói do Articulate Storyline publish.','Gói chạy được không chứng minh file .story chạy đúng trong Storyline, vẫn cần mở thử.','','ĐÃ CHUYỂN:']+[f'  {v:4d}  {k}' for k,v in sorted(s.tk.items())]+['','CHƯA CHUYỂN HOẶC CHUYỂN CHƯA ĐÚNG:']+([f'  {v:4d}  {k}' for k,v in sorted(s.cb.items())] or ['  (không có)'])
        s.bc='\n'.join(L)+'\n';s.out['bao_cao_chuyen_doi.txt']=s.bc.encode('utf-8-sig')
        fs=''.join(f'<file href="{html.escape(n)}"/>' for n in sorted(s.out))
        id_='GOP-'+s.sha[:12]
        s.out['imsmanifest.xml']=f'''<?xml version="1.0" encoding="UTF-8"?>
<manifest identifier="{id_}" version="1.0" xmlns="http://www.imsproject.org/xsd/imscp_rootv1p1p2" xmlns:adlcp="http://www.adlnet.org/xsd/adlcp_rootv1p2"><metadata><schema>ADL SCORM</schema><schemaversion>1.2</schemaversion></metadata><organizations default="O1"><organization identifier="O1"><title>{html.escape(ten)}</title><item identifier="I1" identifierref="R1"><title>{html.escape(ten)}</title></item></organization></organizations><resources><resource identifier="R1" type="webcontent" adlcp:scormtype="sco" href="index.html">{fs}</resource></resources></manifest>'''.encode()
        return s.out
def ghi(out,p):
    with zipfile.ZipFile(p,'w') as z:
        for n in ['imsmanifest.xml']+sorted(k for k in out if k!='imsmanifest.xml'):
            i=zipfile.ZipInfo(n,(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_STORED if n.endswith(('.png','.jpg','.gif','.mp3')) else zipfile.ZIP_DEFLATED;i.external_attr=0o644<<16;z.writestr(i,out[n])
if __name__=='__main__':
    if sys.argv[1]=='--doi-chieu':
        s=Story(sys.argv[2]);o=s.dung();z=zipfile.ZipFile(sys.argv[3]);N=set(z.namelist())
        lech=[n for n in sorted(N|set(o)) if n not in N or n not in o or z.read(n)!=o[n]]
        print('SHA-256 của .story:',s.sha);print('KHỚP: mọi file trong gói đều dựng lại được từ đúng file .story này.' if not lech else 'LỆCH ở: '+', '.join(lech[:20]));sys.exit(bool(lech))
    s=Story(sys.argv[1]);ghi(s.dung(),sys.argv[2]);print(s.bc)
