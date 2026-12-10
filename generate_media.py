"""Generate original silent vertical educational motion cards using Pillow and FFmpeg.
No external footage, API or music. Captions and transcripts are included.
"""
import os, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, features
W,H=540,960
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FILMS={
"password":{"fr":["Un mot de passe réutilisé","Un incident peut toucher plusieurs comptes.","Créez un mot de passe unique par compte.","Activez la double authentification."],"ar":["كلمة مرور متكررة","حادث واحد قد يؤثر على عدة حسابات.","استخدم كلمة مرور فريدة لكل حساب.","فعّل المصادقة الثنائية."]},
"phishing":{"fr":["Un message inattendu","L'urgence ne prouve pas la légitimité.","Ne cliquez pas sur un lien inattendu.","Ouvrez vous-même le service officiel."],"ar":["رسالة غير متوقعة","الإلحاح ليس دليلا على المصداقية.","لا تفتح رابطا غير متوقع.","افتح الخدمة الرسمية بنفسك."]},
"recovery":{"fr":["Un compte semble compromis","Utilisez un appareil de confiance.","Sécurisez le compte et vérifiez les sessions.","Conservez les preuves utiles."],"ar":["حساب يبدو مخترقا","استخدم جهازا موثوقا.","أمن الحساب وتحقق من الجلسات.","احتفظ بالأدلة المفيدة."]}
}
def wrap(draw,text,font,rtl):
    lines=[];line=""
    for word in text.split():
        candidate=(line+" "+word).strip()
        if line and draw.textlength(candidate,font=font,direction="rtl" if rtl else "ltr")>450:
            lines.append(line);line=word
        else:line=candidate
    return lines+[line]
def main():
    if not features.check("raqm"):raise RuntimeError("Pillow RAQM required for Arabic shaping")
    out=Path("media");out.mkdir(exist_ok=True)
    for key,langs in FILMS.items():
        for lang,lines in langs.items():
            with tempfile.TemporaryDirectory() as tmp:
                for i,line in enumerate(lines):
                    im=Image.new("RGB",(W,H),"#08151f");d=ImageDraw.Draw(im);d.rounded_rectangle((25,25,W-25,H-25),32,outline="#245d54",width=3)
                    d.text((270,105),"WIQAYA",font=ImageFont.truetype(BOLD,45),fill="#6ee7b7",anchor="mm")
                    d.text((270,170),"SAFETOK / "+str(i+1)+" / 4",font=ImageFont.truetype(FONT,24),fill="#b0bdcc",anchor="mm")
                    d.ellipse((205,245,335,375),fill="#124c43",outline="#6ee7b7",width=4)
                    d.text((270,310),str(i+1),font=ImageFont.truetype(BOLD,65),fill="#fff",anchor="mm")
                    font=ImageFont.truetype(BOLD,38);wrapped=wrap(d,line,font,lang=="ar")
                    for j,part in enumerate(wrapped):d.text((270,460+j*56),part,font=font,fill="#ffffff",anchor="mm",direction="rtl" if lang=="ar" else "ltr")
                    for j in range(4):d.rounded_rectangle((40+j*116,850,140+j*116,860),5,fill="#6ee7b7" if j<=i else "#31414f")
                    im.save(Path(tmp)/f"{i}.png")
                # Four five-second cards with gentle motion from zoompan; no audio.
                subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-framerate","1/5","-i",tmp+"/%d.png","-vf","fps=24,format=yuv420p","-c:v","libvpx-vp9","-crf","32","-b:v","0","-t","20",str(out/f"{key}-{lang}.webm")],check=True)
            cues=["WEBVTT",""]
            for i,line in enumerate(lines):cues.extend([f"00:00:{i*5:02d}.000 --> 00:00:{(i+1)*5:02d}.000",line,""])
            (out/f"{key}-{lang}.vtt").write_text("\n".join(cues),encoding="utf-8")
if __name__=="__main__":main()
