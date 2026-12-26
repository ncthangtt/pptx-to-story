"""Gắn tiếng báo đúng, sai vào lớp phản hồi của câu trắc nghiệm trong một file .story đã ghi. Tiếng nằm ở am/dung.mp3 và am/sai.mp3."""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/bo_sua/scripts']
def gan(story,viec,ra):
    """viec: [(số slide, tên lớp, file mp3)]"""
    from story_io import Goi,ds_slide
    from story_vat import them_media,gan_media,do_mp3,tao_am,_dong_bo_media
    with Goi(story) as goi:
        S={s.so:s for s in ds_slide(goi)}
        for i,ten,f in viec:
            b=open(f,'rb').read();g,x=them_media(goi,b,os.path.basename(f));_dong_bo_media(goi,x);p=S[i].part;gan_media(goi,p,g)
            L=next(q for q in goi.sua(p).findall('sldLayerLst/sldLayer') if q.get('name')==ten);e=tao_am('',(1080,608),do_mp3(b)['ms'],g);D=L.find('shapeLst');e.set('zOrder',str(max([int(y.get('zOrder')) for y in D if y.get('zOrder') and not y.get('parentG')] or [-1])+1));D.append(e)
        goi.luu(ra,ghi_de=True)
