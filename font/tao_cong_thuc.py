"""Tạo CongThuc-Regular.ttf, CongThuc-Bold.ttf: font đo và font xem trước thay cho Cambria Math (font của Microsoft, không được kèm).
Lấy nét của Caladea rồi nới từng kí tự cho đúng bề rộng Cambria Math. Caladea hẹp hơn nhiều, nhất là dấu toán: dấu = là 0,55 so với 0,74 lần cỡ chữ,
nên ô công thức tính theo Caladea bị thiếu chỗ và Storyline tự ngắt dòng.
Số đo: chữ cái và số theo bề rộng Cambria; dấu toán và chỉ số dưới đo trên ảnh chụp Storyline thật (sai số khoảng 0,02). Có số đo từ chính font thật thì sửa bảng này rồi chạy lại.
Cambria Math không có bản đậm, Storyline tự tô đậm bản thường; bản đậm ở đây lấy số lớn hơn giữa Caladea Bold và bảng."""
import os
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
D=os.path.dirname(os.path.abspath(__file__))
B=dict(zip('abcdefghijklmnopqrstuvwxyz',(488,553,441,555,488,303,494,552,278,266,524,271,832,558,531,556,547,414,430,338,552,504,774,483,504,455)))
B.update(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ',(623,611,563,662,575,537,611,687,324,307,629,537,815,681,653,568,653,621,496,593,648,604,921,571,570,538)))
B.update({c:554 for c in '0123456789'});B.update({' ':220,'.':205,',':205,'(':383,')':383});B.update({c:740 for c in '=+−<>±×÷≤≥≠≈≡'})
TOAN=set('=+−<>±×÷≤≥≠≈≡')
for kieu in('Regular','Bold'):
    f=TTFont(f'{D}/Caladea-{kieu}.ttf');u=f['head'].unitsPerEm;cm=f.getBestCmap();gs=f.getGlyphSet();moi={}
    for c,w in B.items():
        n=cm.get(ord(c))
        if not n or n in moi:continue
        w=round(w*u/1000);cu=f['hmtx'][n][0]
        if w<=cu:continue
        k=w/cu if c in TOAN else 1;g=f['glyf'][n];ym=(g.yMin+g.yMax)/2 if g.numberOfContours else 0
        p=TTGlyphPen(gs);gs[n].draw(TransformPen(p,(k,0,0,k,(w-cu*k)/2,ym*(1-k))));moi[n]=(p.glyph(),w)
    for n,(g,w) in moi.items():
        f['glyf'][n]=g;g.recalcBounds(f['glyf']);f['hmtx'][n]=(w,g.xMin if g.numberOfContours else 0)
    for t in('fpgm','prep','cvt ','gasp','DSIG','kern','GPOS'):
        if t in f:del f[t]
    for r in f['name'].names:
        if r.nameID in(1,4,16):r.string='Cong Thuc'+(' Bold' if r.nameID==4 and kieu=='Bold' else '')
        elif r.nameID==6:r.string='CongThuc-'+kieu
        elif r.nameID==3:r.string='CongThuc '+kieu+' 1'
    f.save(f'{D}/CongThuc-{kieu}.ttf')
