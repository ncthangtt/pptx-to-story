"""Thử công cụ trên máy này bằng bài mẫu trung tính, không cần template hay bài thật: python3 thu_may.py [thư mục giữ kết quả] [bo_cuc]
Thêm chữ bo_cuc thì dựng cả bài 18 slide dùng đủ các bố cục mẫu trong BO_CUC.md.
Dựng một bài 11 slide có giọng, câu hỏi, kéo thả, rồi sửa một chữ trên file .story vừa dựng. Thư mục tạm cố ý có dấu cách và chữ tiếng Việt.
Template ở đây là bài mẫu của Storyline được chỉnh lại cho vừa khung, nên bìa và màu xấu là bình thường."""
import sys,os,re,json,shutil,zipfile
from lxml import etree
from chung import *
ANH='<media g="00000000-0000-4000-8000-000000000001" verG="00000000-0000-4000-8000-000000000002" type="Png" displayName="mau.png" origFile="" source="" useCnt="0" bytes="0" modDT="2026-01-01T00:00:00.0000000+07:00" addDT="2026-01-01T00:00:00.0000000+07:00"><md5Checksum><stream>0</stream><source>0</source></md5Checksum></media>'
def template(ra):
    P=etree.XMLParser(huge_tree=True)
    with zipfile.ZipFile(C+'/bo_sua/assets/bai_mau/template.story') as a,zipfile.ZipFile(ra,'w',zipfile.ZIP_DEFLATED) as b:
        for i in a.infolist():
            d=a.read(i)
            if re.match(r'story/slides/slide\w*\.xml$',i.filename):
                r=etree.fromstring(d,P);nho=1080/1920
                for x in r.iter('loc'):
                    for k in 'ltrb':
                        if x.get(k):x.set(k,'%.6f'%(float(x.get(k))*nho))
                if r.find('navData') is None:r.find('thumb').addprevious(etree.fromstring('<navData prev="false" prevGesture="false" next="false" nextGesture="false" submit="false" default="true" menu="true" res="false" glos="false" notes="false" seek="true" replay="true" play="true" search="false" ltBxClse="true"/>'))
                if r.find('szCalc') is None:r.find('navData').addprevious(etree.fromstring('<szCalc mode="scale" fillA="mc" v="3"><cropRect l="0" t="0" r="0" b="0"/><currSz w="1080" h="608"/><lastSz w="1080" h="608"/></szCalc>'))
                if r.find('tmProps/markers') is None:etree.SubElement(r.find('tmProps'),'markers').set('nextId','0')
                d=etree.tostring(r,encoding='utf-8',xml_declaration=True)
            for f,p in(('story/story.xml','mediaLst/mediaLst'),('story/theme/theme.xml','assetLst/mediaLst')):
                if i.filename==f:r=etree.fromstring(d,P);r.find(p).insert(0,etree.fromstring(ANH));d=etree.tostring(r,encoding='utf-8',xml_declaration=True)      # dòng mẫu để công cụ chép khi thêm ảnh, không dùng thì công cụ tự bỏ
            if i.filename=='story/playerProps.xml':d=d.replace(b'<option name="title_text">',b'<option name="title_text" value="">')
            if i.filename=='[Content_Types].xml' and b'"png"' not in d:d=d.replace(b'<Default ',b'<Default Extension="png" ContentType="image/png"/><Default ',1)
            b.writestr(i,d)
def main(A):
    T=tam()+'/Bài thử (máy này)';K=T+'/cong cu';V=T+'/đầu vào';R=xuoi(A[0]) if A else T+'/kết quả';os.makedirs(V)
    shutil.copytree(C,K,ignore=shutil.ignore_patterns('.git','node_modules','__pycache__'))
    M=json.loads(doc(K+'/mon/mon.json'));q=dict(M['SH10'],vo=dict(bia='',muctieu='2',noidung='2'));[q.pop(k,None) for k in('bongden','logo')];M['SH99']=q;ghi(K+'/mon/mon.json',json.dumps(M,ensure_ascii=False))
    chay(K+'/vi_du/tao_bai_mau.py',V,'SH99',im=True);shutil.copytree(K+'/vi_du/bai_mau/giong',V+'/giong',dirs_exist_ok=True);template(V+'/T_SH99.story')
    os.environ['DE_LEN']='1';ma,chu=chay(K+'/lam.py','SH99B01',V,R,loi=False)
    if ma:raise Dung('chưa dựng được bài mẫu')
    ghi(V+'/viec.json','[{"lam":"thay","slide":2,"tim":"chính","bang":"lớn"}]')
    if chay(K+'/sua.py',R+'/SH99B01.story',R,V+'/viec.json',loi=False)[0]:raise Dung('chưa sửa được file .story')
    if 'bo_cuc' in A[1:]:
        V2=T+'/đầu vào bố cục';chay(K+'/vi_du/tao_bo_cuc.py',V2,'SH99',im=True);shutil.copy(V+'/T_SH99.story',V2);os.environ['NHAP']='1'
        if chay(K+'/lam.py','SH99B01',V2,R+'/bo_cuc',loi=False)[0]:raise Dung('chưa dựng được bài thử bố cục')
    print('MÁY CHẠY ĐƯỢC CÔNG CỤ: dựng, gắn giọng, xuất SCORM, chụp ảnh và sửa đều xong.'+(' Kết quả: '+R if A else ''))
if __name__=='__main__':chinh(main)
