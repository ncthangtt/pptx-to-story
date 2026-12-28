"""Đầu mục, slide Mục tiêu, Nội dung bài học, Phần của từng môn, dựng đúng như template chính thức của môn đó.
Số liệu nằm ở khoá "mau" của môn trong mon/mon.json, cách khai ở THEM_MON.md. Môn chưa khai thì chỉ có chữ, không tự vẽ thêm trang trí."""
import copy,re
import lib
from lib import reid,setloc,layout,doc
def vh(x):
    import dung
    return dung.viet_hoa(x)
def M(s):return s.M.get('mau') or {}
def gon(x):return re.sub(r'\*\*|~|[_^`]','',x or '').strip()
def la(x,*ten):return any(gon(x).lower().startswith(t) for t in ten)
SO=re.compile(r'^\s*(\d{1,2}|[IVX]{1,5})\s*[.)]\s*(?=\S)')
# ------------------------------------------------ vật dùng chung
def anh(s,dau,o=None,cx=None,cy=None,co=None,ten='Trang tri'):
    """chép một ảnh trang trí có sẵn trong template theo mã ảnh. o: khung; hoặc tâm (cx, cy) và cỡ (cạnh dài, px). Giữ chiều lật của template"""
    e=next((x for L in s.B.kho.values() for x in L if (x.get('assetG') or '').startswith(dau)),None)
    if e is None:s.B.thieu_mau.add(dau);return None
    q=[float(e.find('loc').get(k)) for k in 'ltrb'];lat,up=q[0]>q[2],q[1]>q[3];w,h=abs(q[2]-q[0]),abs(q[3]-q[1])
    if o is None and cx is None:o=(min(q[0],q[2]),min(q[1],q[3]),max(q[0],q[2]),max(q[1],q[3]))
    if o is None:k=co/max(w,h);o=(cx-w*k/2,cy-h*k/2,cx+w*k/2,cy+h*k/2)
    l,t,r,b=o;e=reid(copy.deepcopy(e));e.attrib.pop('parentG',None)
    for x in list(e.find('trigLst')):e.find('trigLst').remove(x)
    setloc(e,r if lat else l,b if up else t,l if lat else r,t if up else b);e.set('name',ten);return e
def khung(s,l,t,r,b,k):
    """khung theo khai báo: hinh roundRect (mặc định), muiten, muiten_trai, goc_cheo, tron; nen, vien, net, bo, duc, bong"""
    h=k.get('hinh');bo=k.get('bo',8);bo=(b-t)/2 if h=='tron' else bo
    e=s.the(l,t,r,b,k.get('nen','FFFFFF'),k.get('vien'),k.get('net',1),bo=bo,bong=k.get('bong',True),mo=k.get('duc'))
    if h in('muiten','muiten_trai','goc_cheo'):
        q=reid(copy.deepcopy(s.KH['roundDiagCorner' if h=='goc_cheo' else 'pentagonArrow']));q.replace(q.find('bG'),copy.deepcopy(e.find('bG')));e=q
        setloc(e,*((r,t,l,b) if h=='muiten_trai' or k.get('lat') else (l,t,r,b)));e.set('name','Card')
        if e.find('text') is not None:lib.settext(e,s.tb(0,0,50,'').find('text').text)
    return e
def chu_dau(s,l,t,w,x,h,k,pt=None,al='Center'):
    f,p=s.M['dau'];return s.tb(l,t,w,x,h=h,va='m',font=f,pt=pt or k.get('pt') or p,b=True,mau=k.get('mau_chu') or s.M['mau_dau'],align=al)
# ------------------------------------------------ đầu mục của slide nội dung
def dau_muc(s,chu,so=None,t=30):
    """vẽ đầu mục ở mép trên; trả về ([các vật], y dưới cùng, x của chữ)"""
    D=dict(M(s).get('dau_muc') or {'kieu':'chu'});f,pt=s.M['dau'];kieu=D['kieu'];x=D.get('x',60);R=D.get('phai',1020);mau=D.get('mau') or s.M['mau_dau'];it=[]
    if la(chu,'tổng kết') and len(gon(chu))<12 and M(s).get('tong_ket')=='giua':kieu='giua'
    if kieu in('so_gach','the') and D.get('so') and so is None:
        m=SO.match(chu)
        if m:so,chu=m[1],chu[m.end():]
    if so is not None:so=str(so).strip().rstrip('.)')
    if so and kieu=='so_gach' and so.isdigit():so=so.zfill(2)
    if so and kieu not in('so_gach','the'):chu=f'{so}. {chu}'
    if so and D.get('x_so'):x=D['x_so']
    k=dict(font=f,pt=pt,b=True,mau=mau);C=re.sub(r'`([^`]*)`',r'\1',chu) if D.get('hoa_so') is False and re.match(r'\s*\d',chu) and (so or SO.match(chu)) else vh(chu);w=R-x;dong=lambda w:len(layout(s.tb(x,t,w,C,**k).find('text').text,w)[1][0])
    if kieu=='giua':k['align']='Center';x,w=60,960;k['mau']=D.get('mau_giua') or k['mau']
    n=dong(w)
    if n>1:k['ls']=26                         # chữ hoa có dấu ở dòng dưới không chạm dòng trên
    while n>1 and kieu!='giua' and w>300 and dong(w-10)==n:w-=10       # hai dòng dài gần bằng nhau
    s.warn=[z for z in s.warn if z[0]!='rớt một từ'];q=s.tb(x,t,w,C,**k);b=float(q.find('loc').get('b'));rong=max(max(o[1] for o in L) for L in layout(q.find('text').text,w)[1]);giua=(t+b)/2
    if kieu=='gach':h=max(b-t+16,D.get('cao',0));it.append(s.thanh(D['gach'][0],giua-h/2,D['gach'][1],giua+h/2,D['nen']));b=giua+h/2-4
    elif kieu=='so_gach':
        h=max(b-t+10,D.get('cao',0));g=D['gach'] if so else [x-17,x-11]
        if so:it.append(s.tb(g[0]-66,t,62,so,font=f,pt=pt,b=True,mau=mau,align='Center',h=b-t,va='m'))
        it.append(s.thanh(g[0],giua-h/2,g[1],giua+h/2,D['nen']))
    elif kieu=='the':
        h=max(b-t+16,D.get('cao',0));l=D['l'] if so or not D.get('l_khong_so') else D['l_khong_so'];t0,b0=giua-h/2,giua+h/2;bo=D.get('bo',.5)*min(h,60)
        it.append(s.the(l,t0,min(x+rong+D.get('le',22),R+20),b0,D['nen'],bo=bo,mo=D.get('duc')))
        if D.get('gach'):it.append(s.the(D['gach'][0],t0+9,D['gach'][1],b0-9,D['gach'][2],bo=3))
        if so and D['so']=='tron':d=55;c=D['l']+.5;it+=[s.the(c-d/2,giua-d/2,c+d/2,giua+d/2,'FFFFFF',D['nen'],4,bo=d/2),s.tb(c-d/2,giua-d/2,d,so,h=d,va='m',font=f,pt=pt,b=True,mau='#'+D['nen'],align='Center')]
        if so and D['so']=='o':it+=[s.the(l+8,giua-22,l+58,giua+22,D['nen_so'],bo=8),s.tb(l+8,giua-22,50,so+'.',h=44,va='m',font=f,pt=pt,b=True,mau='lt1,00',align='Center')]
        b=b0
    return it+[q],b,x if kieu!='giua' else 60
# ------------------------------------------------ Mục tiêu, Nội dung bài học
def tieu_de_trang(s,chu,K):
    """tiêu đề của slide danh sách: ảnh chữ của template, chữ có sẵn trong nền, băng màu, thẻ, hoặc chữ. Trả về y dưới cùng"""
    T=K.get('tieu_de') or {'giua':46};f,pt=s.M['dau'];hop=la(chu,*(('mục tiêu',) if K is M(s).get('muc_tieu') else ('nội dung bài',)))
    if hop and T.get('anh'):
        e=anh(s,T['anh'],T.get('o'),ten='Tieu de')
        if e is not None:e.find('altTextGenerationData').set('originalText',gon(chu)) if e.find('altTextGenerationData') is not None else None;s.mot(0,e,False);return T.get('day') or T['o'][3]
    if hop and T.get('san'):return T['san']
    if T.get('bang'):return None                   # vẽ cùng khung nền, xem danh_sach
    if T.get('dau_muc'):it,b,_=dau_muc(s,chu,t=T.get('t',30));s.nhom(0,*it,mo=False);return b
    y=T.get('giua',46);k=dict(mau_chu=T.get('mau'));h=s.cao([vh(chu)],900,font=f,pt=pt,b=True);s.mot(0,s.tb(T.get('trai',90),y,900,vh(chu),font=f,pt=pt,b=True,mau=k['mau_chu'] or s.M['mau_dau'],align='Left' if 'trai' in T else 'Center'),False);return y+h+4
def nhan_so(a):
    """'Phần II', 'II.' vào ô tròn thì chỉ còn số"""
    a=gon(str(a));m=re.match(r'^(?:phần|mục)?\s*([IVX]+|\d+)\s*[.:]?$',a,re.I);return m[1] if m else a
def tach_nhan(y,i):
    """một mục của danh sách thành (nhãn, các dòng chữ, có nhãn riêng không)"""
    if isinstance(y,list) and len(y)==2 and isinstance(y[0],(str,int)):return str(y[0]),y[1],True
    c=y if isinstance(y,str) else None;m=c and re.match(r'^\**\s*((?:PHẦN|Phần|Mục)\s+(?:[IVX]+|\d+)|[IVX]{1,5}|\d{1,2})\s*[.:]\s*\**\s*(\S.*)$',c,re.S)
    return (m[1],m[2],True) if m else (str(i+1),y,False)
def danh_sach(s,chu,Y,phu=None,loai='muc_tieu',gach=None,moc=()):
    """Y: các mục, mỗi mục là chữ hoặc [nhãn, chữ]. moc: cụm từ trong lời đọc ứng với từng mục (mục nào không cần thì None)"""
    doan=gach or (lambda x:x if isinstance(x,list) else [x]);K=M(s).get(loai) or {};H=K.get('hang') or {};n=len(Y);f,pt=s.M['dau'];den=s.den[1]-8 if s.den else 0
    D=[tach_nhan(y,i) for i,y in enumerate(Y)];co_nhan=any(d[2] for d in D);D=[(a,doan(x)) for a,x,_ in D];tr=tieu_de_trang(s,chu,K);P=K.get('khung')
    if n<=K.get('cot',0):return _cot(s,D,tr,phu,K,doan,moc)
    d=H.get('dau') or {'kieu':'so','l':110,'r':174,'nen':s.M['nhan'],'mau_chu':'lt1,00'};L,R=H.get('l',110),H.get('r',970);tl,tr_=H.get('chu') or (d['r']+22,R-22);le=H.get('dem',22)
    dam=H.get('dam',False)
    if d['kieu']=='anh' and co_nhan:D=[(a,[f'{gon(a)}. {x[0]}' if dam else f'**{gon(a)}.** {x[0]}',*x[1:]]) if q[2] and isinstance(x[0],str) else (a,x) for (a,x),q in zip(D,[tach_nhan(y,0) for y in Y])]
    cao=lambda x,w:s.cao(x,w,b=dam);rn=0
    if d['kieu']=='nhan':
        rn=max(layout(doc([gon(a)],fam=f,pt=pt,b=True),900)[1][0][0][1] for a,_ in D)+36-(d['r']-d['l'])
        if not co_nhan:rn=min(rn,64-(d['r']-d['l']))
        rn=max(rn,0) if co_nhan else rn
    def do(them):                                     # chật thì khung nở đều hai bên, tâm slide giữ nguyên
        w=tr_-tl+2*them-rn;return w,[cao(x,w) for _,x in D]
    toi=max(0,min((P['o'][0] if P else L)-74,1006-(P['o'][1] if P else R)));them=0;w,h=do(0)
    if max(h)>2*s.M['than'][1]*lib.PX*1.4:them=toi;w,h=do(them)
    bang=(K.get('tieu_de') or {}).get('bang');hb=0
    if bang:hb=bang['cao'];tr=bang['t']+hb
    if phu:s.mot(0,s.tb(90,tr+2,900,doan(phu),align='Center'),False);tr+=s.cao(doan(phu),900)+4
    tr+=K.get('hang_t',18);cmin=H.get('cao',64);day_p=22 if P else 0;KQ=None
    for day,dem,hm in((den or 560,le,cmin),(den or 560,16,56),(566,le,cmin),(570,14,44),(576,8,38)):
        cc=[max(q+dem,hm) for q in h];ho0=10 if hm>50 else 6
        if sum(cc)+ho0*(n-1)+2*day_p<=day-tr:KQ=day,cc;break
    if not KQ:KQ=578,[q+8 for q in h];s.warn.append((f'CHẬT: danh sách thiếu {sum(KQ[1])+6*(n-1)+2*day_p-578+tr:.0f}px',s.ten))
    day,cc=KQ;con=day-tr-2*day_p-sum(cc);ho=min(H.get('ho',22),con/max(1,n-1)) if n>1 else 0;ho=max(6,ho);tong=sum(cc)+ho*(n-1);t=tr+day_p+max(0,(day-tr-2*day_p-tong)*(.35 if not P else .3))
    if P:
        pl,pr=P['o'][0]-them,P['o'][1]+them;pt0=(bang['t']+hb/2) if bang else t-day_p;nen=[khung(s,pl,pt0,pr,min(t+tong+day_p+6,592),P)]
        if bang:rb=max(bang['o'][1]-bang['o'][0],layout(doc([vh(chu)],fam=f,pt=pt,b=True),2000)[1][0][0][1]+70);nen+=[khung(s,540-rb/2,bang['t'],540+rb/2,bang['t']+hb,bang),chu_dau(s,540-rb/2,bang['t'],rb,vh(chu),hb,bang)]
        s.nhom(0,*nen,mo=False)
    for i,((a,x),c) in enumerate(zip(D,cc)):
        it=[];l,r=L-them,R+them;dl,dr=d['l']-them,d['r']-them+(rn if d['kieu']=='nhan' else 0);cy=t+c/2
        if H.get('nen'):it.append(khung(s,H.get('nen_l',L)-them+(rn if d['kieu']=='nhan' else 0),t,r,t+c,H))
        if d.get('nen') and d['kieu']!='so':it.append(khung(s,dl,t,dr,t+c,d))
        if d['kieu']=='anh':
            e=anh(s,d['anh'],cx=(dl+dr)/2,cy=cy if c<120 else t+48,co=min(d['co'],c+d.get('tran',0)))
            if e is not None:it.append(e)
        elif d['kieu']=='so':
            tr=d.get('hinh')=='tron';q=min(d['r']-d['l'],c) if tr else c;x0=dr-q if tr else dl;it+=[khung(s,x0,cy-q/2,dr,cy+q/2,d),chu_dau(s,x0,cy-q/2,dr-x0,nhan_so(a),q,d)]
        elif d['kieu']=='nhan':it.append(chu_dau(s,dl,t,dr-dl,gon(a),c,d))
        it.append(s.tb(tl-them+rn,t,w,x,h=c,va='m',b=dam,mau=H.get('mau_chu','dk1,00')));s.nhom(.5+i,*it,moc=_lay(moc,i));t+=c+ho
def _lay(moc,i):return moc[i] if moc and i<len(moc) else None
def _cot(s,D,tr,phu,K,doan,moc=()):
    """các mục nằm thành cột như template"""
    C=K['the_cot'];n=len(D);f,pt=s.M['dau'];ho=22;w=min(301,(946-ho*(n-1))/n);x=540-(w*n+ho*(n-1))/2;mau=C.get('mau') or [C.get('vien')]
    if phu:s.mot(0,s.tb(90,tr+2,900,doan(phu),align='Center'),False);tr+=s.cao(doan(phu),900)+4
    al='Left' if C.get('trai') else 'Center';dam=C.get('dam',False);h=max(s.cao(c,w-36,b=dam,align=al) for _,c in D);d=C.get('dau',66);tren=26+d+20;cao=min(max(h+tren+34,C.get('cao',260)),570-tr-16);t=tr+18+max(0,(500-tr-18-cao)*.45)
    if h+tren+14>cao:s.warn.append((f'CHẬT: cột thiếu {h+tren+14-cao:.0f}px',s.ten))
    for i,(a,c) in enumerate(D):
        m=mau[i%len(mau)];cx=x+w/2;it=[s.the(x,t,x+w,t+cao,C.get('nen','FFFFFF'),m if C.get('mau') else C.get('vien'),C.get('net',1),bo=C.get('bo',18),mo=C.get('duc'))]
        if C.get('nhan'):r=min(w-40,228);it+=[s.the(cx-r/2,t+26,cx+r/2,t+26+d,m,'FFFFFF',3,bo=d/2),s.tb(cx-r/2,t+26,r,vh(gon(a)) if not gon(a).isdigit() else gon(a),h=d,va='m',font=f,pt=pt,b=True,mau='lt1,00',align='Center')]
        else:it+=[s.the(cx-d/2,t+26,cx+d/2,t+26+d,C['nen_so'],C.get('vien_so'),2,bo=d/2),s.tb(cx-d/2,t+26,d,nhan_so(a),h=d,va='m',font=f,pt=pt,b=True,mau='lt1,00',align='Center')]
        it.append(s.tb(x+18,t+tren,w-36,c,h=cao-tren-20,va='t' if C.get('trai') else 'm',b=dam,align=al));s.nhom(.5+i,*it,moc=_lay(moc,i));x+=w+ho
# ------------------------------------------------ slide Phần
def phan(s,td,Y=(),phu=None,gach=None,moc=()):
    """Y: các mục của phần, chữ hoặc [số, chữ]. moc như danh_sach"""
    doan=gach or (lambda x:x if isinstance(x,list) else [x]);K=M(s).get('phan') or {};f,pt=s.M['dau'];m=re.match(r'^\s*((?:PHẦN|CHƯƠNG|CHỦ ĐỀ)\s+(?:[IVX]+|\d+))\s*[.:\-–]?\s*(.*)$',gon(td),re.I|re.S) or (re.match(r'^\s*([IVX]{1,5}|\d{1,2})\s*[.)]\s*(\S.*)$',gon(td),re.S) if K.get('so_tron') else None)
    a,b=(m[1],m[2]) if m else (None,gon(td));C=K.get('khung');kg=s.M.get('phan_khung');l,r=(C['o'][0],C['o'][1]) if C else (kg[0],kg[2]) if kg else (150,930);W=r-l-80
    p1,p2=K.get('pt',[34,30]);k2=dict(font=f,b=True,mau=K.get('mau2') or s.M['mau_dau'],align='Center',ls=27);B=(vh(b) if K.get('hoa',True) else b) if b else ''
    while B and p2>26 and s.cao([B],W,pt=p2,**k2)>p2*lib.PX*2.9:p2-=2
    hb=s.cao([B],W,pt=p2,**k2) if B else 0;N=K.get('nhan');tr=K.get('so_tron');ha=(92 if tr and not re.match('ph|ch',a,re.I) else 64 if N else p1*lib.PX*1.25) if a else 0
    phu=doan(phu) if phu else [];hp=s.cao(phu,W)+14 if phu else 0
    Z=[(gon(y[0]).rstrip('.'),y[1]) if isinstance(y,list) else (lambda q:(q[1],q[2]) if q else (None,y))(re.match(r'^(\d{1,2}|[a-z])[.)]\s+(.*)$',y,re.S)) for y in Y or []];I=K.get('muc') or {};so=any(z[0] for z in Z);wi=(I.get('w',600) if Z else 0);hi=[max(s.cao(doan(c),wi-(76 if so else 40))+(20 if I.get('nen') else 12),46) for _,c in Z];g1=12 if a and B else 0;g2=22 if Z else 0
    cot=2 if len(Z)>3 and sum(hi)+10*(len(hi)-1)>210 else 1
    if cot==2:wi=(W+20)/2-10;hi=[max(s.cao(doan(c),wi-(70 if so else 30))+(20 if I.get('nen') else 12),46) for _,c in Z];hi=[max(hi[i-i%2:i-i%2+2]) for i in range(len(hi))]
    hz=(sum(hi[::cot])+10*(-(-len(hi)//cot)-1)) if Z else 0;tong=ha+g1+hb+hp+g2+hz
    if C:cao=max(C['cao'],tong+64);t=304-cao/2 if cao>C['cao'] else C['t'];s.mot(0,khung(s,l,t,r,t+cao,C),False)
    else:t,cao=(kg[1],kg[3]-kg[1]) if kg else (120,360)
    if tong+24>min(cao,540):s.warn.append((f'CHẬT: slide phần thiếu {tong+24-min(cao,540):.0f}px',s.ten))
    y=t+(cao-tong)/2
    if a:
        A=vh(a);w1=layout(doc([A],fam=f,pt=p1,b=True),2000)[1][0][0][1]
        if tr and ha==92:it=[s.the(494,y,586,y+92,tr['nen'],tr['vien'],3,bo=46),s.tb(494,y,92,A,h=92,va='m',font=f,pt=p1,b=True,mau='lt1,00',align='Center')]
        elif N:w1+=70;it=[s.the(540-w1/2,y,540+w1/2,y+ha,N['nen'],N.get('vien'),3 if N.get('vien') else 1,bo=ha/2),s.tb(540-w1/2,y,w1,A,h=ha,va='m',font=f,pt=p1,b=True,mau=K.get('mau1') or s.M['mau_dau'],align='Center')]
        else:it=[s.tb(l+40,y,W,A,h=ha,va='m',font=f,pt=p1,b=True,mau=K.get('mau1') or s.M['mau_dau'],align='Center')]
        s.nhom(0,*it,mo=False) if len(it)>1 else s.mot(0,it[0],False)
    y+=ha+g1
    if B:s.mot(0,s.tb(l+40,y,W,[B],pt=p2,**k2),False)
    y+=hb
    if phu:s.mot(.5,s.tb(l+40,y+14,W,phu,align='Center'));y+=hp
    y+=g2;mi=I.get('mau') or 'dk1,00'
    for i,((q,c),h) in enumerate(zip(Z,hi)):
        x=540-wi/2 if cot==1 else 540-wi-10+(i%2)*(wi+20);it=[];lc=x+16
        if I.get('nen'):it.append(s.the(x,y,x+wi,y+h,I['nen'],I.get('vien'),I.get('net',1),bo=8,bong=I.get('bong',False)))
        if q and I.get('tron'):it+=[khung(s,x,y+h/2-23,x+46,y+h/2+23,dict(I['tron'],hinh='tron')),s.tb(x,y+h/2-23,46,q+I.get('cham',''),h=46,va='m',font=f,pt=pt,b=True,mau=I['tron'].get('mau_chu',mi),align='Center')];lc=x+60
        c=doan(c);c=[f'**{q}.** {c[0]}',*c[1:]] if q and not I.get('tron') and isinstance(c[0],str) else c;it.append(s.tb(lc,y,x+wi-lc-12,c,h=h,va='m',mau=mi));s.nhom(1+i,*it,moc=_lay(moc,i)) if len(it)>1 else s.mot(1+i,it[0],moc=_lay(moc,i))
        if i%cot==cot-1 or i==len(Z)-1:y+=h+10
