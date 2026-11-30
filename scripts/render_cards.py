from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json, subprocess, sys
data=json.loads(Path(sys.argv[1]).read_text())
out=Path("media")/Path(sys.argv[1]).stem
out.mkdir(parents=True,exist_ok=True)
font=subprocess.check_output(["fc-match","-f","%{file}","Noto Sans CJK KR:style=Bold"],text=True).strip()
def f(n): return ImageFont.truetype(font,n)
for i,card in enumerate(data,1):
    im=Image.new("RGB",(1080,1350),"#101010")
    d=ImageDraw.Draw(im)
    d.text((80,80),"쉽고 현실적인 재테크 이야기",font=f(32),fill="#F4F0E6")
    d.text((1000,80),f"{i}/{len(data)}",font=f(32),fill="#BFFF45",anchor="ra")
    d.line((80,145,1000,145),fill="#BFFF45",width=3)
    y=300
    for line in card["title"].split("\n"):
        size=76
        while d.textlength(line,font=f(size))>920 and size>24: size-=2
        d.text((80,y),line,font=f(size),fill="#BFFF45")
        y+=size+30
    y+=65
    for line in card.get("body","").split("\n"):
        size=44
        while d.textlength(line,font=f(size))>920 and size>20: size-=2
        d.text((80,y),line,font=f(size),fill="#F4F0E6")
        y+=size+25
    if y>1190: raise ValueError("Card text too long")
    d.line((80,1210,1000,1210),fill="#555555",width=2)
    d.text((80,1250),"@mistsunset.lee",font=f(32),fill="#F4F0E6")
    im.save(out/f"{i:02}.jpg",quality=95)
