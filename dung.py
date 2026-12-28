"""Bộ dựng .story dùng chung cho mọi môn. Mỗi bài là một file bai/<mã>.py gọi class Bai.
Nguyên tắc: số slide trong bài phải bằng số slide của PPTX, nếu lệch thì dừng."""
import atexit,sys,os,glob,shutil,zipfile,json,io,base64,tempfile,datetime,hashlib,copy,re,uuid
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from lib import *
import lib
from PIL import Image
KH={os.path.basename(f)[:-4]:etree.parse(f).getroot() for f in glob.glob(HERE+'/khuon/*.xml')}
RNS='http://schemas.openxmlformats.org/package/2006/relationships'
Z0='00000000-0000-0000-0000-000000000000'
MON=json.load(open(HERE+'/mon/mon.json',encoding='utf-8'))
def tam():
    """thư mục tạm, tự xoá khi chạy xong hoặc khi dừng vì lỗi"""
    d=tempfile.mkdtemp(prefix='pptx_to_story_');atexit.register(shutil.rmtree,d,True);return d
def tim_mon(mon,ma=''):
    """'DL10' dùng luôn; 'DL' thì lấy lớp trong mã bài (DL10B07 -> DL10); chỉ có một lớp thì lấy lớp đó. Không có thì trả về None."""
    mon=(mon or '').upper();m=re.match(r'([A-Z]{2})(\d{1,2})',ma.upper())
    if mon in MON and (mon[2:] or MON[mon].get('vo')):return mon
    if m and m[1]==mon[:2] and mon==m[1] and m[1]+m[2] in MON:return m[1]+m[2]
    return mon if mon in MON else None
def noi(p):
    f=lambda t:re.sub(r' ([^ ]+)$','\u00a0\\1',t)
    return (p[0],f(p[1])) if isinstance(p,tuple) else f(p)
import cong_thuc,kieu_mon
parse=lambda p:etree.parse(p,etree.XMLParser(huge_tree=True)).getroot()
class Slide:
    def __init__(s,B,r,n,jpg,ten,cap,loai):
        s.B=B;s.M=B.M;s.r=r;s.n=n;s.jpg=jpg;s.ten=ten;s.cap=cap;s.loai=loai;s.L=r.find('shapeLst');s.old=list(s.L)
        for x in s.old:s.L.remove(x)
        s.z=0;s.tl=[];s.warn=[];s.khoi=[];s.lops=[];s.giong=None;s.khoa=[];s.nhac=None;s.giu_bai=False;s.kem={};s.den=None;s.co_den=False;s.vo=loai;s.mui_ten=False
    def giu(s,f):
        for x in s.old:
            if x.tag!='sound' and f(x):s.L.append(x);s.z=max(s.z,int(x.get('zOrder'))+1);s.tl.append((x,0));anim(x,False)
    def giu_nhac(s,to=12):
        """giữ nhạc nền của template ở bìa: âm thanh được một trigger OnStart của slide bật, hết thì tự phát lại. to: âm lượng 0..100 (giọng đọc là 50)"""
        T=[t for t in s.r.findall('trigLst/trig') if t.find('data').get('action')=='playMedia' and t.find('data').get('event')=='OnStart'];G={t.find('data/audio').get('playG'):t for t in T if t.find('data/audio') is not None}
        x=next((x for x in s.old if x.tag=='sound' and x.get('g') in G),None)
        if x is None:return
        x.find('sndProps').set('volume',str(to));x.set('zOrder',str(s.z));s.z+=1;s.L.append(x);s.nhac=(x,G[x.get('g')])
    # ---- phần tử
    def tb(s,l,t,w,paras,h=None,va='t',font=None,pt=None,mau='dk1,00',b=False,i=False,align='Left',ls=20,ul0=False,nho=False):
        """hộp chữ. **đậm**, _chỉ số dưới_, ^chỉ số trên^; ('*',chữ) là gạch đầu dòng. h có thì kiểm tràn."""
        P=paras if isinstance(paras,list) else [paras]
        if cong_thuc.co(P):
            th,ve,bao=cong_thuc.dan(s,P,w,font or s.M['than'][0],pt or s.M['than'][1],mau=mau,b=b,i=i,align=align,ls=ls);s.warn+=bao
            if h is not None:
                if th>h+.5:s.warn.append(('TRÀN %.0f > %.0f'%(th,h),str(P)[:70]))
                t+=(h-th)/2 if va=='m' else h-th if va=='b' else 0
            O=ve(l,t);s.kem[O[0].get('g')]=O[1:];return O[0]        # các mảnh còn lại đi kèm mảnh đầu khi gắn vào slide
        e=reid(copy.deepcopy(KH['textBox']));k=dict(fam=font or s.M['than'][0],pt=pt or s.M['than'][1],color=mau,b=b,i=i,align=align,ls=ls,ul0=ul0,gian=-0.4 if (font or '')=='League Spartan' else 0)
        d=doc(P,**k);th,L=layout(d,w)
        P0=P;P=[noi(p) if len(q)>1 and len(q[-1][0].split())==1 else p for p,q in zip(P,L)];m=len(lib.RONG);L2=layout(doc(P,**k),w)[1]
        P=[p0 if len(q)>1 and len(q)>len(q0) or len(q)>2 and len(q[-2][0].split())==1 else p for p,p0,q,q0 in zip(P,P0,L2,L)]
        if len(lib.RONG)>m:P=P0;del lib.RONG[m:]                                              # ghép hai từ cuối mà rộng hơn khung thì thôi
        d=doc(P,**k);th,L=layout(d,w)
        for q,p,p0 in zip(L,P,P0):
            if p is not p0 and len(q)>1 and len(q[-1][0].replace('\u00a0',' ').split())==1:s.warn.append(('rớt một từ',q[-1][0]))
        if h is not None:
            if th>h+.5:s.warn.append(('TRÀN %.0f > %.0f'%(th,h),str(P)[:70]))
            t+=(h-th)/2 if va=='m' else h-th if va=='b' else 0
        for q in L:
            for ln in q:
                pass
        setloc(e,l,t,l+w,t+th+1);settext(e,d);q=e.find('bounds');q.set('r',fmt(w));q.set('b',fmt(th+1));e.set('name','Text');return e
    def net_ke(s,l,t,r,b,mau):
        e=reid(copy.deepcopy(KH['rect']));fill(e,s._mau(mau));setloc(e,l,t,r,b);e.set('name','Net');return e
    def net_cheo(s,l,t,r,b,day,mau,mui=False):
        """nét kẻ từ (l,t) tới (r,b), dùng cho dấu căn, dấu góc, mũi tên vectơ"""
        e=reid(copy.deepcopy(KH['mui_ten_net' if mui else 'net']));line(e,s._mau(mau),round(day,2));setloc(e,l,t,r,b);e.set('name','Net');return e
    def _mau(s,mau):return RGB(mau[1:]) if mau.startswith('#') else SCH(mau.split(',')[0])
    KH=property(lambda s:KH)
    LE=property(lambda s:74 if s.mui_ten else 60)            # lề trái, phải của nội dung; template có mũi tên ở mép (Lí, Toán 4, 5) thì chừa thêm cho khỏi chạm
    def _kem(s,it):return [y for x in it for y in [x,*s.kem.pop(x.get('g'),[])]]
    def cao(s,paras,w,**k):
        P=paras if isinstance(paras,list) else [paras]
        if cong_thuc.co(P):return cong_thuc.dan(s,P,w,k.get('font') or s.M['than'][0],k.get('pt') or s.M['than'][1],b=k.get('b',False),i=k.get('i',False),ls=k.get('ls',20))[0]
        q=Slide.tb(s,0,0,w,paras,**k);return float(q.find('loc').get('b'))-1
    def the(s,l,t,r,b,nen=None,vien=None,net=1,bo=14,bong=True,mo=None):
        """khung bo góc. bo: bán kính px; mo: độ đục nền 0..100; bong: bóng đổ nhẹ kiểu template"""
        nen=nen or s.M.get('the','FFFFFF');e=reid(copy.deepcopy(KH['roundRect']));fill(e,RGB(nen) if mo is None else f'<srgbClr val="{nen}"/><alpha val="{mo*1000}"/>');line(e,RGB(vien) if vien else None,net);setloc(e,l,t,r,b);c=e.find('rndC');v=min(.5,bo/min(r-l,b-t))
        if c is None:c=etree.Element('rndC');e.find('bG').addnext(c)
        for k in('rTL','rTR','rBL','rBR'):c.set(k,'%.6f'%v)
        c.set('usePc','true');q=e.find('bG/shdw')
        if bong:q.getparent().replace(q,etree.fromstring(f'<shdw sz="100" blur="5" angle="45" dist="4"><preset val="none" mode="offBr"/><clr><srgbClr val="{s.M.get("bong","6FA79B")}"/><alpha val="40000"/></clr></shdw>'))
        e.set('name','Card');return e
    def nhan(s,l,t,chu,h=42,nen=None,mau='lt1,00',w=None):
        """nhãn tiêu đề con (font đầu mục), thường nằm đè mép trên của khung; trả về [khung, chữ]"""
        f,pt=s.M['dau'];q=s.tb(0,0,900,chu,font=f,pt=pt,b=True);tw=layout(q.find('text').text,2000)[1][0][0][1];w=w or tw+44
        return [s.the(l,t,l+w,t+h,nen or s.M['nhan'],bo=h/2,bong=False),s.tb(l,t,w,chu,h=h,va='m',font=f,pt=pt,b=True,mau=mau,align='Center')]
    def thanh(s,l,t,r,b,nen):
        e=reid(copy.deepcopy(KH['rect']));fill(e,RGB(nen));setloc(e,l,t,r,b);e.set('name','Line');return e
    def anh(s,ten,l,t,w,h,cat=None,alt=''):
        m=s.B.anh(ten,cat);a=m['w']/m['h'];w0,h0=w,h
        if w/h>a:w=h*a
        else:h=w/a
        if m['dv'] and w<.93*m['dv']:s.warn.append(('CHỮ TRONG HÌNH NHỎ HƠN CỠ CHÚ THÍCH',f'{ten} vẽ rộng {m["dv"]:.0f}px, lên slide chỉ còn {w:.0f}px. Giảm "rong" và "cao" trong hinh_ve còn khoảng {max(30,int(w/m["dv"]*85)):d}%, hoặc cho hình nhiều chỗ hơn bằng "hang"'))
        o_=[l,t,l+w0,t+h0];l+=(w0-w)/2;t+=(h0-h)/2;e=reid(copy.deepcopy(KH['pic']));s.B.o_anh[e.get('g').lower()]=dict(ten=os.path.basename(ten),o=o_,h=[l,t,l+w,t+h],as_=m['g']);e.set('assetG',m['g']);setloc(e,l,t,l+w,t+h);e.set('name',ten);e.find('altTextGenerationData').set('originalText',alt)
        s.B.dung_anh.append((s,ten,alt))
        if m['nhan']:s.kem[e.get('g')]=s._chu_hinh(m['nhan'],l,t,w);s.B.o_anh[e.get('g').lower()]['chu']=[x.get('g').lower() for x in s.kem[e.get('g')]]
        return e
    def _chu_hinh(s,N,l,t,w):
        """chữ của hình vẽ bằng code: hộp chữ thật đặt đè lên ảnh nét, đúng font môn và font công thức, giữ đúng cỡ chú thích khi hình được phóng to"""
        k=w/N['rong'];o=[]
        for q in N['chu']:
            kt=1 if k>=.93 and abs(q['co']-N['co'])<.1 and not q['vec'] else k;px=q['co']*kt;pt=px/PX;f=q['chu'][0][1];c=cong_thuc.chu(f,q['chu'][0][2]);wc=max(q['w']*kt,sum(cong_thuc.chu(f_,d_).rong(c_,pt*(1 if m_==0 else SUB)) for c_,f_,d_,n_,m_ in q['chu']) if (f=='Cambria Math') else 0);x=l+(q['l']+{'trai':0,'giua':.5,'phai':1}[q['canh']]*q['w'])*k-{'trai':0,'giua':.5,'phai':1}[q['canh']]*wc
            cy=t+(q['yb']+(q['y']-q['yb'])*kt/k)*k-c.tam*px;h=c.cao*px/2
            e=cong_thuc._hop(s,x-4,cy-h,x+wc+4,cy+h,[(c_,f_,pt,d_,n_,{0:'Normal',-1:'Subscript',1:'Superscript'}[m_],False) for c_,f_,d_,n_,m_ in q['chu']],q['mau']);e.set('name','Chu hinh');o.append(e)
        return o
    def chu(s,l,t,w,x,h=None,va='t',align='Center',ls=20):return s.tb(l,t,w,x,h=h,va=va,font=s.M['chu'][0],pt=s.M['chu'][1],i=True,align=align,ls=ls)
    def ng(s,l,t,w,x,align='Right'):return s.tb(l,t,w,'Nguồn: '+x,font=s.M['chu'][0],pt=8,i=True,align=align)
    def bang(s,l,t,cot,hang,data,dau='A3CFF5',dau_chu=None,cot0=None,noibat=None,pad=4,ls=20,canh=None,va='Middle',vien=None,padx=10,dam0=True,va0='Middle',chua=()):
        # chua: số px chừa trống ở đáy ô cột đầu của từng hàng (kể cả hàng đầu), để đặt ảnh dưới chữ
        e=reid(copy.deepcopy(KH['table']));tb=e.find('table');C=tb.find('columns');R=tb.find('rows');c0=copy.deepcopy(C[0]);row0=copy.deepcopy(R[0]);cell0=copy.deepcopy(R[0].find('cells')[0])
        for q in(C,R):
            for x in list(q):q.remove(x)
        for w in cot:c=reid(copy.deepcopy(c0));c.set('width',fmt(w));C.append(c)
        for i,(h,dr) in enumerate(zip(hang,data)):
            ro=copy.deepcopy(row0);ce=ro.find('cells')
            for x in list(ce):ce.remove(x)
            ro.set('height',fmt(h))
            for j,v in enumerate(dr):
                c=copy.deepcopy(cell0);head=i==0;P=v if isinstance(v,list) else [v]
                ca=(canh[j] if canh and not head else None) or ('Left' if j==0 and not head and not cot0 else 'Center')
                k=dict(fam=s.M['than'][0],pt=s.M['than'][1],b=head or(j==0 and dam0),align=ca,nl='\r\n',ls=ls,color=(dau_chu or 'dk1,00') if head else 'dk1,00')
                d=doc(P,**k);th,L=layout(d,cot[j]-2*padx)
                P2=[noi(p) if len(q)>1 and len(q[-1][0].split())==1 else p for p,q in zip(P,L)];m0=len(lib.RONG);d2=doc(P2,**k);r2=layout(d2,cot[j]-2*padx)
                if len(lib.RONG)>m0:del lib.RONG[m0:]
                else:d,(th,L)=d2,r2
                c.set('text',d)
                duoi=chua[i] if j==0 and i<len(chua) else 0
                if th+2*pad+duoi>h+.5:s.warn.append(('Ô BẢNG TRÀN %.0f > %.0f'%(th+2*pad+duoi,h),str(v)[:60]))
                f=dau if head else (cot0 or 'D1E7FA') if j==0 else 'FFFFFF'
                if noibat and j==noibat[0]:f=noibat[1] if head else noibat[2]
                q=c.find('style/background/fillColor')
                for x in list(q):q.remove(x)
                q.append(etree.fromstring(f'<srgbClr val="{f}"/>'));c.find('style').set('verticalAlign','Middle' if head else va0 if j==0 and cot0 else va)
                for bn in('bottomBorder','leftBorder','rightBorder','topBorder'):
                    q=c.find('style/'+bn+'/themeColor')
                    for x in list(q):q.remove(x)
                    q.append(etree.fromstring(f'<srgbClr val="{vien or s.M["vien"]}"/>'))
                m=c.find('style/margins')
                for a,z in zip('ltrb',(padx,pad,padx,pad+duoi)):m.set(a,str(z))
                ce.append(c)
            R.append(reid(ro))
        fill(e,RGB('FFFFFF'));setloc(e,l,t,l+sum(cot),t+sum(hang));e.set('name','Table');return e
    # ---- gắn vào slide, giây bắt đầu
    def nhom(s,giay,*it,mo=True,moc=None):
        it=s._kem(it);E=[{k:float(x.find('loc').get(k)) for k in 'ltrb'} for x in it];g=reid(copy.deepcopy(KH['group']))
        setloc(g,min(min(q['l'],q['r']) for q in E),min(min(q['t'],q['b']) for q in E),max(max(q['l'],q['r']) for q in E),max(max(q['t'],q['b']) for q in E));cl=g.find('childLst')
        for x in list(cl):cl.remove(x)
        s.khoi.append(dict(ms=giay*1000,vat=[g,*it],moc=moc));g.set('zOrder',str(s.z));s.z+=1;anim(g,mo);s.L.append(g);s.tl.append((g,giay*1000))
        for i,x in enumerate(it):
            x.set('parentG',g.get('g'));x.set('zOrder',str(i));anim(x,False);etree.SubElement(cl,'g').text=x.get('g');s.L.append(x);s.tl.append((x,giay*1000))
        return g
    def mot(s,giay,x,mo=True,moc=None):
        if s.kem.get(x.get('g')):return s.nhom(giay,x,mo=mo,moc=moc)
        s.khoi.append(dict(ms=giay*1000,vat=[x],moc=moc));x.attrib.pop('parentG',None);x.set('zOrder',str(s.z));s.z+=1;anim(x,mo);s.L.append(x);s.tl.append((x,giay*1000));return x
    def tieude(s,chu,phu=None,so=None,t=30):
        """tiêu đề slide (font đầu mục, in hoa; môn khai hoa_so false thì mục "1." giữ kiểu chữ của PPT) và dòng đề mục con đậm; trả về toạ độ y dưới cùng"""
        if s.vo=='tongket' and (kieu_mon.M(s).get('tong_ket')=='san'):return 128          # tiêu đề có sẵn trong nền của template
        it,b,x=kieu_mon.dau_muc(s,chu,so,t);s.nhom(0,*it,mo=False) if len(it)>1 else s.mot(0,it[0],False)
        if phu:q=s.mot(0,s.tb(x,b+6,1020-x,phu,b=True,mau=s.M['mau_phu'],align='Center' if x==60 and it[-1].find('loc').get('l')=='60' and kieu_mon.la(chu,'tổng kết') and kieu_mon.M(s).get('tong_ket')=='giua' else 'Left'),False);b=float(q.find('loc').get('b'))
        return b
    def muiten(s,l,t,r,b,nen=None):
        e=reid(copy.deepcopy(KH['muiten']));fill(e,RGB(nen or s.M['vien']));line(e,RGB(nen or s.M['vien']),1);setloc(e,l,t,r,b);e.set('name','Arrow');return e
    def bongden(s,*_):
        """nhân vật ở góc: đúng chỗ, đúng cỡ template đặt, không dời, không phóng. Slide nào không có gì chạm vào thì công cụ tự thêm (_dat_den)"""
        if s.den and not s.co_den:
            s.co_den=True;m=s.B.goc_bongden[0];e=reid(copy.deepcopy(m));e.attrib.pop('parentG',None);co={q.get('name') for q in e.iter('state')};e.set('initState',next((q for q in(('Question','Teach') if s.giu_bai else ('Teach',)) if q in co),e.get('initState')))      # slide bài tập: dáng đang hỏi, như template
            setloc(e,*s.den);e.set('name','Nhan vat');s.mot(0,e,False)
    def _dat_den(s):
        """nội dung luôn ở giữa slide; nhân vật che nội dung thì bỏ ở slide đó, không thì đặt đúng chỗ của template"""
        L,T,R,D=s.den;v=lambda x:[float(x.find('loc').get(k)) for k in 'ltrb'];co=set()
        for x in s.L:
            if x.tag in('group','sound','dragDropIntr') or x.find('loc') is None or x.get('name') in('Nhan vat','Khoa dap an','Khoa bai lam','Khoa o'):continue
            l,t,r,b=v(x)
            if r-l>1000 and b-t>580:continue                 # ảnh nền phủ kín slide
            if min(r,R)-max(l,L)>1 and min(b,D)-max(t,T)>1:co.add(s._chu(x)[:40] or 'khối '+(x.get('name') or x.tag))
        den=next((e for e in s.L if e.get('name')=='Nhan vat'),None)
        if not co:return s.bongden()
        if den is not None:s.L.remove(den);s.tl=[(e,g) for e,g in s.tl if e is not den]
        s.warn.append(('SLIDE BÀI TẬP PHẢI BỎ NHÂN VẬT vì nội dung quá chật, nên bớt chữ để giữ lại' if s.giu_bai else 'bỏ nhân vật ở slide này vì che nội dung','; '.join(sorted(co)[:3])))
    def _soat_giua(s):
        """khối nội dung phải cân quanh trục giữa slide"""
        X=[]
        for x in s.L:
            if x.tag in('group','sound','dragDropIntr') or x.find('loc') is None or x.get('name') in('Nhan vat','Khoa dap an','Khoa bai lam','Khoa o','Diem'):continue
            l,t,r,b=(float(x.find('loc').get(k)) for k in 'ltrb')
            if r-l>1000 or b<100 or r<=60 or l>=1020:continue       # nền, tiêu đề, nút và logo ở mép slide
            X.append((l,r))
        if X:
            l,r=min(q[0] for q in X),max(q[1] for q in X);lech=(l+r)/2-540
            if abs(lech)>15:s.warn.append(('NỘI DUNG LỆCH TÂM',f'lệch {abs(lech):.0f}px sang {"trái" if lech<0 else "phải"} (từ x {l:.0f} đến {r:.0f}). Đặt khối cân quanh x 540, đừng dồn sang bên để né nhân vật'))
    def sotron(s,cx,cy,x,d=46,nen=None):
        """số thứ tự trong hình tròn"""
        f,pt=s.M['dau'];return [s.the(cx-d/2,cy-d/2,cx+d/2,cy+d/2,nen or s.M['nhan'],'FFFFFF',3,bo=d/2),s.tb(cx-d/2,cy-d/2+1,d,str(x),h=d,va='m',font=f,pt=pt,b=True,mau='lt1,00',align='Center')]
    def mau(s,vo,dau,l,t,r,b):
        """chép một ảnh có sẵn trong template (vỏ slide `vo`, mã ảnh bắt đầu bằng `dau`)"""
        e=[x for x in parse(s.B.S(s.B.M['vo'][vo])).find('shapeLst') if x.tag=='pic' and x.get('assetG').startswith(dau)][0] if vo in s.B.M['vo'] else [x for x in s.B.kho[vo] if x.get('assetG').startswith(dau)][0]
        e=reid(copy.deepcopy(e));e.attrib.pop('parentG',None);setloc(e,l,t,r,b);return e
    # ---- bấm: trigger, trạng thái, lớp (layer)
    def _nhan_vat_phan_ung(s):
        """lớp phản ứng của slide luyện tập: nhân vật đổi dáng rồi về dáng cũ. Slide đã phải bỏ nhân vật thì nhân vật chỉ hiện trong lớp"""
        den=next((e for e in s.L if e.get('name')=='Nhan vat'),None)
        for y in s.lops:
            dg=getattr(y,'dang',None)
            if not dg:continue
            if den is not None and dg in{q.get('name') for q in den.iter('state')}:
                T=[s.bam(y.r,'doi',den,dg,luc='OnStart')]+([s.bam(y.r,'doi',den,den.get('initState'),luc='OnEnd')] if dg!='Teach' else [])
                for k,t in enumerate(T):y.r.find('trigLst').insert(k,t)      # đổi dáng trước, mở lớp khác sau
            elif s.den and dg!='Teach':
                e=reid(copy.deepcopy(s.B.goc_bongden[0]));e.attrib.pop('parentG',None)
                if dg in{q.get('name') for q in e.iter('state')}:e.set('initState',dg);setloc(e,*s.den);e.set('name','Nhan vat');y.mot(0,e,False)
    def nut(s,l,t,r,b,chu,nen=None,mau='lt1,00'):
        """nút bấm: khung bo tròn có chữ font đầu mục. Gắn việc bằng s.bam(nut, ...)."""
        f,pt=s.M['dau'];e=s.the(l,t,r,b,nen or s.M['nhan'],bo=(b-t)/2,bong=False);e.set('handCur','true');e.set('name','Nut')
        q=s.tb(0,0,r-l-16,chu,font=f,pt=pt,b=True,mau=mau,align='Center');settext(e,q.find('text').text);e.set('vertAlign','m');[e.find('textMargin').set(a,v) for a,v in zip('ltrb',('8','0','8','0'))];[e.find('bounds').set(a,fmt(v)) for a,v in zip('ltrb',(8,0,r-l-8,b-t))]
        if len(layout(q.find('text').text,r-l-16)[1][0])>1:s.warn.append(('CHỮ TRÊN NÚT BỊ XUỐNG DÒNG',chu))
        return e
    def bam(s,e,viec,dich=None,trang_thai=None,neu=(),noi='and',luc='OnClick',phep='ass'):
        """gắn trigger cho vật e (hoặc cho lớp). viec: hien_lop (dich là lớp), dong_lop (dich là lớp), doi (dich là vật, trang_thai là tên trạng thái).
        neu: [(vật, True/False, tên trạng thái)], nối bằng and hoặc or"""
        t=reid(copy.deepcopy(KH['trig']));d=t.find('data');t.set('copiedG',e.get('g'));d.set('event',luc)
        if viec=='hien_lop':d.set('action','showSubSlide');d.set('actSubType','spec');d.find('sldLayer').set('showG',dich.r.get('g'))
        elif viec=='dong_lop':d.set('action','hideSubSlide');d.set('actSubType','me');d.find('sldLayer').set('hideG',dich.r.get('g'))
        elif viec=='doi':d.set('action','changeShapeState');d.set('actSubType','spec');d.find('shape').set('setStateG',dich.get('g'));d.find('shape').set('setStateName',trang_thai)
        elif viec=='bien':
            d.set('action','adjustVar');o=d.find('other');o.set('varG',dich['g']);o.set('op',phep);o.set('dblVal' if dich['kieu']=='num' else 'varVal1',str(trang_thai))
        else:raise SystemExit('DỪNG: không có loại việc '+viec)
        for v,la,ten,*gt in neu:
            if v=='bien':                      # điều kiện trên biến: ('bien', bằng?, biến, giá trị)
                c=reid(copy.deepcopy(KH['dieu_kien']));c.set('andOr',noi);c.set('dataType','value');c.set('varG',ten['g']);c.set('op','eq' if la else 'noteq');c.set('floatVal1' if ten['kieu']=='num' else 'strVal1',str(gt[0]));t.find('condLst').append(c);continue
            c=reid(copy.deepcopy(KH['dieu_kien']));c.set('andOr',noi);q=c.find('shapeState');q.set('shapeG',v.get('g'));q.set('op','eq' if la else 'noteq');q.set('name',ten);t.find('condLst').append(c)
        e.find('trigLst').append(t);return t
    def tha(s,the,dich,bien,so):
        """thả thẻ vào dich thì bien = so; nhấc thẻ đó ra (rê ngang qua dich) thì bien về 0. Cặp trigger OnDrop, OnHover như file mẫu"""
        for luc,gt in(('OnHover',0),('OnDrop',so)):
            t=s.bam(the,'bien',bien,gt,neu=[('bien',True,bien,so)] if luc=='OnHover' else (),luc=luc);q=t.find('data/shape');t.find('data').set('actSubType','me')
            for k in(('dropLst','intersectLst') if luc=='OnDrop' else ('intersectLst','stopIntersectLst','hoverLst')):etree.SubElement(q.find(k),'g').text=dich.get('g')
    def keo(s,cap,vi_tri,mot):
        """khai báo bài kéo thả. cap: [(thẻ, đích)]; vi_tri: cntr hoặc free; mot: mỗi đích chỉ nhận một thẻ"""
        e=reid(copy.deepcopy(KH['keo_tha']));C=e.find('choices');c0=C[0];C.remove(c0);O=e.find('dragDrop/order');d=e.find('dragDrop');d.set('snapLoc',vi_tri);d.set('onlyOne','true' if mot else 'false')
        for a,b in cap:
            c=reid(copy.deepcopy(c0));c.set('shpG',a.get('g'));c.set('matchShpG',b.get('g') if b is not None else '00000000-0000-0000-0000-000000000000');c.set('shpMainGrpG','00000000-0000-0000-0000-000000000000');c.set('matchShpMainGrpG','00000000-0000-0000-0000-000000000000');C.append(c);etree.SubElement(O,'g').text=a.get('g')
        e.find('intrProps').set('intrG',G());s.mot(0,e,False);return e
    def trang_thai(s,e,duc=None,them={},duoi={},chu={},**kieu):
        """thêm trạng thái cho một khung có chữ. kieu: tên=(màu nền, màu viền, độ dày viền). Chữ nằm ở trạng thái Normal, trạng thái khác dùng lại chữ đó như file thật.
        them, duoi: {trạng thái: [vật đặt đè lên, đặt dưới khung]}, toạ độ tính từ góc khung; chu: {trạng thái: hộp chữ riêng}"""
        L=e.find('stateLst');goc=copy.deepcopy(e);w=float(e.find('loc').get('r'))-float(e.find('loc').get('l'));h=float(e.find('loc').get('b'))-float(e.find('loc').get('t'))
        for ten,k in [('Normal',None),*kieu.items()]:
            st=reid(copy.deepcopy(KH['state']));x=reid(copy.deepcopy(goc));x.attrib.pop('parentG',None)
            for a in('trigLst','stateLst','childLst'):
                for c in list(x.find(a)):x.find(a).remove(c)
            setloc(x,0,0,w,h);x.set('zOrder','0');x.set('editCtx','Normal');x.set('initState','');x.set('state','106503' if ten=='Normal' else '98311')
            if k:fill(x,RGB(k[0]) if duc is None else f'<srgbClr val="{k[0]}"/><alpha val="{duc*1000}"/>');line(x,RGB(k[1]),k[2])
            if ten in chu:settext(x,chu[ten].find('text').text)
            elif ten!='Normal' and x.find('text') is not None:x.remove(x.find('text'))
            st.set('name',ten);st.set('defG',x.get('g'));V=[*duoi.get(ten,[]),x,*them.get(ten,[])]
            for i,q in enumerate(V):
                if q is not x:
                    q=reid(copy.deepcopy(q));q.attrib.pop('parentG',None)
                    for a in('editCtx','initState','state'):q.set(a,x.get(a))
                q.set('zOrder',str(i));st.find('shapeLst').append(q)
            L.append(st)
        for a in('text','plain'):
            if e.find(a) is not None:e.remove(e.find(a))
        e.set('initState','Normal');e.set('handCur','true');e.set('state','107271')
    def lop(s,ten):
        """thêm một lớp (layer) cho slide; trả về đối tượng vẽ được như slide: L.nhom, L.mot, L.tb..."""
        y=Lop(s,ten);s.lops.append(y);return y
    def khoa_dap_an(s,l,t,r,b):
        """tấm gần như trong suốt phủ lên các đáp án trong lúc đang đọc đề"""
        e=s.thanh(l,t,r,b,'FFFFFF');fill(e,'<srgbClr val="FFFFFF"/><alpha val="1000"/>');e.set('name','Khoa dap an');e.attrib.pop('parentG',None);e.set('zOrder',str(s.z));s.z+=1;anim(e,False);s.L.append(e);s.khoa.append(e)
    def khoa_bai(s,l,t,r,b,neu,nguon,ten='Khoa bai lam'):
        """tấm trong suốt chặn bấm, ẩn lúc đầu; bấm vào nguon mà đúng một điều kiện (vật, trạng thái) trong neu thì hiện"""
        e=s.thanh(l,t,r,b,'FFFFFF');fill(e,'<srgbClr val="FFFFFF"/><alpha val="1000"/>');e.set('name',ten);s.trang_thai(e);e.set('initState','Hidden');e.set('handCur','false');s.bam(e,'doi',e,'Normal');s.mot(0,e,False)
        for v,tt in neu:s.bam(nguon,'doi',e,'Normal',neu=[(v,True,tt)])
        return e
    def mo_nen(s):
        """màn tối phủ kín slide, đặt dưới bảng nổi của lớp"""
        e=s.thanh(0,0,1080,608,'000000');fill(e,'<srgbClr val="000000"/><alpha val="45000"/>');e.set('name','Nen toi');return e
    def _chu(s,x):
        if x.tag=='table':return ' '.join(p for c in x.iter() if c.get('text') for p in [' '.join(q.get('Text') for q in etree.fromstring(c.get('text').replace('\r','')).iter('Span'))])
        q=x if x.find('text') is not None else x.find('stateLst//text/..')
        return ' '.join(k.get('Text') for k in etree.fromstring(q.findtext('text').replace('\r','')).iter('Span')) if q is not None and q.findtext('text') else ''
    def _khop_giong(s):
        """đổi giây hiện khai trong bài thành giây mà giọng đọc nhắc tới; thứ có mốc 0 (tiêu đề, trang trí) hiện từ đầu"""
        K={}
        for k in s.khoi:
            if k['ms']>0:K.setdefault(k['ms'],[]).append(k)
        ds=sorted(K);chu=[' '.join(x for k in K[m] for v in k['vat'] if v.tag!='group' and v.get('name')!='Chu hinh' for x in [s._chu(v)] if x) for m in ds];cum=[next((k['moc'] for k in K[m] if k['moc']),None) for m in ds];nhan=[next((k['nhan'] for k in K[m] if k.get('nhan')),None) for m in ds]
        kq=s.giong.moc(list(zip(chu,cum,nhan))) if ds else [];doi=dict(zip(ds,kq))
        s.tl=[(e,doi[st][0] if st in doi else st) for e,st in s.tl];s.bao_giong=[(doi[m][0]/1000,doi[m][1],c or '[hình không có chữ]') for m,c in zip(ds,chu)]
        if s.loai=='bia':                      # nút Bắt đầu chỉ hiện khi đọc xong lời chào
            s.tl=[(e,float(s.giong.ms) if any(t.find('data').get('action')=='jumpToSlide' for t in e.iter('trig')) else st) for e,st in s.tl]
            for e,st in s.tl:
                if st:anim(e,True)
        return max(5000,s.giong.ms+800,max(st for _,st in s.tl)+(500 if s.loai=='bia' else 1000))
    def _xong(s,i,n):
        if s.den:s._dat_den()
        s._nhan_vat_phan_ung()
        if s.loai not in('bia','lop') and s.vo not in('muctieu','noidungbai'):s._soat_giua()
        r=s.r;r.set('name',s.ten);dur=max(5000,max(st for _,st in s.tl)+2000)
        if s.giong:dur=s._khop_giong()
        for e,st in s.tl:
            c=e.find('tmCtxLst')[0]
            for k,v in dict(start=fmt(st),dur=fmt(dur-st),untilEnd='true',alwysShw='false').items():c.set(k,v)
        for e in s.khoa:                       # tấm trong suốt chặn bấm đáp án cho tới khi đọc xong đề
            het=min(s.giong.ms,dur-500) if s.giong else 0
            if not het:s.L.remove(e);continue
            c=e.find('tmCtxLst')[0]
            for k,v in dict(start='0',dur=fmt(het),untilEnd='false',alwysShw='false').items():c.set(k,v)
        r.find('tmProps').set('min',fmt(dur));nv=r.find('navData')
        if i==n-1:                              # slide cuối: không còn mũi tên sang phải
            for e in [e for e in s.L if e.get('name')=='Mui ten phai']:s.L.remove(e)
        for k in('prev','prevGesture'):nv.set(k,'false' if i==0 or s.mui_ten else 'true')
        for k in('next','nextGesture'):nv.set(k,'false' if i in(0,n-1) or s.mui_ten else 'true')
        nv.set('seek','true');nv.set('menu','true');r.set('advMode','user');r.set('hideToc','false')
        if s.lops:r.set('resetMode','n' if s.giu_bai else 'y')   # câu hỏi: quay lại thì giữ bài đã làm; bảng nổi: bắt đầu lại từ đầu
        old=r.find('trigLst')
        if old is not None:r.remove(old)
        T=etree.Element('trigLst');s.L.addnext(T)
        if 0<i<n-1 and not s.mui_ten:T.append(reid(copy.deepcopy(KH['trig_tiep'])))
        if i and not s.mui_ten:T.append(reid(copy.deepcopy(KH['trig_truoc'])))
        for t in T:t.set('copiedG',r.get('g'))
        if s.nhac:T.append(s.nhac[1])
        y=r.find('sldLayerLst')
        if y is not None:r.remove(y)
        if s.lops:
            y=etree.Element('sldLayerLst',nextIdx='0');r.find('navData').addnext(y)
            for k,q in enumerate(s.lops,1):q.r.set('id',str(k));q.dong();y.append(q.r)
        for w in s.warn:
            print(f'  slide {i+1}:',*w)
            if nang(w[0]) and not w[0].startswith('bỏ nhân vật'):s.B.phai_sua.append(f'slide {i+1}: {w[0]}: {w[1]}')
def can_sua(B):
    """chữ tràn hoặc slide chật thì không được coi là xong"""
    L=list(dict.fromkeys(B.phai_sua))
    if not L:return
    print(f'CÒN {len(L)} CHỖ TRÌNH BÀY PHẢI SỬA:\n  '+'\n  '.join(L))
    if os.environ.get('NHAP')!='1':raise SystemExit('DỪNG: bớt chữ, tách khối hoặc bỏ bớt ảnh ở các slide trên trong ke_hoach.json. Công cụ không tự thu nhỏ cỡ chữ quy định. Muốn xem hình trước khi sửa thì thêm NHAP=1 trước lệnh.')
def nang(x):
    """lỗi trình bày phải sửa trước khi nộp: chữ tràn, chật hơn 4px. 'rớt một từ' chỉ là nhắc"""
    if x=='rớt một từ':return False
    m=re.search(r'TRÀN (\d+) > (\d+)',x)
    if m:return int(m[1])-int(m[2])>4
    m=re.search(r'thiếu (\d+)px',x);return int(m[1])>4 if m else True
DUOI=str.maketrans('0123456789+-=()aehklmnopstx','₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₕₖₗₘₙₒₚₛₜₓ')
def viet_hoa(x):
    """tiêu đề in hoa, trừ kí hiệu đại lượng như (v – t), d – t và phần nằm giữa hai dấu `...`"""
    O=[];g=lambda m:O.append(m[1] if m[1] is not None else m[0]) or chr(0xE300+len(O)-1)
    return re.sub('[\ue300-\ue3ff]',lambda m:O[ord(m[0])-0xE300],re.sub(r'`([^`]*)`|(?<!\w)[a-zα-ω](?:_\w+_)?(?:\s*[–-]\s*[a-zα-ω](?:_\w+_)?)+(?!\w)',g,x).upper())
class Lop(Slide):
    """một lớp của slide. Dùng layout Blank của bộ layout phản hồi có trong mọi template, như bài làm bằng Storyline."""
    def __init__(L,s,ten):
        r=reid(copy.deepcopy(KH['lop']));L.B=s.B;L.M=s.M;L.r=r;L.ten=ten;L.loai='lop';L.L=r.find('shapeLst');L.old=[];L.z=0;L.tl=[];L.warn=s.warn;L.khoi=[];L.lops=[];L.giong=None;L.kem={}
        r.set('name',ten);r.set('layoutG',s.B.layout_lop);r.set('modal','true');r.set('stop','true');r.set('hideEnd','false');r.set('pause','true')   # mở bảng nổi thì giọng của slide tạm dừng
    def ngoai(L,V):
        """bấm ra ngoài các vật V thì đóng lớp (danh sách chọn)"""
        t=reid(copy.deepcopy(KH['trig']));d=t.find('data');t.set('copiedG',L.r.get('g'));d.set('event','OnClicksOutSide');d.set('action','hideSubSlide');d.set('actSubType','me')
        for v in V:etree.SubElement(d.find('clickLst'),'g').text=v.get('g')
        L.r.find('trigLst').append(t)
    def dong(L):
        dur=getattr(L,'dai',None) or max([5000]+[st+2000 for _,st in L.tl]);L.r.find('tmProps').set('min',fmt(dur))
        for e,st in L.tl:
            c=e.find('tmCtxLst')[0]
            for k,v in dict(start=fmt(st),dur=fmt(dur-st),untilEnd='true',alwysShw='false').items():c.set(k,v)
def doc_nguon(p):
    """đọc nguon_anh_goc.csv (cột 2 tên ảnh, cột 3 nguồn); hiểu cả dạng khoảng 8.1-8.5"""
    import csv
    o={}
    if not os.path.exists(p):return o
    for r in list(csv.reader(open(p,encoding='utf-8-sig')))[1:]:
        if len(r)<3:continue
        t,ng=r[1].strip(),r[2].strip();m=re.fullmatch(r'(\d+)\.(\d+)\s*[-–]\s*(?:\1)\.(\d+)',t)
        for k in [f'{m[1]}.{i}' for i in range(int(m[2]),int(m[3])+1)] if m else [t]:o[re.sub(r'\.(png|jpe?g)$','',k,flags=re.I).lower()]=(ng,'')
    return o
def ve_tach_chu(p):
    """hình vẽ bằng code (trong hinh_ve/ra, hoặc do thiết kế giao): (ảnh chỉ có nét, chữ đặt đè bằng hộp chữ thật). Ảnh thường thì None"""
    import hinh_can,kem_chu,ve_hinh
    if hinh_can.la_ve(p):
        q=ve_hinh.tt(os.path.dirname(os.path.dirname(os.path.dirname(p))),hinh_can.goc(p)) or {}
        if 'nhan' not in q or not os.path.exists(p[:-4]+'.net.png'):return None
        net=Image.open(p[:-4]+'.net.png').convert('RGBA')
    else:
        r=kem_chu.doc(p)
        if not r:return None
        net,q=r
    z=Image.open(p).convert('RGBA').getchannel('A').point(lambda v:255 if v>8 else 0).getbbox();im=net.crop(z);P_=ve_hinh.PHONG
    return im,dict(rong=im.width/P_,co=q['chu'],chu=[dict(c,l=c['l']-z[0]/P_,y=c['y']-z[1]/P_,yb=c['yb']-z[1]/P_) for c in q['nhan']])
class Bai:
    def __init__(B,ma,mon,ten,template,pptx,thu_muc_anh,nguon=None):
        B.ma,B.ten,B.pptx,B.dir,B.nguon=ma,ten,pptx,thu_muc_anh,dict(doc_nguon(os.path.join(os.path.dirname(pptx),'nguon_anh_goc.csv')),**(nguon or {}));B.mon=tim_mon(mon,ma);B.M=copy.deepcopy(MON[B.mon]);B.thieu_mau=set()
        B.W=tam()+'/';z=zipfile.ZipFile(template);B.ZI=z.infolist();z.extractall(B.W);W=B.W
        B.moi={};B.ve_={};B.o_anh={};B.dung_anh=[];B.SL=[];B.st=parse(W+'story/story.xml');B.th=parse(W+'story/theme/theme.xml');B.su=parse(W+'docProps/summary.xml');B.rel=parse(W+'story/_rels/story.xml.rels');B.ct=parse(W+'[Content_Types].xml')
        B.ten_file=sorted(re.search(r'slides/slide(\w*)\.xml',e.get('Target')).group(1) for e in B.rel if 'slides/slide' in e.get('Target'))
        B.da_dung=set();B.toc={e.get('refG'):e for e in B.st.find('toc/entryLst').iter('tocSlideEntry')};B.sm={e.get('g'):e for e in B.su.find('scenes').iter('slide')};B.them=[]
        x0=b''.join(open(B.S(n),'rb').read() for n in B.ten_file);B.the_moi={t for t in('langText','langAltText','localizedPlainText') if b'<'+t.encode() in x0}
        B.kho={n:[x for x in parse(B.S(n)).find('shapeLst') if x.tag=='pic'] for n in B.ten_file}
        B.layout_lop=B._layout_lop();B.them=0;B.phai_sua=[]
        B._tim_vo()
        if B.M.get('bongden'):
            a=B.M['bongden'][1][:6];v=lambda n:[x for x in B.kho[n] if (x.get('assetG') or '').startswith(a)]
            B.den_mau={n:[tuple(float(x.find('loc').get(k)) for k in 'ltrb') for x in v(n)][:1] for n in B.ten_file};co=[n for n in (B.M['vo']['noidung'],*B.ten_file) if v(n)]
            if co:B.den_goc=co[0];B.goc_bongden=v(co[0])
            else:B.M.pop('bongden')
    def ten_mau(B,n):return (parse(B.S(n)).get('name') or '').strip().lower()
    def _tim_vo(B):
        """slide mẫu cho từng loại, tìm theo TÊN slide trong template ("vo_ten" trong mon.json), vì mỗi bản template đánh số một khác. Không thấy tên thì dùng số trong "vo"."""
        V=B.M['vo'];T=B.M.get('vo_ten') or {};F=sorted(B.ten_file,key=lambda n:int(n or '1',16));ten={n:B.ten_mau(n) for n in F};R={'bia':V['bia']}
        for loai,mau in T.items():
            n=next((n for n in F if n!=V['bia'] and re.match(mau,ten[n])),None)
            if n is not None:R[loai]=n
        if T and 'noidung' not in R:             # slide nội dung đầu tiên nằm sau Mục tiêu, Nội dung bài học, Phần
            m=max((F.index(R[k]) for k in('muctieu','noidungbai','phan') if k in R),default=-1)
            if 0<=m<len(F)-1:R['noidung']=F[m+1]
        for k in('muctieu','noidung','phan'):
            if k not in R and V.get(k) in B.ten_file and V.get(k)!=V['bia']:R[k]=V[k]
        R.setdefault('muctieu',R['noidung']);R.setdefault('noidungbai',R['noidung' if ((B.M.get('mau') or {}).get('muc_tieu') or {}).get('tieu_de',{}).get('san') else 'muctieu']);R.setdefault('phan',R['noidung']);R.setdefault('tongket',R['noidung']);B.M['vo']=R
    def vi_tri_den(B,loai):
        """chỗ template đặt nhân vật cho loại slide này; None nếu slide đó của template không có nhân vật"""
        if loai=='bia' or not B.M.get('bongden'):return None
        n=B.M['vo'][loai];return next(iter(B.den_mau[n] or (B.den_mau[B.den_goc] if loai=='noidung' else [])),None)
    def _layout_lop(B):
        T={os.path.basename(f):etree.parse(f,etree.XMLParser(huge_tree=True)).getroot() for f in glob.glob(B.W+'story/slideLayouts/*.xml')}
        for f in sorted(glob.glob(B.W+'story/slideMasters/_rels/*.rels')):
            L=[T[x] for x in re.findall(r'slideLayouts/([^"/]+\.xml)',open(f,encoding='utf-8-sig').read()) if x in T]
            if any(q.get('name')=='Correct Feedback' for q in L):
                for q in L:
                    if q.get('name')=='Blank':return q.get('internalG')
    def bien(B,ten,kieu,gt):
        """thêm một biến của bài. kieu: num hoặc text"""
        v=reid(copy.deepcopy(KH['bien']));co={x.get('name') for x in B.st.find('varLst')}
        while ten in co:ten+='_'
        v.set('name',ten);v.set('dataType',kieu);v.set('val',str(gt));B.st.find('varLst').append(v);return dict(g=v.get('g'),name=ten,kieu=kieu)
    diem=None
    def S(B,n):return B.W+f'story/slides/slide{n}.xml'
    def slide(B,loai,ten,cap=0):
        """loai: bia, muctieu, noidungbai, noidung, phan. Slide lấy vỏ (nền, layout) của template rồi thay toàn bộ nội dung."""
        if loai=='muctieu' and kieu_mon.la(ten,'nội dung bài'):loai='noidungbai'
        if loai=='noidung' and kieu_mon.la(ten,'tổng kết') and len(ten)<16:loai='tongket'
        if loai=='noidung' and kieu_mon.la(ten,'mục tiêu','nội dung bài','phần i','phần v'):print(f'  (xem lại) slide "{ten}" đang dùng nền của slide nội dung thường. Dùng B.slide("muctieu" / "noidungbai" / "phan", ...) và kieu_mon.danh_sach, kieu_mon.phan để đúng mẫu của môn')
        vo=loai;loai='muctieu' if loai=='noidungbai' else 'noidung' if loai=='tongket' else loai
        n=B.M['vo'][vo];p=parse(B.S(n));rp=B.W+f'story/slides/_rels/slide{n}.xml.rels';jpg=[os.path.basename(e.get('Target')) for e in parse(rp) if e.get('Target').endswith('.jpg')][0];g0=p.get('g')
        if g0 not in B.toc:                      # slide của template bị ẩn khỏi mục lục
            e=copy.deepcopy(next(iter(B.toc.values())));[e.set(q,G()) for q in('g','verG','corG')];e.set('refG',g0);B.toc[g0]=e
        if n not in B.da_dung:B.da_dung.add(n);m=n;r=p
        else:
            r=copy.deepcopy(p);mp={}
            for x in r.iter():
                if x.tag=='val':continue
                for a in('g','verG'):
                    if x.get(a) and x.get(a)!=Z0:mp.setdefault(x.get(a),G());x.set(a,mp[x.get(a)])
            for x in r.iter():
                for a in('parentG','copiedG','playG'):
                    if x.get(a) in mp:x.set(a,mp[x.get(a)])
                if x.tag=='g' and x.text in mp:x.text=mp[x.text]
            k=1
            while '%x'%k in B.ten_file or k<2:k+=1
            m='%x'%k;B.ten_file.append(m);g=r.get('g');b=r.find('thumb').get('g');shutil.copy(B.W+'story/media/'+jpg,B.W+f'story/media/R{b62(b)}.jpg');jpg=f'R{b62(b)}.jpg'
            e=copy.deepcopy([e for e in B.rel if e.get('Target')==f'/story/slides/slide{n}.xml'][0]);e.set('Target',f'/story/slides/slide{m}.xml');e.set('Id','R'+b62(g));B.rel.append(e)
            e=copy.deepcopy([e for e in B.ct if e.get('PartName')==f'/story/slides/slide{n}.xml'][0]);e.set('PartName',f'/story/slides/slide{m}.xml');B.ct.append(e)
            e=copy.deepcopy(B.toc[g0])
            for q in ('g','verG','corG'):e.set(q,G())
            e.set('refG',g);B.toc[g]=e;e=copy.deepcopy(B.sm[g0]);e.set('g',g);e.set('verG',r.get('verG'));B.sm[g]=e
        s=Slide(B,r,m,jpg,ten,cap,loai);s.vo=vo;s.den=B.vi_tri_den(vo if vo!='tongket' else 'noidung');B.SL.append(s)
        if loai!='bia':                              # nền là một ảnh phủ kín slide (Toán 8): giữ lại
            for x in s.old:
                if x.tag=='pic' and x.get('zOrder')=='0':
                    c=x.find('loc')
                    if float(c.get('l'))<=2 and float(c.get('t'))<=2 and float(c.get('r'))>=1078 and float(c.get('b'))>=605:e=reid(copy.deepcopy(x));e.attrib.pop('parentG',None);s.mot(0,e,False)
        if loai!='bia':B._trang_tri(s)
        return s
    def _trang_tri(B,s):
        """thứ template đặt sẵn ở mép slide: logo góc trái dưới, hai mũi tên chuyển trang"""
        q=lambda x:[float(x.find('loc').get(k)) for k in 'ltrb'];mt=lambda x:any(t.find('data').get('action')=='jumpToSlide' for t in x.findall('trigLst/trig'))
        for x in s.old:
            if x.tag!='pic' or mt(x) or x.get('parentG'):continue
            l,t,r,b=q(x)
            if r<=75 and t>=480 and r-l<=75:e=reid(copy.deepcopy(x));e.set('name','Logo');s.mot(0,e,False)
        for ten,dung in(('Mui ten trai',lambda l,r:r<=75),('Mui ten phai',lambda l,r:l>=1005)):
            tim=lambda V:next((x for x in V if x.tag=='pic' and mt(x) and 230<q(x)[1]<360 and dung(q(x)[0],q(x)[2])),None);x=tim(s.old)
            if x is None and B.M.get('mui_ten'):x=next((y for L in B.kho.values() for y in [tim(L)] if y is not None),None)
            if x is not None:e=reid(copy.deepcopy(x));e.attrib.pop('parentG',None);e.set('name',ten);[t.set('copiedG',e.get('g')) for t in e.findall('trigLst/trig')];s.mot(0,e,False);s.mui_ten=True
    def bia(B,chuong,ten=None):
        s=B.slide('bia',B.ten);tieu=[x for x in s.old if x.tag=='textBox'];tieu.sort(key=lambda x:float(x.find('loc').get('t')));s.giu(lambda x:True)
        s.giu_nhac();O=B.M['bia'];ND=(chuong,ten or B.ten) if len(O)>1 else ([chuong,ten or B.ten] if chuong else ten or B.ten,)   # bìa chỉ có một ô thì dồn chương và tên bài vào ô đó
        for x,c,(l,t,w,h,pt,ls) in zip(tieu,ND,O):
            q=s.tb(l,t,w,c,h=h,va='m',font=B.M['dau'][0],pt=pt,b=True,align='Center',ls=ls,mau=B.M.get('mau_bia','dk1,00'))
            for k in 'ltrb':x.find('loc').set(k,q.find('loc').get(k))
            settext(x,q.find('text').text);b=x.find('bounds')
            for k in 'ltrb':b.set(k,q.find('bounds').get(k))
            m=x.find('textMargin')
            for k in 'ltrb':m.set(k,'0')
        return s
    def anh(B,ten,cat=None):
        k=(ten,cat)
        if k in B.moi:return B.moi[k]
        import hinh_can
        dv=0;p=hinh_can.tim_anh(os.path.dirname(os.path.abspath(B.pptx)),ten) or os.path.join(B.dir,ten)
        if not os.path.exists(p):p=ten
        if not os.path.exists(p) and os.environ.get('NHAP')=='1':        # bản nháp: ô xám ghi tên ảnh còn thiếu
            from PIL import ImageDraw,ImageFont
            p=os.path.join(tam(),os.path.basename(ten));q=Image.new('RGB',(800,520),'#D5DAE0');d=ImageDraw.Draw(q);d.rectangle((6,6,793,513),outline='#7A8794',width=6)
            d.text((400,260),'THIẾU ẢNH\n'+os.path.splitext(hinh_can.ten_xin(os.path.dirname(os.path.abspath(B.pptx)),os.path.basename(ten)))[0],fill='#3A4652',anchor='mm',align='center',font=ImageFont.truetype(HERE+'/font/Mulish-Bold.ttf',46));q.save(p)
        im=Image.open(p);im=im.convert('RGBA') if 'A' in im.getbands() or im.mode=='P' else im.convert('RGB')
        if cat:W_,H_=im.size;im=im.crop([round(v*q) for v,q in zip(cat,(W_,H_,W_,H_))])
        nh=None
        r=None if cat else ve_tach_chu(p)
        if r:im,nh=r
        if im.mode=='RGBA' and not nh:im=im.crop(im.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox())
        if hinh_can.la_ve(p) or nh:import ve_hinh;dv=im.width/ve_hinh.PHONG;B.ve_[os.path.basename(ten)]=p
        if im.width>1800:im=im.resize((1800,round(im.height*1800/im.width)),Image.LANCZOS)
        g=G();fn='R'+b62(g)+'.png';q=B.W+'story/media/'+fn;im.save(q,compress_level=6);d=open(q,'rb').read()
        B.moi[k]=dict(g=g,verG=G(),fn=fn,md5=hashlib.md5(d).hexdigest(),bytes=len(d),dv=dv,nhan=nh,w=im.width,h=im.height,name=os.path.basename(ten));return B.moi[k]
    def nap_giong(B,loi=None,khai=None,bo=(),vt=None,du=()):
        """đọc giọng trong thư mục đầu vào (giong/). Gọi trước ghi(); bài không có giọng thì bỏ qua."""
        import giong
        V=os.path.dirname(os.path.abspath(B.pptx))
        if giong.thu_muc(V) is None:return
        B.G,thua,sai=giong.nap(V,len(B.SL),loi,khai,bo,vt,du)
        if sai and os.environ.get('NHAP')=='1':print('  GIỌNG KHÔNG KHỚP LỜI GIẢNG (vẫn dựng vì NHAP=1):\n    '+'\n    '.join(sai))
        elif sai:raise SystemExit('DỪNG: giọng đọc không khớp lời giảng\n  '+'\n  '.join(sai)+'\nĐã nghe lại và chấp nhận giọng đó thì ghi "giong_du": true vào slide ấy trong ke_hoach.json (bài viết bằng Python: gọi B.nap_giong(du={số slide}) trước B.ghi).')
        for i,g in B.G.items():B.SL[i-1].giong=g
        for x in giong.soi_am(B.G):print('  NGHE LẠI',x)
    def bao_giong(B):
        L=['GIỌNG ĐỌC VÀ LÚC CHỮ, HÌNH HIỆN RA','"nghe": khớp chắc với lời giảng. "đoán": chỉ khớp một phần. "ước": lời đọc không nhắc tới, giây hiện chỉ là chia khoảng. Cần nghe lại các dòng "đoán" và "ước"; muốn đặt chắc thì thêm "moc" vào khối đó.','']
        for i,s in enumerate(B.SL,1):
            if not s.giong:L+=[f'Slide {i}. {s.ten}: KHÔNG CÓ GIỌNG',''];continue
            L.append(f'Slide {i}. {s.ten}: {" + ".join(s.giong.thu_tu)}, {s.giong.ms/1000:.1f} giây');L+=[f'  {t:6.1f}  {k:4}  {c[:90]}' for t,k,c in s.bao_giong]+['  XEM LẠI: '+c for c in s.giong.cb]+['']
        return '\n'.join(L)+'\n'
    def ghi(B,out,anh_nho=None):
        if B.thieu_mau:print(f'  (xem lại) TEMPLATE KHÁC BẢN CHÍNH THỨC: thiếu {len(B.thieu_mau)} hình trang trí của môn ({", ".join(sorted(B.thieu_mau))}). Có thể là bản cũ, tải lại bản mới nhất ở sheet tài liệu của đơn vị, mục TEMPLATE')
        if not hasattr(B,'G'):B.G={};B.nap_giong()
        from pptx import Presentation
        n=len(Presentation(B.pptx).slides)
        if n!=len(B.SL)-B.them:raise SystemExit(f'DỪNG: bài có {len(B.SL)-B.them} slide, PPTX có {n} slide')
        n=len(B.SL)
        W=B.W;gs=[s.r.get('g') for s in B.SL];print(B.ma,n,'slide')
        for i,s in enumerate(B.SL):
            s._xong(i,n)
            for t in list(s.r.iter('trig')):
                d=t.find('data');a=d.get('action')
                if a=='playMedia' and s.nhac and d.find('audio').get('playG')==s.nhac[0].get('g'):continue
                if a=='playMedia' or a=='executeJavaScript':t.getparent().remove(t)
                elif a=='jumpToSlide':d.set('actSubType','spec');d.find('slide').set('jumpG',gs[i-1] if d.get('NavigationIntent')=='Previous' or t.getparent().getparent().get('name')=='Mui ten trai' else gs[min(i+1,n-1)])
        for r,p in((B.st,'mediaLst/mediaLst'),(B.th,'assetLst/mediaLst')):
            ml=r.find(p);tp=[m for m in ml if m.tag=='media' and m.get('type')=='Png'][0];au=next((q for q in ml if q.tag in('audio','video')),None)
            for m in B.moi.values():
                e=copy.deepcopy(tp)
                for a in e.findall('altTextGenerationData'):e.remove(a)
                for k,v in dict(g=m['g'],verG=m['verG'],type='Png',displayName=m['name'],origFile='',source='',useCnt='0',bytes=str(m['bytes'])).items():e.set(k,v)
                e.find('md5Checksum/stream').text=m['md5'];e.find('md5Checksum/source').text=m['md5'];(au.addprevious(e) if au is not None else ml.append(e))
        bo=[x for x in B.ten_file if x not in {s.n for s in B.SL}]
        for x in bo:os.remove(B.S(x));os.remove(W+f'story/slides/_rels/slide{x}.xml.rels')
        B.the_doi_moi()
        for s in B.SL:write(B.S(s.n),s.r)
        refs=set()
        for d in('slides','slideLayouts','slideMasters'):
            for f in glob.glob(W+f'story/{d}/*.xml'):refs|=set(re.findall(r'assetG="([^"]+)"',open(f,encoding='utf-8-sig').read()))
        md={hashlib.md5(open(f,'rb').read()).hexdigest():os.path.basename(f) for f in glob.glob(W+'story/media/*')};g2f={};tf={x.split('.')[0]:x for x in os.listdir(W+'story/media')}   # hai ảnh trùng nội dung vẫn là hai file, tìm theo mã trước
        for r,p in((B.st,'mediaLst/mediaLst'),(B.th,'assetLst/mediaLst')):
            ml=r.find(p)
            for m in list(ml):
                if m.get('g') in refs:g2f[m.get('g')]=tf.get('R'+b62(m.get('g'))) or md[m.findtext('md5Checksum/stream')]
                else:ml.remove(m)
        dung=set(g2f.values())
        for s in B.SL:
            dung.add(s.jpg);R=etree.fromstring(f'<Relationships xmlns="{RNS}"/>')
            for f in [g2f[g] for g in re.findall(r'assetG="([^"]+)"',open(B.S(s.n),encoding='utf-8-sig').read()) if g in g2f]+[s.jpg]:
                e=etree.SubElement(R,'{%s}Relationship'%RNS);e.set('Type','media');e.set('Target','/story/media/'+f);e.set('Id','R'+uuid.uuid4().hex[:16])
            write(W+f'story/slides/_rels/slide{s.n}.xml.rels',R,False)
        for d in('','slideLayouts/','slideMasters/','theme/'):
            for f in glob.glob(W+f'story/{d}_rels/*'):dung|={os.path.basename(x) for x in re.findall(r'/story/media/([^"]+)',open(f,encoding='utf-8-sig').read())}
        for f in os.listdir(W+'story/media'):
            if f not in dung:os.remove(W+'story/media/'+f)
        rid={}
        for e in list(B.rel):
            m=re.search(r'slides/slide(\w*)\.xml',e.get('Target'))
            if m:
                if m.group(1) in bo:B.rel.remove(e)
                else:rid[m.group(1)]=e.get('Id')
        write(W+'story/_rels/story.xml.rels',B.rel,False)
        for e in list(B.ct):
            if any(e.get('PartName')==f'/story/slides/slide{x}.xml' for x in bo):B.ct.remove(e)
        write(W+'[Content_Types].xml',B.ct,False)
        CB=B.ten.split(':')[0];sl=B.st.find('sceneLst')
        for x in list(sl)[1:]:sl.remove(x)
        sc=sl[0];sc.set('name',CB);L=sc.find('sldIdLst')
        for x in list(L):L.remove(x)
        for s in B.SL:etree.SubElement(L,'sldId').text=rid[s.n]
        el=B.st.find('toc/entryLst')
        for e in B.toc.values():
            for c in list(e.find('entryLst')):e.find('entryLst').remove(c)
        for x in list(el):el.remove(x)
        cha=None
        for s in B.SL:
            e=B.toc[s.r.get('g')]
            if s.cap and cha is not None:cha.find('entryLst').append(e)
            else:el.append(e);cha=e
        for p in B.st.find('propLst'):
            if p.get('id')=='3':p.text=re.sub(r'(id>)[^<]+(</)',lambda m:m.group(1)+html.escape(B.ten)+m.group(2),p.text)
        write(W+'story/story.xml',B.st);write(W+'story/theme/theme.xml',B.th)
        p=W+'story/playerProps.xml';t=open(p,encoding='utf-8-sig',newline='').read();enc=lambda x:html.escape(''.join(f'&#{ord(c)};' if 160<=ord(c)<=255 else html.escape(c) for c in x))   # file này ghi HTML bên trong XML
        t,a=re.subn(r'(<option name="title_text" value=")[^"]*"',lambda m:m.group(1)+enc(B.ten)+'"',t);t,b=re.subn(r'(<string id="next"[^>]*>)[^<]*',r'\1Tiếp tục',t);t,c=re.subn(r'(<string id="prev"[^>]*>)[^<]*',r'\1Quay lại',t)
        assert (a,b,c)==(1,1,1),'player lạ'
        t=re.sub(r'(<player [^>]*? fontname=")[^"]*"',lambda m:m.group(1)+B.M['than'][0]+'"',t,count=1)
        pl=os.path.join(os.path.dirname(os.path.abspath(B.pptx)),B.M.get('player') or '-')
        if not os.path.exists(pl):print(f'  không có {B.M.get("player")} trong đầu vào: giữ màu player của template')
        else:
            q=open(pl,encoding='utf-8-sig',newline='').read();cs=re.search(r'<colorscheme .*?</colorscheme>',q,re.S).group(0);t,a=re.subn(r'<colorscheme .*?</colorscheme>',lambda m:cs,t,count=1,flags=re.S);assert a==1
        open(p,'w',encoding='utf-8-sig',newline='').write(t);etree.fromstring(t.encode())
        for p in glob.glob(W+'package/services/metadata/core-properties/*'):
            t=open(p,encoding='utf-8-sig',newline='').read();t=re.sub(r'(<dc:title>)[^<]*',lambda m:m.group(1)+html.escape(B.ten),t);open(p,'w',encoding='utf-8-sig',newline='').write(t)
        pb=B.su.find('publish');pb.set('slidecount',str(2*n));pb.set('navigationcount',str(2*n));S_=B.su.find('scenes')
        for x in list(S_)[1:]:S_.remove(x)
        S_[0].set('name',CB);q=S_[0].find('slides')
        for x in list(q):q.remove(x)
        for i,s in enumerate(B.SL):
            e=B.sm[s.r.get('g')];e.set('name',s.ten);e.set('verG',s.r.get('verG'));f=f'{anh_nho}/{i+1:02d}.png'
            if anh_nho and os.path.exists(f):
                im=Image.open(f).convert('RGB');b=io.BytesIO();im.resize((300,168)).save(b,'PNG');e.set('thumbnail',base64.b64encode(b.getvalue()).decode());im.resize((300,168)).save(W+'story/media/'+s.jpg,quality=88)
                if i==0:o=Image.open(W+'docProps/thumbnail.jpg').size;im.resize(o).save(W+'docProps/thumbnail.jpg',quality=88)
            q.append(e)
        write(W+'docProps/summary.xml',B.su,False)
        have={os.path.relpath(os.path.join(d,f),W).replace(os.sep,'/') for d,_,fs in os.walk(W) for f in fs};N=[(i.filename,i.compress_type) for i in B.ZI if i.filename in have];N+=[(x,8) for x in sorted(have-{a for a,_ in N})];dt=datetime.datetime.now().timetuple()[:6]
        with zipfile.ZipFile(out,'w') as z:
            for x,ct in N:zi=zipfile.ZipInfo(x,dt);zi.compress_type=ct;z.writestr(zi,open(W+x,'rb').read())
        for q in sorted(set(lib.RONG)):print('  từ rộng hơn ô:',*q);B.phai_sua.append(f'từ "{q[0]}" rộng {q[1]}px, ô chỉ có {q[2]}px')
        V=[(i,y.ten,HERE+'/am/'+y.am) for i,s in enumerate(B.SL,1) for y in s.lops if getattr(y,'am',None)]
        if V:
            import am_them
            os.replace(out,out+'.am');am_them.gan(out+'.am',V,out);os.remove(out+'.am')
        if B.G:
            import giong
            os.replace(out,out+'.cam');giong.gan(out+'.cam',B.G,out);os.remove(out+'.cam');bc=B.bao_giong();open(out[:-6]+'_GIONG.txt','w',encoding='utf-8').write(bc)
            u=sum(k!='nghe' for s in B.SL for _,k,_ in getattr(s,'bao_giong',[]));v=sum(len(getattr(s,'bao_giong',[])) for s in B.SL);print(f'  giọng: {len(B.G)}/{n} slide có giọng; {v-u}/{v} khối chữ, hình khớp chắc với lời đọc, {u} khối đoán hoặc ước chừng (xem _GIONG.txt)')
            for i,s in enumerate(B.SL,1):
                q=[t for t,_,_ in getattr(s,'bao_giong',[])]
                if q and min(q)>8:print(f'  CẦN XEM slide {i}: {min(q):.0f} giây đầu chỉ có tiêu đề, chưa có gì hiện ra')
                for c in s.giong.cb if s.giong else []:
                    if c.startswith('không tìm thấy'):print(f'  CẦN XEM slide {i}: {c}')
        B.ghi_moc(out[:-6]+'_MOC.json');shutil.rmtree(W);B.nguon_anh(out[:-6]+'_NGUON_ANH.xlsx');print(out,os.path.getsize(out)//1024,'KB');can_sua(B)
    def ghi_moc(B,p):
        """ghi lại lúc hiện, khung ảnh, file giọng của bản vừa dựng. bo_sung.py dựa vào đây để biết chỗ nào người dùng đã tự chỉnh"""
        import hinh_can
        L=[];V=os.path.dirname(os.path.abspath(B.pptx))
        for x in B.o_anh.values():f=hinh_can.tim_anh(V,x['ten']);x['ma']=hashlib.md5(open(f,'rb').read()).hexdigest() if f else None
        for s in B.SL:
            m={e.get('g').lower():round(st) for e,st in s.tl if e.get('g')};K=[dict(vat=[v.get('g').lower() for v in k['vat']],ten=[v.get('name') or '' for v in k['vat']],chu=' '.join(x for v in k['vat'] if v.tag!='group' and v.get('name')!='Chu hinh' for x in [s._chu(v)] if x),moc=k['moc'],nhan=k.get('nhan')) for k in s.khoi if k['ms']>0]
            G=[v for q in [s,*s.lops] for x in q.L for v in [x.get('g','').lower()] if v in B.o_anh]
            L.append(dict(g=s.r.get('g').lower(),ten=s.ten,bia=s.loai=='bia',moc=m,khoi=K,vat=[[e.get('g').lower(),e.get('name') or '',s._chu(e) if e.tag!='group' else ''] for q in [s,*s.lops] for e in q.L if e.get('g')],anh={v:B.o_anh[v] for v in G},giong=[hashlib.md5(open(f,'rb').read()).hexdigest() for f in s.giong.files] if s.giong else []))
        json.dump(dict(slide=L),open(p,'w',encoding='utf-8'),ensure_ascii=False)
    def the_doi_moi(B):
        """Storyline bản mới ghi thêm langText, langAltText, localizedPlainText cho mọi vật. Template có thì vật mình thêm cũng phải có; template cũ không có thì bỏ."""
        def moi_vat(s):return [e for L in s.r.iter('shapeLst') for e in L]
        for s in B.SL:
            for l in s.r.iter('sldLayer'):
                if l.find('shapeLst') is None:continue
                c=l.find('localizedName')
                if B.the_moi and c is None:l.find('trigLst').addnext(etree.Element('localizedName'))
                elif not B.the_moi and c is not None:l.remove(c)
        for t,sau in(('langText','dialData'),('langAltText','langText'),('localizedPlainText','plain')):
            for s in B.SL:
                for e in moi_vat(s):
                    c=e.find(t);q=e.find(sau) if e.find(sau) is not None or t!='localizedPlainText' or not e.get('initState') or not len(e.find('stateLst')) else e.find('parLst')
                    if t in B.the_moi:
                        if c is None and q is not None:q.addnext(etree.Element(t))
                    elif c is not None:e.remove(c)
        if 'langText' in B.the_moi:      # bản mới không còn ghi fmtText
            for s in B.SL:
                for c in list(s.r.iter('fmtText')):c.getparent().remove(c)
    def nguon_anh(B,out):
        """file NGUỒN ẢNH 6 cột"""
        from openpyxl import Workbook
        from openpyxl.styles import Font,Alignment
        wb=Workbook();w=wb.active;w.title='NGUỒN ẢNH';w.append(['STT','TÊN BÀI HỌC','TÊN FILE (slide00-00)','MÔ TẢ/CHÚ THÍCH ẢNH','NGUỒN','GHI CHÚ']);dem={}
        for k,(s,t,alt) in enumerate(B.dung_anh,1):
            i=next(j for j,q in enumerate(B.SL,1) if q is s or s in q.lops);dem[i]=dem.get(i,0)+1;ng,gc=B.nguon.get(t) or B.nguon.get(os.path.splitext(os.path.basename(t))[0].lower(),('','Chưa có nguồn, cần bổ sung.'))
            if os.path.basename(t) in B.ve_:import ve_hinh;ng,gc='Tự thiết kế',ve_hinh.ghi_chu(os.path.dirname(os.path.abspath(B.pptx)),B.ve_[os.path.basename(t)])
            w.append([k,B.ten,f'slide{i:02d}-{dem[i]:02d}',re.sub(r'_([^_\s]{1,6})_',lambda m:m[1].translate(DUOI),alt),ng,(f'File gốc: {os.path.basename(t)}. '+gc).strip()])
        for c in w[1]:c.font=Font(bold=True)
        for a,x in zip('ABCDEF',(6,40,22,50,60,40)):
            w.column_dimensions[a].width=x
            for c in w[a]:c.alignment=Alignment(wrap_text=True,vertical='top')
        wb.save(out)
