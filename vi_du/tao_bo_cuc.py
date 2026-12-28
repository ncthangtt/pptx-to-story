"""Bài thử đủ các bố cục mẫu trong BO_CUC.md, nội dung và hình đều tự viết: python3 vi_du/tao_bo_cuc.py <thư mục mới> <môn>
Chép template của môn vào thư mục đó, đặt tên T_<môn>.story, rồi NHAP=1 bash lam.sh <môn>B01 <thư mục> <kết quả> và mở xem_truoc/ ra xem."""
import json,os,sys
from PIL import Image,ImageDraw
from pptx import Presentation
V,mon=sys.argv[1:3];os.makedirs(V+'/hinh_anh',exist_ok=True)
for i,(w,h) in enumerate([(900,600),(600,600),(500,700),(1200,400)],1):
    im=Image.new('RGB',(w,h),'#BBD7F0');d=ImageDraw.Draw(im);d.polygon([(0,h),(w*.35,h*.35),(w*.7,h)],fill='#5E8FBF');d.polygon([(w*.4,h),(w*.72,h*.5),(w,h)],fill='#7FAE74');d.ellipse((w*.72,h*.1,w*.72+h*.2,h*.3),fill='#F4C64E');im.save(f'{V}/hinh_anh/a{i}.png')
n=lambda ten,mau,*k,**x:dict(kieu='noi_dung',tieu_de=ten,bo_cuc=mau,khoi=list(k),**x)
S=[dict(kieu='bia'),
n('Phân loại chuyển động','phan_loai',dict(bac='chinh',chu='Chuyển động thẳng được chia theo sự thay đổi của **vận tốc**.'),dict(nhan='Thẳng đều',chu='Ví dụ thang cuốn: vận tốc không đổi.'),dict(nhan='Nhanh dần',chu='Xe vừa rời bến chuyển động nhanh dần.'),dict(nhan='Chậm dần',chu='Xe sắp dừng chuyển động chậm dần.')),
n('Vòng tuần hoàn của nước','chu_trinh',dict(nhan='Bốc hơi',chu='Nước ở sông, biển nóng lên và bay hơi.'),dict(nhan='Ngưng tụ',chu='Hơi nước lạnh đi, tạo thành mây.'),dict(nhan='Mưa',chu='Hạt nước đủ nặng thì rơi xuống.'),dict(nhan='Dòng chảy',chu='Nước theo sông, suối trở về biển.')),
n('Các mốc chính (bốn mốc)','dong_thoi_gian',dict(nhan='1945',chu='Mốc thứ nhất, một câu mô tả ngắn về sự kiện.'),dict(nhan='1954',chu='Mốc thứ hai, một câu mô tả ngắn.'),dict(nhan='1975',chu='Mốc thứ ba, câu mô tả dài hơn một chút so với hai mốc trước.'),dict(nhan='1986',chu='Mốc thứ tư, mô tả ngắn.')),
n('Các mốc chính (năm mốc)','dong_thoi_gian',*[dict(nhan=str(1900+20*i),chu='Một câu mô tả ngắn về sự kiện của mốc này.') for i in range(5)]),
n('Định luật II Newton','cong_thuc',dict(chu='Gia tốc của vật tỉ lệ thuận với lực và tỉ lệ nghịch với khối lượng.',trong_tam='$a = F / m$'),dict(nhan='a',chu='Gia tốc của vật (m/s^2^)'),dict(nhan='F',chu='Hợp lực tác dụng lên vật (N)'),dict(nhan='m',chu='Khối lượng của vật (kg)')),
n('Vận dụng','vi_du',dict(nhan='Ví dụ',chu=['Một xe có khối lượng 1 000 kg đang đứng yên thì chịu lực kéo 2 000 N.','Tính gia tốc của xe.']),dict(nhan='Lời giải',chu='Áp dụng định luật II Newton cho xe:'),dict(chu='$a = F / m = 2000 / 1000 = 2$ (m/s^2^)'),dict(ket=True,chu='Vậy gia tốc của xe là **2 m/s^2^**.')),
n('Quy trình tiến hành','buoc',*[dict(chu=x) for x in('Chuẩn bị dụng cụ, kiểm tra nhãn và tình trạng của từng dụng cụ trước khi dùng.','Lắp dụng cụ theo sơ đồ, nhờ giáo viên kiểm tra trước khi đóng điện.','Tiến hành đo ba lần, ghi ngay kết quả vào bảng số liệu.','Tắt nguồn, thu dọn dụng cụ và viết báo cáo.')]),
n('Quy trình có ảnh','buoc',*[dict(chu=x,anh=a) for x,a in(('Rửa sạch mẫu vật rồi để ráo nước.','a1.png'),('Cắt một lát thật mỏng.','a2.png'),('Quan sát mẫu dưới kính hiển vi.','a1.png'))],dict(ket=True,chu='Luôn rửa tay sau khi làm thí nghiệm.')),
n('Trước và sau','truoc_sau',dict(nhom='Nguyên nhân',chu='Rừng đầu nguồn bị chặt phá.'),dict(nhom='Nguyên nhân',chu='Mưa lớn kéo dài nhiều ngày.'),dict(nhom='Kết quả',chu='Lũ quét và sạt lở đất xảy ra thường xuyên hơn.')),
n('Ảnh bẹt','anh_chinh',dict(anh='a4.png',chu_thich='Lát cắt địa hình.'),dict(nhan='Miền núi',chu='Địa hình cao, dốc, chia cắt mạnh.'),dict(nhan='Đồng bằng',chu='Thấp, bằng phẳng, do phù sa bồi đắp.')),
n('Ba ảnh','luoi_anh',*[dict(anh=f'a{i}.png',chu_thich=c) for i,c in((1,'Dãy núi'),(2,'Ngọn đồi'),(3,'Vùng ven biển'))]),
n('Bốn ý ngang hàng','the_y',dict(nhan='Đất',chu='Nơi cây bám rễ.'),dict(nhan='Nước',chu='Hoà tan chất khoáng.'),dict(nhan='Ánh sáng',chu='Cung cấp năng lượng.'),dict(nhan='Không khí',chu='Cho cây hô hấp.')),
n('So sánh hai loại rễ','so_sanh',dict(nhan='Rễ cọc',chu='Có một rễ chính to, các rễ con mọc ra từ rễ chính.'),dict(nhan='Rễ chùm',chu='Nhiều rễ gần bằng nhau, mọc toả ra từ gốc thân.'),dict(ket=True,chu='Cả hai loại rễ đều hút **nước** và **chất khoáng**.')),
n('So sánh theo tiêu chí','ma_tran',*[dict(tieu_chi=a,nhan=b,chu=c) for a,b,c in(('Hình dạng','Rễ cọc','Một rễ chính, nhiều rễ con.'),('Hình dạng','Rễ chùm','Các rễ gần bằng nhau.'),('Ví dụ','Rễ cọc','Cây cải, cây nhãn.'),('Ví dụ','Rễ chùm','Cây lúa, cây hành.'),('Vai trò','Rễ cọc','Đâm sâu, giữ cây vững.'),('Vai trò','Rễ chùm','Toả rộng, giữ đất tốt.'))]),
n('Hai nhóm','nhom',*[dict(nhom=g,nhan=a,chu=c) for g,a,c in(('Nhân tố vô sinh','Ánh sáng','Cung cấp năng lượng.'),('Nhân tố vô sinh','Nhiệt độ','Ảnh hưởng tốc độ sống.'),('Nhân tố vô sinh','Độ ẩm','Giữ nước cho cơ thể.'),('Nhân tố hữu sinh','Con người','Làm thay đổi môi trường.'),('Nhân tố hữu sinh','Sinh vật khác','Cạnh tranh hoặc hỗ trợ.'))]),
n('Tổng kết','hoi_tu',*[dict(nhom=g,chu=c) for g,c in(('Tự nhiên','Khí hậu ôn hoà'),('Tự nhiên','Đất phù sa màu mỡ'),('Con người','Lao động dồi dào'),('Con người','Nhiều kinh nghiệm trồng lúa'))],dict(ket=True,chu=['**Đồng bằng là vùng trồng lúa quan trọng.**','Tự nhiên và con người cùng tạo nên lợi thế.'])),
dict(kieu='phan',tieu_de='PHẦN II. VẬN DỤNG',phu='Phần này gồm hai nội dung chính.',y=[['1','Bài tập'],['2','Liên hệ thực tế']])]
K=dict(ma=mon+'B01',mon=mon,ten='Bài 1: Thử các bố cục mẫu',chuong='',tu_mau={'nhanh dần':'xanh','chậm dần':'cam'},slide=S)
json.dump(K,open(V+'/ke_hoach.json','w',encoding='utf-8'),ensure_ascii=False,indent=1);p=Presentation()
for s in S:
    q=p.slides.add_slide(p.slide_layouts[1]);q.shapes.title.text=s.get('tieu_de') or K['ten'];o=[]
    for b in s.get('khoi') or []:
        for x in dict.fromkeys(b.get(k) for k in('nhom','tieu_chi','nhan','chu_thich','trong_tam')):o+=[x] if x else []
        o+=b['chu'] if isinstance(b.get('chu'),list) else [b['chu']] if b.get('chu') else []
    o+=([s['phu']] if s.get('phu') else [])+[x for y in s.get('y') or [] for x in y];q.placeholders[1].text='\n'.join(dict.fromkeys(o)).replace('**','').replace('^','').replace('$','')
p.save(V+'/ppt.pptx');print('Đã tạo',V,len(S),'slide')
