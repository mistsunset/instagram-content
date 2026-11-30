import asyncio, subprocess, math, wave, struct
from pathlib import Path
import edge_tts
from PIL import Image, ImageDraw, ImageFont
out=Path("media/reels");out.mkdir(parents=True,exist_ok=True)
tmp=Path("/tmp/reel_audio");tmp.mkdir(exist_ok=True)
font=subprocess.check_output(["fc-match","-f","%{file}","Noto Sans CJK KR:style=Bold"],text=True).strip()
def f(s):return ImageFont.truetype(font,s)
scenes=[
("매달 100만원 저축","돈을 모으는데 왜 자산은 늘지 않을까요?",0),
("연간 저축 +1,200만원","매달 백만 원씩 저축하면 일 년에 천이백만 원입니다.",1200),
("투자 평가손실 −500만원","하지만 투자에서 오백만 원의 평가손실이 발생하고,",700),
("대출 소비 −300만원","대출로 삼백만 원을 소비했다면,",400),
("순자산 증가 +400만원","실제 순자산 증가액은 사백만 원입니다.",400),
("총자산 − 총부채 = 순자산","이번 달부터 저축액과 함께 순자산도 기록해 보세요.",0)]
async def main():
    clips=[]
    for i,(title,caption,value) in enumerate(scenes):
        audio=tmp/f"{i}.mp3"
        await edge_tts.Communicate(caption,"ko-KR-SunHiNeural",rate="-5%").save(str(audio))
        duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(audio)]))+0.8
        im=Image.new("RGB",(1080,1920),"#101010");d=ImageDraw.Draw(im)
        d.text((80,210),"쉽고 현실적인 재테크 이야기",font=f(36),fill="#F4F0E6")
        d.rectangle((80,280,1000,286),fill="#555555");d.rectangle((80,280,80+int(920*(i+1)/6),286),fill="#BFFF45")
        size=76
        while d.textlength(title,font=f(size))>920:size-=2
        d.text((80,540),title,font=f(size),fill="#BFFF45")
        if value:
            d.rounded_rectangle((80,850,1000,940),radius=25,fill="#333333")
            d.rounded_rectangle((80,850,80+int(920*value/1200),940),radius=25,fill="#BFFF45")
            d.text((80,1000),f"순자산 변화 +{value:,}만원",font=f(48),fill="#F4F0E6")
        lines=[];line=""
        for word in caption.split():
            if d.textlength(line+" "+word,font=f(48))>880:lines.append(line);line=word
            else:line=(line+" "+word).strip()
        lines.append(line)
        for j,line in enumerate(lines):d.text((80,1250+j*70),line,font=f(48),fill="#F4F0E6")
        d.text((80,1500),"※ 이해를 돕기 위한 가상 사례",font=f(32),fill="#BBBBBB")
        d.text((80,1560),"@mistsunset.lee",font=f(36),fill="#F4F0E6")
        pic=tmp/f"{i}.png";im.save(pic)
        clip=tmp/f"{i}.mp4"
        subprocess.run(["ffmpeg","-y","-loop","1","-i",str(pic),"-i",str(audio),"-af","apad","-t",str(duration),"-r","30","-c:v","libx264","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-ar","44100","-ac","2",str(clip)],check=True)
        clips.append(clip)
    listing=tmp/"list.txt";listing.write_text("".join("file '"+str(c)+"'\n" for c in clips))
    joined=tmp/"joined.mp4";subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(listing),"-c","copy",str(joined)],check=True)
    duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(joined)]))
    music=tmp/"music.wav"
    with wave.open(str(music),"wb") as w:
        w.setparams((1,2,22050,0,"NONE","not compressed"))
        buf=bytearray()
        chords=[(130.81,164.81,196),(110,130.81,164.81),(87.31,130.81,174.61),(98,146.83,196)]
        for n in range(int(duration*22050)):
            t=n/22050;ch=chords[int(t/4)%4];beat=t%0.5
            env=min(1,beat*30)*math.exp(-beat*5)
            v=sum(math.sin(2*math.pi*hz*t) for hz in ch)/3*env
            buf.extend(struct.pack("<h",int(2500*v*min(1,t,duration-t))))
        w.writeframes(buf)
    subprocess.run(["ffmpeg","-y","-i",str(joined),"-i",str(music),"-filter_complex","[1:a]volume=0.45[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","128k","-movflags","+faststart",str(out/"savings-and-assets-audio.mp4")],check=True)
asyncio.run(main())
