from PIL import Image, ImageDraw, ImageFont
import subprocess, math
from pathlib import Path
W,H=1080,1920
font=subprocess.check_output(["fc-match","-f","%{file}","Noto Sans CJK KR:style=Bold"],text=True).strip()
def f(s): return ImageFont.truetype(font,s)
scenes=[
("매달 100만원 저축","그런데 왜 자산은\n생각보다 늘지 않을까?",None),
("1년 동안 저축","1,200만원",1200),
("투자 평가손실","−500만원",700),
("대출을 통한 소비","−300만원",400),
("실제 순자산 증가","400만원",400),
("매월 확인하세요","총자산 − 총부채\n= 순자산\n저축액보다 전체 흐름!",None)]
out=Path("media/reels");out.mkdir(parents=True,exist_ok=True)
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pixel_format","rgb24","-video_size","1080x1920","-framerate","30","-i","-","-c:v","libx264","-preset","fast","-crf","23","-pix_fmt","yuv420p","-movflags","+faststart",str(out/"savings-and-assets.mp4")],stdin=subprocess.PIPE)
for idx,(title,body,value) in enumerate(scenes):
    for frame in range(150):
        im=Image.new("RGB",(W,H),"#101010");d=ImageDraw.Draw(im)
        d.text((80,210),"쉽고 현실적인 재테크 이야기",font=f(36),fill="#F4F0E6")
        d.rectangle((80,280,1000,286),fill="#555555")
        d.rectangle((80,280,80+int(920*(idx+frame/150)/6),286),fill="#BFFF45")
        y=530+int(35*max(0,1-frame/15))
        d.text((80,y),title,font=f(65),fill="#BFFF45")
        for j,line in enumerate(body.split("\n")):
            d.text((80,720+j*110),line,font=f(76 if value is not None else 58),fill="#F4F0E6")
        if value is not None:
            prev=[0,0,1200,700,400,0][idx]
            v=prev+(value-prev)*min(1,frame/60)
            d.rounded_rectangle((80,1050,1000,1150),radius=25,fill="#333333")
            if v>0:d.rounded_rectangle((80,1050,80+max(50,int(920*v/1200)),1150),radius=25,fill="#BFFF45")
            d.text((80,1200),f"순자산 변화 +{int(v):,}만원",font=f(42),fill="#F4F0E6")
        d.text((80,1450),"※ 이해를 돕기 위한 가상 사례",font=f(32),fill="#BBBBBB")
        d.text((80,1540),"@mistsunset.lee",font=f(36),fill="#F4F0E6")
        p.stdin.write(im.tobytes())
p.stdin.close()
if p.wait(): raise RuntimeError("ffmpeg failed")
