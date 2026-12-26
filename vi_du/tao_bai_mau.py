"""Tạo bài mẫu trung tính "Vòng tuần hoàn của nước": ppt.pptx, hinh_anh/, kich_ban.docx, ke_hoach.json.
Dùng để thử công cụ mà không cần tài liệu của đơn vị nào. Giọng đọc mẫu nằm sẵn trong bai_mau/giong/ (giọng máy).
Dùng: python3 vi_du/tao_bai_mau.py <thư mục ra> [môn, ví dụ SH10]. Chép template T_*.story của môn đó vào thư mục ra rồi chạy lam.sh"""
import sys,os,json,shutil
from PIL import Image,ImageDraw
from pptx import Presentation
from pptx.util import Inches,Pt
from docx import Document
R=sys.argv[1];MON=sys.argv[2] if len(sys.argv)>2 else 'DL10';os.makedirs(R+'/hinh_anh',exist_ok=True)
# ---------- ảnh vẽ bằng mã, không lấy của ai
def nen(w=1200,h=800,troi='#CFE8FF',dat='#8CC27A'):
    i=Image.new('RGB',(w,h),troi);d=ImageDraw.Draw(i);d.rectangle((0,h*.72,w,h),fill=dat);return i,d
def may(d,x,y,r,mau='white'):
    for a,b,c in((0,0,1),(-.9,.25,.75),(.9,.25,.8),(.35,-.35,.8)):d.ellipse((x+a*r-c*r,y+b*r-c*r,x+a*r+c*r,y+b*r+c*r),fill=mau)
def luu(i,f):i.save(f'{R}/hinh_anh/{f}')
i,d=nen(dat='#3D8FD1');d.ellipse((900,70,1090,260),fill='#FFC93C')
for x in(220,430,640):
    for y in(300,380,460):d.arc((x,y,x+60,y+90),90,270,fill='#5B7C99',width=10);d.arc((x-30,y+60,x+30,y+130),270,90,fill='#5B7C99',width=10)
luu(i,'slide5_1.png')
i,d=nen();may(d,380,250,120);may(d,800,290,140,'#E6EDF5');luu(i,'slide5_2.png')
i,d=nen(troi='#AFC3D8');may(d,600,220,170,'#76899C')
for x in range(380,860,60):
    for y in(430,520):d.line((x,y,x-18,y+54),fill='#2F75B5',width=9)
luu(i,'slide6_1.png')
i,d=nen();d.polygon([(0,576),(420,180),(760,576)],fill='#7A8F6A');d.polygon([(420,180),(340,256),(500,256)],fill='white');d.line([(470,330),(560,480),(700,590),(900,690),(1200,720)],fill='#2F75B5',width=46,joint='curve');luu(i,'slide6_2.png')
# ---------- PPT: mỗi slide có tiêu đề, chữ, ảnh
P=Presentation();P.slide_width,P.slide_height=Inches(13.333),Inches(7.5)
def hop(s,l,t,w,h,D,pt=20,b=False):
    f=s.shapes.add_textbox(Inches(l),Inches(t),Inches(w),Inches(h)).text_frame;f.word_wrap=True
    for k,x in enumerate(D if isinstance(D,list) else [D]):
        p=f.paragraphs[0] if k==0 else f.add_paragraph();r=p.add_run();r.text=x;r.font.size=Pt(pt);r.font.bold=b
def trang():return P.slides.add_slide(P.slide_layouts[6])
s=trang();hop(s,2,2,9,1,'CHƯƠNG 1. NƯỚC TRÊN TRÁI ĐẤT',28,True);hop(s,2,3.4,9,1,'Bài 1: Vòng tuần hoàn của nước',32,True)
s=trang();hop(s,1,.4,11,.8,'MỤC TIÊU BÀI HỌC',30,True)
MT=['Nêu được các giai đoạn chính của vòng tuần hoàn nước.','Giải thích được vì sao nước trên Trái Đất không mất đi.','Nêu được việc làm giúp tiết kiệm nước.']
for k,x in enumerate(MT):hop(s,1,1.8+k*1.4,11,.9,x)
s=trang();hop(s,1,.4,11,.8,'NỘI DUNG BÀI HỌC',30,True)
for k,x in enumerate(['Các giai đoạn của vòng tuần hoàn','Vai trò của nước']):hop(s,1,1.8+k*1.4,2,.9,f'Phần {"I"*(k+1)}',24,True);hop(s,3.2,1.8+k*1.4,9,.9,x)
s=trang();hop(s,2,2.6,9.3,1.6,'PHẦN I. CÁC GIAI ĐOẠN CỦA VÒNG TUẦN HOÀN',34,True)
def hai(td,A):
    s=trang();hop(s,.6,.3,12,.8,td,28,True)
    for k,(a,x,f,c) in enumerate(A):l=.6+k*6.2;hop(s,l,1.3,5.8,.6,a,24,True);hop(s,l,1.95,5.8,1.2,x);s.shapes.add_picture(f'{R}/hinh_anh/{f}',Inches(l),Inches(3.3),Inches(4.8));hop(s,l,6.55,4.8,.5,c,14)
hai('1. Bốc hơi và ngưng tụ',[('Bốc hơi','Mặt Trời làm nóng nước ở sông, hồ, biển. Nước biến thành hơi và bay lên cao.','slide5_1.png','Nước biển bốc hơi dưới nắng.'),('Ngưng tụ','Lên cao gặp lạnh, hơi nước ngưng tụ thành những hạt nhỏ li ti, tạo thành mây.','slide5_2.png','Mây hình thành trên trời.')])
hai('2. Mưa và dòng chảy',[('Mưa','Các hạt nước trong mây lớn dần rồi rơi xuống thành mưa.','slide6_1.png','Mưa rơi từ đám mây.'),('Dòng chảy','Nước mưa chảy theo sông suối ra biển, một phần thấm xuống đất.','slide6_2.png','Sông chảy từ núi ra biển.')])
s=trang();hop(s,2,2.6,9.3,1.6,'PHẦN II. VAI TRÒ CỦA NƯỚC',34,True)
BG=[['Lĩnh vực','Vai trò của nước','Ví dụ'],['Sinh hoạt','Ăn uống, tắm giặt','Nấu cơm'],['Sản xuất','Tưới cây, làm mát máy','Tưới ruộng lúa'],['Năng lượng','Làm quay tua bin','Nhà máy thuỷ điện']]
s=trang();hop(s,.6,.3,12,.8,'Vai trò của nước trong đời sống',28,True);T=s.shapes.add_table(4,3,Inches(.8),Inches(1.5),Inches(11.6),Inches(3.4)).table
for r,H in enumerate(BG):
    for c,x in enumerate(H):T.cell(r,c).text=x
hop(s,.8,5.4,11.6,.9,'Nước sạch có hạn nên mỗi người cần dùng nước tiết kiệm.')
s=trang();hop(s,.6,.3,12,.8,'TỔNG KẾT',28,True)
TK=['Nước luôn chuyển động giữa mặt đất và bầu trời.','Bốn giai đoạn: bốc hơi, ngưng tụ, mưa, dòng chảy.','Tổng lượng nước trên Trái Đất gần như không đổi.']
for k,x in enumerate(TK):hop(s,1,1.6+k*1.5,11,.9,x)
P.save(R+'/ppt.pptx')
# ---------- kịch bản
LOI=['Chào mừng các em đến với bài một, vòng tuần hoàn của nước.','Mục tiêu bài học. Nêu được các giai đoạn chính của vòng tuần hoàn nước. Giải thích được vì sao nước trên Trái Đất không mất đi. Nêu được việc làm giúp tiết kiệm nước.','Nội dung bài học gồm hai phần. Phần một, các giai đoạn của vòng tuần hoàn. Phần hai, vai trò của nước.','Phần một. Các giai đoạn của vòng tuần hoàn.','Đầu tiên là bốc hơi. Mặt Trời làm nóng nước ở sông, hồ, biển. Nước biến thành hơi và bay lên cao. Tiếp theo là ngưng tụ. Lên cao gặp lạnh, hơi nước ngưng tụ thành những hạt nhỏ li ti, tạo thành mây.','Giai đoạn thứ ba là mưa. Các hạt nước trong mây lớn dần rồi rơi xuống thành mưa. Cuối cùng là dòng chảy. Nước mưa chảy theo sông suối ra biển, một phần thấm xuống đất.','Phần hai. Vai trò của nước.','Bảng sau cho thấy vai trò của nước trong sinh hoạt, sản xuất và năng lượng. Nước sạch có hạn nên mỗi người cần dùng nước tiết kiệm.','Tổng kết. Nước luôn chuyển động giữa mặt đất và bầu trời. Bốn giai đoạn là bốc hơi, ngưng tụ, mưa, dòng chảy. Tổng lượng nước trên Trái Đất gần như không đổi.']
D=Document();T=D.add_table(1,3)
for c,x in zip(T.rows[0].cells,('Slide','Nội dung hiển thị','Lời giảng')):c.text=x
for k,x in enumerate(LOI,1):
    q=T.add_row().cells;q[0].text=str(k);q[1].text='Theo PPT';q[2].text=x
D.save(R+'/kich_ban.docx')
# ---------- kế hoạch viết tay, thêm 2 câu trắc nghiệm và các nút mở bảng nổi (3 thứ này không có trên PPT)
S=[dict(kieu='bia'),dict(kieu='muc_tieu',tieu_de='MỤC TIÊU BÀI HỌC',y=MT),dict(kieu='noi_dung_bai',tieu_de='NỘI DUNG BÀI HỌC',y=[['Phần I','Các giai đoạn của vòng tuần hoàn'],['Phần II','Vai trò của nước']]),
 dict(kieu='phan',tieu_de='PHẦN I. CÁC GIAI ĐOẠN CỦA VÒNG TUẦN HOÀN'),
 dict(kieu='noi_dung',con=True,tieu_de='1. Bốc hơi và ngưng tụ',khoi=[dict(nhan='Bốc hơi',chu='**Mặt Trời** làm nóng nước ở sông, hồ, biển. Nước biến thành hơi và bay lên cao.',anh='slide5_1.png',chu_thich='Nước biển bốc hơi dưới nắng.'),dict(nhan='Ngưng tụ',chu='Lên cao gặp lạnh, hơi nước **ngưng tụ** thành những hạt nhỏ li ti, tạo thành mây.',anh='slide5_2.png',chu_thich='Mây hình thành trên trời.')]),
 dict(kieu='noi_dung',con=True,tieu_de='2. Mưa và dòng chảy',khoi=[dict(nhan='Mưa',chu='Các hạt nước trong mây lớn dần rồi rơi xuống thành mưa.',anh='slide6_1.png',chu_thich='Mưa rơi từ đám mây.'),dict(nhan='Dòng chảy',chu='Nước mưa chảy theo sông suối ra biển, một phần thấm xuống đất.',anh='slide6_2.png',chu_thich='Sông chảy từ núi ra biển.')],
  lop=[dict(nut='Vì sao có mưa đá?',chu='Khi luồng khí bốc lên mạnh, hạt nước bị đẩy lên rất cao và đóng băng trước khi rơi xuống.'),dict(nut='Nước ngầm là gì?',chu='Nước mưa thấm xuống đất, đọng lại trong các lớp đất đá, tạo thành nước ngầm.'),dict(nut='Xem ảnh',tieu_de='Mưa và dòng chảy',anh='slide6_1.png',chu_thich='Mưa rơi xuống đất rồi chảy về sông.')]),
 dict(kieu='phan',tieu_de='PHẦN II. VAI TRÒ CỦA NƯỚC'),
 dict(kieu='noi_dung',con=True,tieu_de='Vai trò của nước trong đời sống',khoi=[dict(bang=BG),dict(chu='Nước sạch có hạn nên mỗi người cần dùng nước **tiết kiệm**.')]),
 dict(kieu='noi_dung',tieu_de='TỔNG KẾT',khoi=[dict(chu=x) for x in TK]),
 dict(kieu='trac_nghiem',ngoai_ppt=True,giong=False,tieu_de='LUYỆN TẬP',ten='Câu 1',cau_hoi='Hơi nước gặp lạnh trên cao thì chuyển thành gì?',dap_an=['Nắng','Những hạt nước nhỏ tạo thành mây','Gió','Nước biển'],dung='B',phan_hoi_dung='Hơi nước gặp lạnh sẽ ngưng tụ thành hạt nước nhỏ, tạo thành mây.'),
 dict(kieu='trac_nghiem',ngoai_ppt=True,giong=False,tieu_de='LUYỆN TẬP',ten='Câu 2',cau_hoi='Những giai đoạn nào thuộc vòng tuần hoàn của nước? (Chọn nhiều đáp án)',dap_an=['Bốc hơi','Ngưng tụ','Động đất','Mưa'],dung=['A','B','D'],phan_hoi_sai='Còn đáp án chưa đúng. Em hãy xem lại bốn giai đoạn đã học.')]
json.dump(dict(ma=MON+'B01',mon=MON,ten='Bài 1: Vòng tuần hoàn của nước',chuong='CHƯƠNG 1. NƯỚC TRÊN TRÁI ĐẤT',slide=S),open(R+'/ke_hoach.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'bai_mau','giong')
if os.path.isdir(G) and os.path.abspath(R+'/giong')!=G:shutil.copytree(G,R+'/giong',dirs_exist_ok=True)
print('Đã tạo',R)
