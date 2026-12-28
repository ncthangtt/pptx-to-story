"""Các dạng bài tập ngoài trắc nghiệm: điền (dien), chọn trong danh sách (chon), kéo thả vào chỗ trống (keo_tha), phân loại (phan_loai), đúng sai (dung_sai).
Cách ghi biến, trigger, ô nhập, vùng kéo thả theo file mẫu "Các dạng bài tập cơ bản trong Storyline" và template Toán 4, 5, 8.
Luật chung: chưa làm đủ thì nhắc, sai lượt đầu được sửa, sai lượt hai thì hiện đáp án và khoá bài."""
import re,hashlib
from dung import *
import cong_thuc
from luyen_tap import cau_hoi,nut_kiem,phan_ung,loi_giai,o_dung,dau,XANH,DO,CAM
DANG=('dien','chon','keo_tha','phan_loai','dung_sai')
O_TRONG=re.compile(r'\[\[(.+?)\]\]')
KB=HERE+'/khuon/'
def _dau(x):return x.strip()
def tach(d):
    """dòng chữ có [[...]] -> (dòng với kí tự giữ chỗ, [nội dung từng ô])"""
    o=[]
    def f(m):o.append(m[1]);return chr(0xE200+len(o)-1)
    return O_TRONG.sub(f,d),o
def _cat(x):
    """tách theo | nhưng không cắt trong công thức {a|b} của $...$"""
    o=[''];sau=0;ct=False
    for c in x:
        if c=='$':ct=not ct
        sau+=(c=='{')-(c=='}')
        if c=='|' and not ct and sau<=0:o.append('')
        else:o[-1]+=c
    return [_dau(y) for y in o]
def bien_the(a):
    """các cách gõ được tính là đúng: có hoặc không có dấu cách hàng nghìn, dấu trừ, hoa thường chữ đầu, dấu phẩy hoặc chấm thập phân"""
    o=[]
    def them(x):
        if x and x not in o:o.append(x)
    them(a);so=re.fullmatch(r'[-−–]?[\d\s\u00a0]*\d([.,]\d+)?',a)
    if so:
        for x in(re.sub(r'\s|\u00a0','',a),):
            for y in(x,x.replace('−','-').replace('–','-')):
                them(y);them(y.replace('.',','));them(y.replace(',','.'))
        q=re.sub(r'\s|\u00a0','',a)
        m=re.fullmatch(r'([-−–]?)(\d{4,})([.,]\d+)?',q)
        if m:
            g=re.sub(r'(?<=\d)(?=(\d{3})+$)',' ',m[2])
            for d in{m[1],'-' if m[1] else ''}:them(d+g+(m[3] or ''));them(d+g.replace(' ','.')+(m[3] or '')) if not m[3] else None
    else:
        for x in(a[:1].upper()+a[1:],a.lower(),a.upper()):them(x)
    return o
def soat(S,n):
    """lỗi trong kế hoạch của một slide bài tập"""
    L=[];k=S['kieu']
    if not S.get('cau_hoi'):L.append(f'{n}: thiếu "cau_hoi" (lời dẫn của bài)')
    if k in('dien','chon','keo_tha'):
        D=S.get('dong')
        if not isinstance(D,list) or not D or not all(isinstance(x,str) for x in D):return L+[f'{n}: thiếu "dong", danh sách các dòng chữ, chỗ trống viết [[...]]']
        O=[x for d in D for x in tach(d)[1]]
        if not O:L.append(f'{n}: "dong" chưa có chỗ trống nào, viết [[đáp án]]')
        if len(O)>10:L.append(f'{n}: {len(O)} chỗ trống, tối đa 10 để còn chỗ bấm')
        for x in O:
            if cong_thuc.co(x):L.append(f'{n}: ô [[{x}]] không nhận công thức $...$, công thức viết ở ngoài ô')
            if k=='chon':
                q=_cat(x);d=[y for y in q if y.startswith('*')]
                if len(q)<2 or len(d)!=1:L.append(f'{n}: ô chọn [[{x}]] cần từ 2 lựa chọn, ngăn bằng |, và đúng MỘT lựa chọn đúng có dấu * đứng trước, ví dụ [[*<|>|=]]')
                if len(q)>6:L.append(f'{n}: ô chọn [[{x}]] có hơn 6 lựa chọn')
        if k=='keo_tha':
            q=O+list(S.get('nhieu') if isinstance(S.get('nhieu'),list) else [])
            if len(q)>10:L.append(f'{n}: {len(q)} thẻ kéo, tối đa 10')
            if len(set(O))<len(O):L.append(f'{n}: hai chỗ trống cùng một đáp án. Kéo thả cần mỗi thẻ một chữ khác nhau')
    if k=='phan_loai':
        N=S.get('nhom')
        if not isinstance(N,list) or not 2<=len(N)<=4 or not all(isinstance(x,dict) and x.get('ten') and isinstance(x.get('the'),list) and x['the'] for x in N):return L+[f'{n}: "nhom" cần 2 đến 4 nhóm, mỗi nhóm {{"ten": "...", "the": ["...", "..."]}}']
        T=[t for x in N for t in x['the']]
        if len(T)>12:L.append(f'{n}: {len(T)} thẻ, tối đa 12')
        if len(set(T))<len(T):L.append(f'{n}: có thẻ ghi hai lần')
        if any(cong_thuc.co(t) for t in T+[x['ten'] for x in N]):L.append(f'{n}: thẻ và tên nhóm không nhận công thức $...$')
    if k=='dung_sai':
        Y=S.get('y')
        if not isinstance(Y,list) or not 1<=len(Y)<=6 or not all(isinstance(x,list) and len(x)==2 and isinstance(x[0],str) and str(x[1]).lower() in('đúng','sai') for x in Y):L.append(f'{n}: "y" cần 1 đến 6 dòng dạng ["khẳng định", "Đúng"] hoặc ["khẳng định", "Sai"]')
    return L
def tron(L,mam):
    """xáo thứ tự nhưng lần nào dựng cũng ra giống nhau, và không trùng thứ tự đáp án"""
    o=sorted(L,key=lambda x:hashlib.md5((mam+str(x)).encode()).hexdigest());return o[1:]+o[:1] if o==list(L) and len(L)>1 else o
def bai_tap(s,S,t):
    M=s.M;k=S['kieu'];s.giu_bai=True;f,pt=M['than'];px=pt*PX;so=len(s.B.SL)+1 if s not in s.B.SL else s.B.SL.index(s)+1;ma=f'B{so}'
    CH=S['cau_hoi'] if isinstance(S['cau_hoi'],list) else [S['cau_hoi']];LE=s.LE;RE=1080-LE;W_=RE-LE-48;y0=cau_hoi(s,S,CH,LE,t,RE-LE,S.get('_so'))+14;day=536;tren=s.den[1]-8-y0 if s.den else 0;MEP=(min(RE,s.den[0]-12),RE) if s.den else (RE,)      # tren: chỗ phía trên nhân vật; MEP: các mép phải thử lần lượt, mép trái lùi vào đúng bấy nhiêu để bài nằm giữa. Chật quá thì trải hết bề ngang, nhân vật bị che sẽ tự bỏ
    X=[];giay=1.5                       # X: mỗi phần tử một việc phải làm: dict(o=ô đổi màu, bien, dung=[giá trị đúng], trong=giá trị khi chưa làm)
    MAU=dict(Dung=XANH,Sai=DO,Trong=CAM);V0=dict(nen='FFFFFF',vien=M['nhan'],net=1.5,bo=8,bong=False)
    b=nut_kiem(s);cho=[];ve_dap=None;bo_sai=[]      # bo_sai: vật phải về trống sau lượt sai đầu
    if k in('dien','chon','keo_tha'):
        D=[tach(d) for d in S['dong']];O=[x for _,o in D for x in o];nhan=lambda x:max(_cat(x),key=len).lstrip('*') if k!='keo_tha' else x
        w=min(300,max([64]+[width(cong_thuc.phang(nhan(x)),f,True,False,px)+(44 if k=='chon' else 36) for x in O+(S.get('nhieu') or [])*(k=='keo_tha')]));h=42 if k!='keo_tha' else 46
        for d,o in D:
            n0=len(cho);cho+=[(w,h)]*len(o)
        kho=tron(O+list(S.get('nhieu') or []),ma) if k=='keo_tha' else []
        P=[];n0=0
        for d,o in D:P.append(''.join(chr(ord(c)+n0) if '\ue200'<=c<='\ue2ff' else c for c in d));n0+=len(o)
        for R in MEP:
            day=536
            if kho:cot=max(1,min(len(kho),int((2*R-1080-32+14)//(w-8+14))));hang=-(-len(kho)//cot);hk=hang*38+(hang-1)*10+24;day-=hk+12
            co=day-y0;R_=RE;cao,ve,bao=cong_thuc.dan(s,P,W_,f,pt,cho=cho,gian=12)
            if cao+30<=min(co,tren):co=min(co,tren)                  # đủ chỗ phía trên nhân vật thì khung trải hết bề ngang
            elif R<RE:R_=R;cao,ve,bao=cong_thuc.dan(s,P,2*R-1128,f,pt,cho=cho,gian=12)
            if cao+24<=co:break
        L=1080-R;L_=1080-R_;day_nd=536 if kho else y0+min(co,cao+44)
        s.warn+=bao
        if cao+24>co:s.warn.append((f'CHẬT: bài tập thiếu {cao+24-co:.0f}px chiều cao, bớt dòng hoặc bớt chỗ trống',s.ten))
        hc=min(co,cao+44);s.nhom(1,s.the(L_,y0,R_,y0+hc,'FFFFFF'),*ve(L_+24,y0+(hc-cao)/2));VT=ve.vi_tri
        for i,x in enumerate(O):
            l,tt,r,bb=VT[i]
            if k=='dien':
                e=s.the(l,tt,r,bb,**V0);s.trang_thai(e,Hover=(M['nhat'],M['nhan'],2),**MAU);e.set('name',f'O {i+1}');s.mot(giay,e);bv=s.B.bien(ma+f'o{i+1}','text','')
                q=reid(copy.deepcopy(KH['o_nhap']));setloc(q,l,tt,r,bb);z=q.find('bG/defaultFont');z.set('name',f);z.set('sz','%.6f'%(pt*K));q.set('createVarG',bv['g']);u=q.find('trigLst/textEntryTrig');u.set('name',q.get('g'));u.set('copiedG',q.get('g'));u.find('data/other').set('varG',bv['g']);q.set('typeName',bv['name']);q.set('vertAlign','m');s.mot(giay,q)
                X.append(dict(o=e,bien=bv,dung=[v_ for a in _cat(x) for v_ in bien_the(a)],trong=''))
            elif k=='chon':
                bv=s.B.bien(ma+f'o{i+1}','text','');e=s.the(l,tt,r,bb,**V0);m0,w0=len(lib.RONG),len(s.warn);q=s.tb(0,0,r-l-12,'%'+bv['name']+'% ▼',b=True,align='Center');del lib.RONG[m0:],s.warn[w0:];settext(e,q.find('text').text);e.set('vertAlign','m');[e.find('textMargin').set(a,'2') for a in 'ltrb'];s.trang_thai(e,Hover=(M['nhat'],M['nhan'],2),**MAU);e.set('name',f'O {i+1}');s.mot(giay,e)
                q=_cat(x);X.append(dict(o=e,bien=bv,dung=[y[1:] for y in q if y.startswith('*')],trong=''));y=s.lop(f'O {i+1}');y.r.set('modal','false');y.r.set('pause','false');y.am=None;hh=36;H=len(q)*hh+8;yy=bb+4 if bb+4+H<604 else tt-4-H
                nen=s.the(l-4,yy,r+4,yy+H,'FFFFFF',M['nhan'],1.5,bo=8);y.mot(0,nen,False);U=[nen]
                for j,c in enumerate(q):
                    c=c.lstrip('*');z=y.the(l,yy+4+j*hh,r,yy+4+j*hh+hh,'FFFFFF',None,bo=6,bong=False);settext(z,y.tb(0,0,r-l-8,c,align='Center').find('text').text);z.set('vertAlign','m');[z.find('textMargin').set(a,'2') for a in 'ltrb'];z.set('name','Lua chon');y.trang_thai(z,Hover=(M['nhat'],M['nhat'],0));y.bam(z,'bien',bv,c);y.bam(z,'dong_lop',y);y.mot(0,z,False);U.append(z)
                y.ngoai(U);s.bam(e,'hien_lop',y)
            else:
                e=s.the(l,tt,r,bb,**{**V0,'nen':M['nhat']});s.trang_thai(e,**MAU);e.set('name',f'O {i+1}');s.mot(giay,e);X.append(dict(o=e,bien=s.B.bien(ma+f'o{i+1}','num',0),dung=[],trong=0))
        dung_=[next(q[1:] for q in _cat(z) if q.startswith('*')) if k=='chon' else _cat(z)[0] if k=='dien' else z for z in O]
        def ve_dap(y):
            for z,(l,tt,r,bb) in zip(dung_,VT):o_dung(y,l,tt,r,bb,z)
        if kho:
            yk=day+12;s.mot(giay,s.the(L,yk,R,yk+hk,M['nhat'],bong=False));KT=_the_keo(s,kho,w-8,38,yk+12,cot,giay+.5)
            for i,x in enumerate(O):X[i]['dung']=[kho.index(x)+1]
            for j,e in enumerate(KT,1):
                for q in X:s.tha(e,q['o'],q['bien'],j)
            s.keo([(e,X[O.index(x)]['o'] if x in O else None) for e,x in zip(KT,kho)],'cntr',True)
    elif k=='phan_loai':
        N=S['nhom'];T=[(x,j) for j,n in enumerate(N,1) for x in n['the']];kho=tron([x for x,_ in T],ma);nh=dict(T);nhieu_nhat=max(len(n['the']) for n in N);fd,pd=M['dau'];Z=[]
        for R in MEP:
            L=1080-R;ww=(R-L-(len(N)-1)*16)/len(N)
            w=min(ww-20,max(width(cong_thuc.phang(x),f,False,False,px) for x in kho)+30);cot=max(1,int((R-L-32+14)//(w+14)));hang=-(-len(kho)//cot);H1=max(38,max(s.cao(x,w-16) for x in kho)+12);hk=hang*H1+(hang-1)*8+20;yk=day-hk;can=58+(-(-nhieu_nhat//max(1,int((ww-8)//(w+6)))))*(H1+6)+8
            if yk-12-y0>=can:break
        if yk-12-y0<can:s.warn.append((f'CHẬT: bài phân loại thiếu {can-(yk-12-y0):.0f}px chiều cao, bớt thẻ hoặc viết thẻ ngắn hơn',s.ten))
        for j,n in enumerate(N):
            l=L+j*(ww+16);e=s.the(l,y0,l+ww,yk-12,'FFFFFF',M['vien'],2,bong=False);e.set('name',f'Nhom {j+1}');s.mot(1,e);Z.append(e);s.nhom(1,s.the(l+8,y0+6,l+ww-8,y0+50,M['nhan'],bo=16,bong=False),s.tb(l+8,y0+6,ww-16,n['ten'],h=44,va='m',font=fd,pt=pd,b=True,mau='lt1,00',align='Center'))
        s.mot(giay,s.the(L,yk,R,yk+hk,M['nhat'],bong=False));KT=_the_keo(s,kho,w,H1,yk+10,cot,giay+.5,MAU,8)
        for e,x in zip(KT,kho):
            bv=s.B.bien(ma+f'k{len(X)+1}','num',0);X.append(dict(o=e,bien=bv,dung=[nh[x]],trong=0))
            for j,z in enumerate(Z,1):s.tha(e,z,bv,j)
        s.keo([(e,Z[nh[x]-1]) for e,x in zip(KT,kho)],'free',False)
        day_nd=yk-12                     # làm xong thì khay trống, khung giải thích nằm đè lên khay được
        def ve_dap(y):
            for j,n in enumerate(N):
                l=L+j*(ww+16);c=max(1,int((ww-8)//(w+6)));y.mot(0,y.the(l+3,y0+54,l+ww-3,yk-15,'FFFFFF',bong=False),False)
                for i,q in enumerate(n['the']):
                    a,z=divmod(i,c);m=min(c,len(n['the'])-a*c);x0=l+ww/2-(m*w+(m-1)*6)/2+z*(w+6);o_dung(y,x0,y0+60+a*(H1+6),x0+w,y0+60+a*(H1+6)+H1,q)
    else:
        Y=S['y']
        LK='A9D3F5';cs=88;Hd=40            # bảng STT, Khẳng định, Đúng, Sai như template; bấm vào ô để chọn
        for R,d_ in([(RE,min(day,y0+tren))] if s.den else [])+[(r,day) for r in MEP]:
            L=1080-R;xk=L+64;xd=R-2*cs;w=xd-xk;H=[max(s.cao(a,w-32)+18,46) for a,_ in Y]
            if sum(H)+Hd<=d_-y0:day=d_;break
        ho=max(0,min(22,(day-y0-Hd-sum(H))/len(Y)))
        if sum(H)+Hd>day-y0+.5:s.warn.append((f'CHẬT: bài đúng sai thiếu {sum(H)+Hd-day+y0:.0f}px chiều cao, bớt hoặc viết gọn khẳng định',s.ten))
        o=lambda y,l,r,h,chu,nen='FFFFFF',b=True:[y.the(l,y0_,r,y0_+h,nen,LK,1.5,bo=0,bong=False),y.tb(l+4,y0_,r-l-8,chu,h=h,va='m',b=b,align='Center')]
        y0_=y0;s.nhom(1,*[q for a,b_,c in((L,xk,'STT'),(xk,xd,'Khẳng định'),(xd,xd+cs,'Đúng'),(xd+cs,R,'Sai')) for q in o(s,a,b_,Hd,c,'DCEEFF')]);y0_+=Hd;OT=[]
        for i,((a,v),h) in enumerate(zip(Y,H),1):
            h+=ho;s.mot(giay,s.the(L,y0_,xk,y0_+h,'FFFFFF',LK,1.5,bo=0,bong=False));s.mot(giay,s.tb(L+4,y0_,56,str(i),h=h,va='m',b=True,align='Center'))
            e=s.the(xk,y0_,xd,y0_+h,'FFFFFF',LK,1.5,bo=0,bong=False);s.trang_thai(e,**{q:(m[0],LK,1.5) for q,m in MAU.items()});e.set('name',f'Dong {i}');s.mot(giay,e);s.mot(giay,s.tb(xk+16,y0_,w-32,a,h=h,va='m'));bv=s.B.bien(ma+f'y{i}','text','');C=[]
            for j,c in enumerate(('Đúng','Sai')):
                l=xd+j*cs;z=s.the(l,y0_,l+cs,y0_+h,'FFFFFF',LK,1.5,bo=0,bong=False);q=lambda t:[dau(s,t,cs/2-14,h/2-14)]
                s.trang_thai(z,Hover=('EEF6FF',LK,1.5),Chon=('FFFFFF',LK,1.5),Dung=('FFFFFF',LK,1.5),Sai=('FFFFFF',LK,1.5),them=dict(Chon=q('cham'),Dung=q('tich'),Sai=q('cheo')));z.set('name',f'{c} {i}');C.append(z);s.mot(giay,z)
            for j,c in enumerate(('Đúng','Sai')):s.bam(C[j],'bien',bv,c);s.bam(C[j],'doi',C[j],'Chon');s.bam(C[j],'doi',C[1-j],'Normal')
            X.append(dict(o=e,bien=bv,dung=['Đúng' if str(v).lower()=='đúng' else 'Sai'],trong='',cot=C));OT.append((xd+(str(v).lower()!='đúng')*cs,y0_,h));y0_+=h
        day_nd=y0_
        def ve_dap(y):
            for l,t_,h in OT:y.mot(0,y.the(l+1,t_+1,l+cs-1,t_+h-1,XANH[0],bo=0,bong=False),False);y.mot(0,dau(y,'tich',l+cs/2-14,t_+h/2-14),False)
    # ---- kiểm tra
    LD=phan_ung(s,'dung','Correct');LS=phan_ung(s,'Sai','Wrong',S.get('phan_hoi_sai') or 'Đáp án chưa chính xác!');LH=phan_ung(s,'Het luot','Wrong');LT=phan_ung(s,'Chua xong',None,'Em hãy làm hết các chỗ còn trống.')
    LG,LN=loi_giai(s,S,day_nd,ve_dap)
    for q in(LD,LH):q.bam(q.r,'hien_lop',LG,luc='OnEnd')
    s.bam(b,'hien_lop',LN or LG,neu=[(b,True,'Xong')])
    ko=lambda *T:[(b,False,x) for x in T];lam=ko('Rong','Rong2','Xong');dg=[(x['o'],True,'Dung') for x in X]
    for x in X:s.bam(b,'doi',b,'Rong2',neu=[(b,True,'Lan2'),('bien',True,x['bien'],x['trong'])])
    for x in X:s.bam(b,'doi',b,'Rong',neu=ko('Lan2','Rong2','Xong')+[('bien',True,x['bien'],x['trong'])])
    for q in('Rong','Rong2'):
        s.bam(b,'hien_lop',LT,neu=[(b,True,q)])
        for x in X:s.bam(b,'doi',x['o'],'Trong',neu=[(b,True,q),('bien',True,x['bien'],x['trong'])])
    for x in X:LT.bam(LT.r,'doi',x['o'],'Normal',neu=[(x['o'],True,'Trong')],luc='OnEnd')
    for x in X:
        s.bam(b,'doi',x['o'],'Normal',neu=lam)
        for a in x['dung']:s.bam(b,'doi',x['o'],'Dung',neu=lam+[('bien',True,x['bien'],a)])
        s.bam(b,'doi',x['o'],'Sai',neu=lam+[(x['o'],False,'Dung')])
        for z in x.get('cot',[]):
            for q in('Dung','Sai'):s.bam(b,'doi',z,q,neu=[(x['o'],True,q),(z,True,'Chon')])
        if k in('dien','chon','dung_sai'):        # sai lượt đầu: chỗ sai về trống để làm lại, chỗ đúng giữ xanh và khoá. Thẻ kéo thì giữ viền đỏ để kéo ra
            sai=[(x['o'],True,'Sai')]
            for z in x.get('cot',[]):LS.bam(LS.r,'doi',z,'Normal',neu=sai,luc='OnEnd')
            LS.bam(LS.r,'bien',x['bien'],x['trong'],neu=sai,luc='OnEnd');LS.bam(LS.r,'doi',x['o'],'Normal',neu=sai,luc='OnEnd')
    if s.B.diem:s.bam(b,'bien',s.B.diem,5,neu=[(b,True,'Lan2')]+dg,phep='add');s.bam(b,'bien',s.B.diem,10,neu=ko('Lan2','Rong','Rong2','Xong')+dg,phep='add')
    s.bam(b,'hien_lop',LD,neu=lam+dg)
    for x in X:s.bam(b,'hien_lop',LH,neu=[(b,True,'Lan2'),(x['o'],True,'Sai')])
    for x in X:s.bam(b,'hien_lop',LS,neu=ko('Lan2','Rong','Rong2','Xong')+[(x['o'],True,'Sai')])
    s.bam(b,'doi',b,'Xong',neu=lam+dg)
    for x in X:s.bam(b,'doi',b,'Xong',neu=[(b,True,'Lan2'),(x['o'],True,'Sai')])
    for x in X:s.bam(b,'doi',b,'Lan2',neu=ko('Lan2','Rong','Rong2','Xong')+[(x['o'],True,'Sai')])
    s.bam(b,'doi',b,'Normal',neu=[(b,True,'Rong')]);s.bam(b,'doi',b,'Lan2',neu=[(b,True,'Rong2')])
    if k in('dien','chon','dung_sai'):
        for x in X:
            for z in x.get('cot') or [x['o']]:lc=[float(z.find('loc').get(q)) for q in 'ltrb'];s.khoa_bai(*lc,[(x['o'],'Dung')],b,'Khoa o')
    s.khoa_bai(60,y0-6,1020,540,[(b,'Xong')],b);s.mot(giay+1,b);s.khoa_dap_an(60,y0-6,1020,596)
def _the_keo(s,kho,w,h,y,cot,giay,mau=None,gh=10):
    """các thẻ kéo xếp giữa khay"""
    M=s.M;o=[]
    for i,x in enumerate(kho):
        r,c=divmod(i,cot);n=min(cot,len(kho)-r*cot);l=540-(n*w+(n-1)*14)/2+c*(w+14);t=y+r*(h+gh);e=s.the(l,t,l+w,t+h,'FFFFFF',M['nhan'],1.5,bo=8,bong=False)
        settext(e,s.tb(0,0,w-12,cong_thuc.phang(x),align='Center').find('text').text);e.set('vertAlign','m');[e.find('textMargin').set(a,v) for a,v in zip('ltrb','6262')];s.trang_thai(e,Hover=(M['nhat'],M['nhan'],2),**(mau or {}));e.set('name',f'The {i+1}');s.mot(giay,e);o.append(e)
    return o
