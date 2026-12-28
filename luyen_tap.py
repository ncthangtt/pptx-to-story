"""Phần dùng chung của mọi slide luyện tập, theo Template Luyện tập của đơn vị:
nhân vật ở góc giơ bảng đúng hoặc sai kèm tiếng ngắn (không có bảng thông báo giữa màn hình), đáp án hiện ngay tại chỗ, khung "Giải thích" ở cuối slide."""
import re
from dung import *
import cong_thuc
KH_=HERE+'/khuon/'
XANH=('E6FFC6','068D76',2);DO=('FFDDDD','E73622',2);CAM=('FFF3E5','FF932F',2)      # đúng, sai, chưa làm
def doan(x):return x if isinstance(x,list) else [x] if x else []
def dau(s,ten,l,t,c=28):
    """dấu nhỏ: tich (đúng), cheo (sai), cham (đang chọn), den (biểu tượng giải thích)"""
    m=s.B.anh(KH_+f'luyen_tap_{ten}.png');e=reid(copy.deepcopy(KH['pic']));e.set('assetG',m['g']);setloc(e,l,t,l+c,t+c);e.set('name','Dau '+ten);e.find('altTextGenerationData').set('originalText',{'tich':'Đúng','cheo':'Sai','cham':'Đang chọn','den':'Giải thích'}[ten]);return e
def the_so(x):
    """'Câu 3', 'BÀI 2.' -> '3'. Tiêu đề kiểu này thành thẻ số cam ở góc trái như template"""
    m=re.fullmatch(r'\s*(?:câu|bài)(?:\s+(?:tập|số|hỏi))?\s*(\d{1,2})\s*[.:]?\s*',x or '',re.I);return m[1] if m else None
def cau_hoi(s,S,CH,l,t,w,so=None):
    """dải nhạt chứa câu hỏi in đậm; có số câu thì thêm thẻ số cam. Trả về mép dưới"""
    CH=[c if '$' in c or '**' in c else f'**{c}**' for c in CH]
    if so:
        h=max(s.cao(CH,950)+16,56);f,pt=s.M['dau'];s.nhom(0,s.the(36,8,1054,8+h,s.M['nhat'],bo=10,bong=False,mo=88),s.the(8,4,64,58,'F7931E',bo=10,bong=False),s.tb(8,4,56,so,h=54,va='m',font=f,pt=pt,b=True,mau='lt1,00',align='Center'),s.tb(82,8,954,CH,h=h,va='m'),mo=False);return 8+h
    h=max(s.cao(CH,w-48)+22,54);s.nhom(.5,s.the(l,t,l+w,t+h,s.M['nhat'],bong=False,mo=88),s.tb(l+24,t,w-48,CH,h=h,va='m'));return t+h
def _toi(c):return ''.join('%02X'%int(int(c[i:i+2],16)*.72) for i in(0,2,4))
def nut_kiem(s,chu='KIỂM TRA',xong='BÀI GIẢI'):
    """nút KIỂM TRA có viền đáy đậm. Trạng thái: Normal lượt 1, Lan2 lượt 2, Rong và Rong2 chỉ trong lúc bấm khi chưa làm đủ, Xong đã làm xong"""
    m=s.M.get('nut_kiem') or s.M['nhan'];b=s.nut(440,544,640,589,chu,nen=m);day=s.the(0,4,200,49,_toi(m),bo=21,bong=False);v=(m,m,0);f,pt=s.M['dau']
    q=s.tb(0,0,184,xong,font=f,pt=pt,b=True,mau='lt1,00',align='Center');K=dict(Hover=(m,'FFFFFF',2),Lan2=v,Rong=v,Rong2=v,Xong=v)
    s.trang_thai(b,duoi={k:[day] for k in('Normal',*K)},chu=dict(Xong=q),**K);return b
def phan_ung(s,ten,dang,chu=None):
    """lớp phản ứng ngắn: nhân vật đổi dáng, có tiếng, chặn bấm vài giây rồi tự đóng. dang: Correct, Wrong hoặc None (nhắc làm nốt)"""
    y=s.lop(ten);y.am={'Correct':'dung.mp3','Wrong':'sai.mp3'}.get(dang);y.dang=dang;y.r.set('hideEnd','true')
    if not chu and not s.den:chu={'Correct':'Chính xác!','Wrong':'Đáp án chưa chính xác!'}.get(dang)
    y.dai=max(2300,min(7000,1500+55*len(' '.join(doan(chu))))) if chu else 2300
    if chu:
        P=doan(chu);w=min(780,max(260,max(width(cong_thuc.phang(p),*s.M['than'][:1],True,False,s.M['than'][1]*PX) for p in P)+50));h=max(52,y.cao(P,w-40)+16);t=594-h
        y.nhom(0,y.the(540-w/2,t,540+w/2,594,'FFFFFF',XANH[1] if dang=='Correct' else 'E73622',1.5,bo=22,bong=False),y.tb(540-w/2+20,t,w-40,P,h=h,va='m',align='Center',mau='#'+(XANH[1] if dang=='Correct' else 'E73622')),mo=False)
    return y
def giai_thich(S):
    """lời giải thích người soạn viết ở "phan_hoi_dung"; chỉ là lời khen thì không tính"""
    P=doan(S.get('phan_hoi_dung'));return [] if len(P)==1 and re.fullmatch(r'\W*(chính xác|đúng rồi|chúc mừng( em)?|(em )?(đã )?(trả lời|làm) đúng|giỏi lắm|tốt lắm)\W*',P[0],re.I) else P
def loi_giai(s,S,day,ve=None):
    """lớp hiện khi làm xong. ve(y): vẽ đáp án đúng đè lên chỗ làm bài. Khung giải thích nằm dưới bài; không đủ chỗ thì mở bằng nút BÀI GIẢI.
    Trả về (lớp hiện ngay, lớp mở bằng nút), cái nào không cần thì None"""
    P=giai_thich(S)
    if not P and not ve:return None,None
    R=min(981,s.den[0]-8) if s.den else 981;R=min(R,900) if s.B.diem else R;w=2*R-1080;P=[('' if '**' in P[0][:3] else '**Giải thích:** ')+P[0]]+P[1:] if P else []
    h=max(48,s.cao(P,w-84)+22) if P else 0;vua=600-h>=day+4;Y=[]
    def khung(y,t):y.nhom(0,y.the(1080-R,t,R,t+h,'FFFFFF','FCD253',4,bo=12,bong=False),dau(y,'den',1080-R+16,t+h/2-17,34),y.tb(1080-R+62,t,w-84,P,h=h,va='m'),mo=False)
    def lop(ten):
        y=s.lop(ten);y.am=None;y.dang='Teach';[y.r.set(k,'false') for k in('modal','pause','stop')];return y
    a=b=None
    if ve or vua:
        a=lop('Dap an')
        if ve:ve(a)
        if P and vua:khung(a,600-h)
    if P and not vua:
        b=lop('Giai thich');b.r.set('modal','true')
        if h>480:s.warn.append(('CHẬT TRONG KHUNG GIẢI THÍCH',f'thiếu {h-480:.0f}px'))
        b.mot(0,b.mo_nen(),False);khung(b,max(40,540-h));n=b.nut(440,544,640,592,'ĐÓNG');b.bam(n,'dong_lop',b);b.mot(0,n,False)
    return a,b
def o_dung(y,l,t,r,b,chu,bo=8):
    """ô đáp án đúng nền xanh, đè lên đúng chỗ học sinh làm"""
    y.nhom(0,y.the(l,t,r,b,XANH[0],XANH[1],2,bo=bo,bong=False),y.tb(l+4,t,r-l-8,chu,h=b-t,va='m',align='Center'),mo=False)
