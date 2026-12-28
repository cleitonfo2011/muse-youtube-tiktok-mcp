"""Small offline storyboard renderer. No networking, publishing, AI provider or shell execution."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import re
import shutil
import subprocess
import time
import wave

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
W, H, FPS = 1080, 1920, 24
KINDS = {'question', 'register', 'overview', 'example', 'routine', 'cta'}
Image.MAX_IMAGE_PIXELS = 20_000_000


def validate(project):
    if project.get('schema_version') != 1 or project.get('status') != 'draft':
        raise ValueError('Only explicit version-1 drafts are accepted; publication is not implemented')
    if not re.fullmatch(r'[a-z0-9-]{1,64}', project.get('id', '')):
        raise ValueError('Invalid project id')
    brand = project.get('brand', {})
    for key in ('name', 'tagline', 'url'):
        if not isinstance(brand.get(key), str) or not 1 <= len(brand[key]) <= 80:
            raise ValueError('Invalid brand field')
    if not re.fullmatch(r'[a-z0-9.-]+\.[a-z]{2,}', brand['url']):
        raise ValueError('Display domain only; URLs, paths and scripts are not accepted')
    for key in ('navy', 'green'):
        if not re.fullmatch(r'#[0-9a-fA-F]{6}', brand.get(key, '')):
            raise ValueError('Invalid brand color')
    video = project.get('video', {})
    if (video.get('width'), video.get('height'), video.get('fps')) != (W, H, FPS):
        raise ValueError('This reviewed template supports 1080x1920 at 24 fps only')
    if video.get('minimum_scene_seconds') != 5:
        raise ValueError('Use the reviewed five-second minimum')
    scenes = project.get('scenes')
    if not isinstance(scenes, list) or not 1 <= len(scenes) <= 12:
        raise ValueError('Invalid scene count')
    for scene in scenes:
        if scene.get('kind') not in KINDS:
            raise ValueError('Unknown scene kind')
        for key, maximum in [('title', 100), ('eyebrow', 60), ('description', 200), ('narration', 500)]:
            value = scene.get(key)
            if not isinstance(value, str) or not 1 <= len(value) <= maximum or '\x00' in value:
                raise ValueError('Invalid scene text')
        if scene['kind'] == 'example':
            for key in ('receipts_cents', 'expenses_cents'):
                if type(scene.get(key)) is not int or not 0 <= scene[key] <= 100_000_000:
                    raise ValueError('Example values must be bounded integer cents')
    return project


def load_project(path):
    if path.stat().st_size > 65536:
        raise ValueError('Project exceeds 64 KiB')
    return validate(json.loads(path.read_text(encoding='utf-8-sig')))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def money(cents):
    sign = '-' if cents < 0 else ''
    whole, fraction = divmod(abs(cents), 100)
    return f"{sign}R$ {whole:,}".replace(',', '.') + f',{fraction:02d}'


def wrap(text, font, width):
    lines = []
    for paragraph in text.split('\n'):
        line = ''
        for word in paragraph.split():
            candidate = f'{line} {word}'.strip()
            if font.getlength(candidate) > width:
                if not line or font.getlength(word) > width:
                    raise ValueError('Text cannot fit the reviewed safe area')
                lines.append(line)
                line = word
            else:
                line = candidate
        lines.append(line)
    return lines


class Template:
    def __init__(self, project, logo, font, font_bold):
        self.project = project
        self.navy = project['brand']['navy']
        self.green = project['brand']['green']
        self.fonts = {size: ImageFont.truetype(str(font), size) for size in [24, 28, 32, 36, 40, 42, 48]}
        self.bold = {size: ImageFont.truetype(str(font_bold), size) for size in [28, 32, 36, 40, 48, 56, 64, 76, 84, 96]}
        with Image.open(logo) as source:
            self.logo = source.convert('RGBA')
        self.logo.thumbnail((100, 100), Image.Resampling.LANCZOS)
        self.cache = [self.scene(index) for index in range(len(project['scenes']))]

    def text(self, draw, text, xy, font, fill, width=920, spacing=1.2, max_lines=5):
        lines = wrap(text, font, width)
        if len(lines) > max_lines:
            raise ValueError('Text exceeds reviewed line count')
        x, y = xy
        step = round(font.size * spacing)
        for line in lines:
            draw.text((x, y), line, font=font, fill=fill)
            y += step
        return y

    def scene(self, index):
        scene = self.project['scenes'][index]
        dark = scene['kind'] in {'question', 'cta'}
        ink, muted = ('#FFFFFF', '#CAE1DC') if dark else (self.navy, '#546B78')
        background = Image.new('RGB', (W, H), self.navy if dark else '#F1F6F4')
        d = ImageDraw.Draw(background)
        d.ellipse((620, -230, 1390, 540), fill='#103C4F' if dark else '#E4EFE9')
        d.ellipse((-320, 1430, 440, 2190), fill='#103C4F' if dark else '#E4EFE9')
        d.rounded_rectangle((72, 104, 176, 208), radius=26, fill='white')
        background.paste(self.logo, (74, 106), self.logo)
        d.text((204, 120), self.project['brand']['name'].upper(), font=self.bold[32], fill=ink)
        d.text((204, 165), 'CONFIANÇA PARA CRESCER', font=self.fonts[24], fill=muted)
        d.rounded_rectangle((72, 270, 1008, 328), radius=20, fill='#175742' if dark else '#DFEDE5')
        d.text((96, 282), scene['eyebrow'], font=self.bold[28], fill='#D8F1E1' if dark else self.green)
        self.text(d, scene['title'], (72, 375), self.bold[76], ink, spacing=1.13, max_lines=3)
        self.text(d, scene['description'], (76, 590), self.fonts[40], muted, max_lines=3)

        card = Image.new('RGBA', (W, 700))
        c = ImageDraw.Draw(card)
        c.rounded_rectangle((90, 35, 1008, 655), radius=46, fill=(0, 0, 0, 15))
        c.rounded_rectangle((72, 18, 994, 638), radius=46, fill='white')
        c.text((118, 66), 'VISÃO ILUSTRATIVA', font=self.bold[28], fill=self.green)
        if scene['kind'] == 'question':
            c.text((118, 150), 'Seu negócio merece', font=self.bold[48], fill=self.navy)
            c.text((118, 218), 'mais clareza.', font=self.bold[64], fill=self.navy)
            c.line((120, 375, 920, 375), fill='#E5EEEA', width=3)
            for y, label in [(420, 'O que entrou'), (505, 'O que saiu')]:
                c.ellipse((122, y, 155, y+33), fill='#D8F1E1')
                c.text((185, y-10), label, font=self.fonts[42], fill=self.navy)
                c.rounded_rectangle((710, y, 900, y+24), radius=12, fill='#E5EEEA')
        elif scene['kind'] == 'register':
            c.text((118, 135), 'Registros do dia', font=self.bold[48], fill=self.navy)
            for y, label, detail, color in [(260, 'Receitas', 'O que entrou', '#158343'), (420, 'Despesas', 'O que saiu', '#AC4B35')]:
                c.rounded_rectangle((118, y, 948, y+132), radius=26, fill='#F1F6F4')
                c.rounded_rectangle((148, y+28, 220, y+100), radius=20, fill=color)
                c.line((168, y+64, 200, y+64), fill='white', width=5)
                if label == 'Receitas': c.line((184, y+48, 184, y+80), fill='white', width=5)
                c.text((250, y+15), label, font=self.bold[40], fill=self.navy)
                c.text((250, y+72), detail, font=self.fonts[32], fill='#546B78')
        elif scene['kind'] == 'overview':
            c.text((118, 135), 'Evolução financeira', font=self.bold[48], fill=self.navy)
            for i, height in enumerate([140, 195, 155, 255, 210, 315]):
                x = 142 + i*128
                c.rounded_rectangle((x, 535-height, x+76, 535), radius=14, fill=self.green if i==5 else '#BBDCCA')
            c.text((118, 565), 'Gráfico ilustrativo · sem dados de clientes', font=self.fonts[28], fill='#546B78')
        elif scene['kind'] == 'example':
            receipts, expenses = scene['receipts_cents'], scene['expenses_cents']
            for y, label, value in [(145, 'Entradas', receipts), (245, 'Saídas', expenses)]:
                c.text((118, y), label, font=self.fonts[40], fill='#546B78')
                c.text((560, y), money(value), font=self.bold[40], fill=self.navy)
            c.rounded_rectangle((118, 350, 948, 540), radius=28, fill='#E5F3E9')
            c.text((150, 375), 'Saldo deste exemplo', font=self.fonts[36], fill=self.green)
            c.text((150, 430), money(receipts-expenses), font=self.bold[76], fill=self.green)
            c.text((118, 575), 'Exemplo fictício · não é uma previsão de lucro', font=self.fonts[28], fill='#546B78')
        elif scene['kind'] == 'routine':
            for i, label in enumerate(['Registre o dia', 'Acompanhe os números', 'Decida com clareza']):
                y=142+i*145
                c.ellipse((120, y, 190, y+70), fill='#E5F3E9')
                c.line((140,y+35,151,y+47,174,y+22),fill=self.green,width=7)
                c.text((225,y+4),label,font=self.bold[40],fill=self.navy)
        else:
            c.text((118, 150), 'Conheça o aplicativo', font=self.bold[56], fill=self.navy)
            self.text(c, self.project['brand']['url'], (118, 267), self.bold[40], self.green, width=815, max_lines=2)
            c.rounded_rectangle((118, 418, 948, 540), radius=30, fill=self.green)
            c.text((238, 447), 'Explore o MEI Sem Erros', font=self.bold[36], fill='white')
        return background, card

    def frame(self, index, local_time, progress):
        background, card = self.cache[index]
        im = background.copy().convert('RGBA')
        ease = 1-(1-min(1, local_time/.65))**3
        y = 795 + round((1-ease)*80 + math.sin(local_time*1.7)*4)
        im.alpha_composite(card, (0, y))
        d=ImageDraw.Draw(im)
        # Captions stay inside a central safe area, away from the bottom app controls.
        narration = self.project['scenes'][index]['narration']
        lines=wrap(narration,self.fonts[36],864)
        if len(lines)>4: raise ValueError('Caption exceeds safe area')
        d.rounded_rectangle((72, 1520, 1008, 1520+len(lines)*48+44),radius=24,fill=self.navy)
        self.text(d,narration,(108,1540),self.fonts[36],'white',width=864,spacing=1.3,max_lines=4)
        d.text((76, 1790), 'PRÉVIA EXPERIMENTAL · NÃO PUBLICADA', font=self.fonts[24], fill='#B7D2C6' if index in (0,len(self.cache)-1) else '#546B78')
        d.rounded_rectangle((76, 1840, 1004, 1848),radius=4,fill='#A9C5B7')
        d.rounded_rectangle((76,1840,max(84,76+round(928*progress)),1848),radius=4,fill=self.green)
        return im.convert('RGB')


def audio_plan(directory, count):
    entries=[]
    params=None
    for index in range(count):
        file=directory/f'scene-{index+1:02}.wav'
        with wave.open(str(file),'rb') as wav:
            current=(wav.getnchannels(),wav.getsampwidth(),wav.getframerate(),wav.getcomptype())
            if current[0:2]!=(1,2) or current[2] not in (16000,22050,44100,48000) or current[3]!='NONE':
                raise ValueError('Use reviewed uncompressed mono 16-bit WAV')
            if params and current!=params: raise ValueError('All scene audio formats must match')
            params=current
            duration=wav.getnframes()/wav.getframerate()
            if not .1<duration<15: raise ValueError('Invalid narration duration')
            frames=math.ceil(max(5,duration+.65)*FPS)
            entries.append((file,frames))
    return params,entries


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('project','output','logo','font','font-bold'): parser.add_argument('--'+key,type=pathlib.Path,required=True)
    parser.add_argument('--audio-dir',type=pathlib.Path)
    parser.add_argument('--stills-only',action='store_true')
    args=parser.parse_args()
    project=load_project(args.project)
    output=args.output.resolve()
    if output==ROOT or ROOT in output.parents or output.exists():
        raise ValueError('Use a new output directory outside the public repository')
    ffmpeg=shutil.which('ffmpeg')
    if not ffmpeg: raise RuntimeError('Use the existing reviewed FFmpeg; no installation fallback')
    template=Template(project,args.logo,args.font,args.font_bold)
    plan=[(None,5*FPS) for _ in project['scenes']]
    params=None
    if args.audio_dir: params,plan=audio_plan(args.audio_dir,len(project['scenes']))
    if sum(n for _,n in plan)/FPS>120: raise ValueError('Video exceeds 120-second local limit')
    output.mkdir(parents=True)
    for i in range(len(project['scenes'])):
        template.frame(i,2,(i+.5)/len(plan)).save(output/f'scene-{i+1:02}.png')
    sheet=Image.new('RGB',(1080,math.ceil(len(plan)/3)*640),'#DFEDE5')
    for i in range(len(project['scenes'])):
        thumb=template.frame(i,2,(i+.5)/len(plan)).resize((360,640),Image.Resampling.LANCZOS)
        sheet.paste(thumb,((i%3)*360,(i//3)*640))
    sheet.save(output/'storyboard.jpg',quality=92)
    if args.stills_only:
        print(json.dumps({'status':'stills_ready','output':str(output)}));return
    started=time.perf_counter()
    silent=output/'picture.mp4'
    command=[ffmpeg,'-hide_banner','-loglevel','error','-nostdin','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','21','-threads','2','-pix_fmt','yuv420p','-movflags','+faststart',str(silent)]
    total=sum(frames for _,frames in plan)
    with (output/'render-errors.log').open('wb') as errors:
        proc=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=errors)
        try:
            completed=0
            for i,(_,frames) in enumerate(plan):
                for frame in range(frames):
                    if time.perf_counter()-started>240: raise TimeoutError('Local rendering time limit')
                    proc.stdin.write(template.frame(i,frame/FPS,(completed+frame+1)/total).tobytes())
                completed+=frames
                print(f'Scene {i+1}/{len(plan)} rendered',flush=True)
            proc.stdin.close()
            if proc.wait(timeout=45): raise RuntimeError('FFmpeg failed; inspect local render-errors.log')
        except BaseException:
            proc.kill();proc.wait();raise
    final=output/'mei-sem-erros-experimental.mp4'
    if args.audio_dir:
        combined=output/'narration.wav'
        with wave.open(str(combined),'wb') as target:
            target.setnchannels(params[0]);target.setsampwidth(params[1]);target.setframerate(params[2])
            for file,frames in plan:
                with wave.open(str(file),'rb') as source: data=source.readframes(source.getnframes())
                prefix=b'\x00'*round(params[2]*.15)*2
                desired=round(frames/FPS*params[2])*2
                target.writeframes(prefix+data+b'\x00'*max(0,desired-len(prefix)-len(data)))
        subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-nostdin','-i',str(silent),'-i',str(combined),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-b:a','128k','-ar','44100','-t',str(total/FPS),'-movflags','+faststart',str(final)],check=True,timeout=60)
        silent.unlink()
    else: silent.rename(final)
    def stamp(seconds):
        ms=round(seconds*1000);s,ms=divmod(ms,1000);m,s=divmod(s,60);h,m=divmod(m,60)
        return f'{h:02}:{m:02}:{s:02},{ms:03}'
    subtitles=[];cursor=0
    for i,(_,frames) in enumerate(plan):
        subtitles.append(f"{i+1}\n{stamp(cursor/FPS)} --> {stamp((cursor+frames)/FPS)}\n{project['scenes'][i]['narration']}\n")
        cursor+=frames
    (output/'captions.srt').write_text('\n'.join(subtitles),encoding='utf-8')
    manifest={'id':project['id'],'status':'draft','publication_allowed':False,'external_calls':0,'music':None,
              'duration_seconds':total/FPS,'render_seconds':round(time.perf_counter()-started,3),
              'format':{'width':W,'height':H,'fps':FPS},'audio':'local Windows SAPI' if args.audio_dir else None,
              'input_sha256':sha(args.project),'logo_sha256':sha(args.logo),
              'files':{p.name:sha(p) for p in output.iterdir() if p.is_file() and p.suffix in ('.mp4','.srt','.png','.jpg','.wav')}}
    (output/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'status':'draft_ready','seconds':total/FPS,'file':str(final),'render_seconds':manifest['render_seconds']}))


if __name__=='__main__': main()
