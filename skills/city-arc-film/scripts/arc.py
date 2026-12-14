#!/usr/bin/env python3
"""Local city montage tools. No network, package installation or model API."""
import argparse, base64, hashlib, html, json, math, os, shutil
import subprocess as sp
import sys, tempfile, array
import runtime
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent

if __name__ == '__main__' and runtime.PYTHON.is_file() and Path(sys.prefix).resolve() != runtime.VENV.resolve():
    sys.exit(sp.call([str(runtime.PYTHON), str(Path(__file__).resolve()), *sys.argv[1:]]))

FX="none coast-left bronze fog dew city-water sunset memorial dust dust sea-top dust lake gorge smoke dust river sea-center golden-water specks specks steam specks steam steam specks steam dust spray specks rocks dusk lanterns dawn coast-right".split()
TONES='ink ivory inkGlow inkEN ivoryEN shadow shadowCN'.split()
ROLES={'scene':0,'lead':5,'title':7}

def require(ok,why):
    if not ok: raise ValueError(why)

def run(*args,cwd=None):
    return sp.check_output([str(x) for x in args],cwd=cwd)

def ff(*args):
    return [runtime.ffmpeg(),'-nostdin','-v','error','-xerror',*map(str,args)]

def save(p,txt):
    with p.open('x',encoding='utf-8') as out: out.write(txt)

def stamp(frame):
    ms=round(frame*1000/30)
    return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'

DEFAULT=ROOT/'assets/huludao-20s.wav'

def rhythm(n,total,original):
    ref=json.loads((ROOT/'references/huludao.json').read_text(encoding='utf-8'))['shots']
    require(2<=n<=500 and 2*n<=total<=108000,'镜数或时长无效')
    if original and n==34 and total==600: lens=[s['frames'] for s in ref]
    else:
        weight=[1.0]*n
        if n>=8: weight[:3]=[2.6,2.4,2.1]
        weight[-2:]=[2.7,5.8] if n>=8 else [1.2,2]
        cuts=[2*i+round((total-2*n)*sum(weight[:i])/sum(weight)) for i in range(n+1)]
        lens=[b-a for a,b in zip(cuts,cuts[1:])]
    return lens

def onsets(music,total):
    # 10 ms RMS attacks in two bands. A local increase matters more than loudness.
    raw=run(*ff('-i',music,'-map','0:a:0','-t',total/30,'-ac',1,'-ar',8000,'-f','s16le','pipe:1'))
    samples=array.array('h',raw)
    if sys.byteorder!='little': samples.byteswap()
    require(len(samples)>=round(total*8000/30)-2,'音频短于成片，请调整选段或时长')
    energy=[(0,0)]
    for i in range(0,len(samples)-79,80):
        block=samples[i:i+80]
        energy.append((math.sqrt(sum(x*x for x in block)/80),
                       math.sqrt(sum((x-y)**2 for x,y in zip(block,block[1:]))/79)))
    strength=[]
    for i in range(1,len(energy)):
        prev=energy[max(0,i-5):i]
        strength.append(sum(max(0,math.log((40+x)/(40+sum(b)/len(b))))
                            for x,b in zip(energy[i],zip(*prev))))
    peaks={}
    for i,v in enumerate(strength):
        if v>.22 and v==max(strength[max(i-5,0):i+6]):
            f=round(i*.3)
            if 0<f<total: peaks[f]=max(peaks.get(f,0),v)
    return peaks

def align(lens,peaks):
    # Dynamic programming balances attacks against cut spacing and title hold.
    if not peaks:
        print('未检出清晰重音，保留节奏草案，需试听后手动定切点。')
        return lens
    scale=sorted(peaks.values())[int(.85*len(peaks))]
    target=0
    costs={0:0}
    parents=[]
    for i,duration in enumerate(lens):
        target+=duration
        window=min(30,max(3,round(.7*duration)))
        options={target}
        if i<len(lens)-1:
            options.update(f for f in range(target-window,target+window+1) if f in peaks)
        prev={}; next_cost={}
        minimum=max(2,round(.55*duration))
        if i==len(lens)-1: minimum=max(minimum,min(60,duration))
        for f in sorted(options):
            allowed=[(c+((f-g-duration)/duration)**2,g) for g,c in costs.items() if f-g>=minimum]
            if not allowed: continue
            cost,prev[f]=min(allowed)
            next_cost[f]=cost+.45*((f-target)/window)**2-min(1.2,peaks.get(f,0)/scale)
        parents.append(prev)
        costs=next_cost
    cuts=[target]
    for prev in reversed(parents): cuts.append(prev[cuts[-1]])
    cuts.reverse()
    print(f'按上传音乐生成卡点草案，{sum(f in peaks for f in cuts[1:-1])}/{len(lens)-1} 个切点对齐检测到的起音。请试听复核。')
    return [b-a for a,b in zip(cuts,cuts[1:])]

def soundtrack(a,lens):
    folder=a.plan.parent
    total=sum(lens)
    if a.silent: return '',lens
    if not a.audio:
        require(DEFAULT.is_file(),'缺少内置配乐 assets/huludao-20s.wav，请恢复完整技能包或指定 --audio')
        src=DEFAULT
        print('默认使用《山海之间，葫芦岛》定稿 BGM。可上传自己的音乐重新卡点。')
        require(total<=600, '内置音乐仅 20 秒，请使用 --audio 或 --silent')
        name=src.name
    else:
        src=a.audio.resolve()
        require(src.is_file(),'未找到指定配乐 '+str(src))
        lens=align(lens,onsets(src,total))
        name='bgm-'+hashlib.sha256(src.read_bytes()).hexdigest()[:16]+src.suffix
    dst=folder/name
    if dst.exists():
        require(dst.is_file() and dst.read_bytes()==src.read_bytes(),'项目下有同名不同内容的配乐，请先改名')
    else:
        with src.open('rb') as inp,dst.open('xb') as out: shutil.copyfileobj(inp,out)
    return name,lens

def retime(a):
    require(a.audio or a.default_bgm or a.silent,'请指定 --audio 上传配乐路径或 --default-bgm 恢复原曲')
    require(a.out and a.out.parent.resolve()==a.plan.parent.resolve() and not a.out.exists(),
            '请用 --out 指定原项目同目录下的新 JSON 文件名')
    data=json.loads(a.plan.read_text(encoding='utf-8-sig'))
    rows=data['shots']
    lens=rhythm(len(rows),sum(s['frames'] for s in rows),not a.audio)
    data['audio'],lens=soundtrack(a,lens)
    for row,length in zip(rows,lens): row['frames']=length
    save(a.out,json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print(a.out)

def init(a):
    n=a.count; total=round(a.seconds*30)
    lens=rhythm(n,total,not a.audio)
    require(not a.plan.exists(),'项目已存在，请使用新文件名')
    a.plan.parent.mkdir(parents=True,exist_ok=True)
    audio,lens=soundtrack(a,lens)
    data=dict(title=a.title,audio=audio,shots=[])
    for i,t in enumerate(lens,1):
        data['shots'].append(dict(image=f'images/{i:02}.png',frames=t,cn='这里是' if i==n-1 else '',
            en='THIS IS' if i==n-1 else '',role='title' if i==n else 'lead' if i==n-1 else 'scene',
            tone='ivory',effect='none'))
    save(a.plan,json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    (a.plan.parent/'images').mkdir(exist_ok=True)
    print(a.plan)

def load(plan):
    data=json.loads(plan.read_text(encoding='utf-8-sig'))
    rows=data['shots']
    require(isinstance(rows,list) and 2<=len(rows)<=500 and data['title'].strip(),'缺少片名或分镜')
    keys=set(); total=0
    for i,s in enumerate(rows,1):
        prefix=f'第 {i} 镜 '
        f=s['frames']
        require(type(f)==int and f>=2,prefix+'帧数至少为 2')
        total+=f
        require(total<=108000,'超出本工具的短片时长范围')
        for k,limit in [('cn',18),('en',72)]:
            v=s[k].strip()
            require(v.isprintable() and v and len(v)<=limit and not any(c in v for c in '|\r\n') and v.count('·')<=1,prefix+'检查 '+k)
            if '·' in v:
                halves=[x.strip() for x in v.split('·')]
                require(all(halves),prefix+'分隔点两侧均需有字')
                v=' · '.join(halves)
            s[k]=v.upper() if k=='en' else v
        require(s.get('tone','ivory') in TONES and s.get('effect','none') in FX and s.get('role','scene') in ROLES,prefix+'检查 tone/effect/role')
        z=s.get('zoom',0); seed=s.get('seed',i)
        require(isinstance(z,(int,float)) and abs(z)<=.12 and type(seed)==int and 0<=seed<1000000,prefix+'检查 zoom/seed')
        src=(plan.parent/s['image']).resolve()
        require(src.is_relative_to(plan.parent.resolve()) and src.is_file(), prefix+'请在项目内提供底图 '+str(src))
        key=str(s.get('key',s['image']))
        require(key not in keys,prefix+'重复的素材标识。如有意复用，请指定不同 key')
        keys.add(key)
        s['source']=src
        s['uid']=hashlib.sha256(key.encode()).hexdigest()[:20]
        s['start']=total-f
    return data,total

def review(data,folder):
    pics=[]
    for i,s in enumerate(data['shots'],1):
        pic=dict(key=s['uid'],n=f'{i:02}',name=s['cn'],en=s['en'],revised=bool(s.get('revised')))
        for tag,w,q in [('thumb',512,3),('img',1600,2)]:
            jpg=run(*ff('-i',s['source'],'-vf',f'scale=min({w}\\,iw):-2','-frames:v',1,'-q:v',q,'-c:v','mjpeg','-f','image2pipe','pipe:1'))
            pic[tag]=base64.b64encode(jpg).decode()
        pics.append(pic)
    src=(ROOT/'assets/review.html').read_text(encoding='utf-8')
    key=hashlib.sha256(str(data.get('project',data['title'])).encode()).hexdigest()
    src=src.replace('__KEY__',key).replace('__COUNT__',str(len(pics))).replace('__TITLE__',html.escape(data['title']))
    save(folder/'审图.html',src.replace('__PICTURES__',json.dumps(pics,ensure_ascii=False).replace('<','\\u003c')))

def prepare(rows,tmp,folder,engine):
    from picture import plate, label
    fonts=runtime.fonts()
    (tmp/'rgb').mkdir(); (tmp/'labels').mkdir()
    commands=[]; subs=[]
    for i,s in enumerate(rows,1):
        image=plate(s['source'])
        (tmp/f'rgb/{i}.rgb').write_bytes(image.tobytes())
        (tmp/f'labels/{i}.rgba').write_bytes(label(s,fonts).tobytes())
        role=s.get('role','scene')
        commands.append(' '.join(map(str,[s['frames'],FX.index(s.get('effect','none')),s.get('seed',i),ROLES[role],float(s.get('zoom',0))])))
        subs.append(f"{i}\n{stamp(s['start'])} --> {stamp(s['start']+s['frames'])}\n{s['cn']}\n{s['en']}\n\n")
    if engine=='native':
        compiler=shutil.which('clang++') or shutil.which('g++')
        require(compiler, 'Native effects require clang++ or g++. Use --engine portable instead.')
        run(compiler,'-O3','-std=c++17',HERE/'motion.cpp','-o',tmp/'film.exe')
    save(folder/'双语字幕.srt','\ufeff'+''.join(subs).rstrip()+'\n')
    save(tmp/'shots','\n'.join(commands)+'\n')

def encode(tmp,folder,n,total,music,mode,engine):
    cmd=ff('-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',30,'-i','pipe:0')
    if mode=='preview':
        cols=min(4,n)
        target=folder/'带字总览.jpg'
        cmd+=['-vf',f'scale=480:270,tile={cols}x{math.ceil(n/cols)}:nb_frames={n}:padding=4:color=0x102026','-frames:v','1','-q:v','2']
    else:
        target=folder/('无字版.mp4' if mode=='clean' else '正片.mp4')
        if music:
            cmd+=['-i',str(music),'-map','0:v:0','-map','1:a:0','-af','apad','-c:a','aac','-b:a','320k']
        cmd+=['-t',f'{total/30:.8f}','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-crf','14','-preset','fast','-threads','6','-g','60','-profile:v','high','-movflags','+faststart']
    require(not target.exists(),'输出已存在 '+str(target))
    renderer=[tmp/'film.exe'] if engine=='native' else [sys.executable, HERE/'picture.py']
    with (tmp/'shots').open('rb') as inp, sp.Popen([*renderer,mode],cwd=tmp,stdin=inp,stdout=sp.PIPE) as proc:
        try: sp.run(cmd+[str(target)],stdin=proc.stdout,check=True)
        finally: proc.stdout.close()
        require(proc.wait()==0,'画面合成失败')
    if mode!='preview':
        args=['-i',target,'-map','0:v:0']
        if music:
            args+=['-map','0:a:0']
        report=run(*ff(*args,'-progress','pipe:1','-f','null','-')).decode()
        frames=[int(v.split('=')[1]) for v in report.splitlines() if v.startswith('frame=')]
        require(frames and frames[-1]==total,'视频帧数异常')
    print(target,flush=True)

def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure') and not stream.isatty():
            stream.reconfigure(encoding='utf-8')
    p=argparse.ArgumentParser()
    p.add_argument('--engine',choices=['auto','native','portable'],default='auto')
    p.add_argument('action',choices=['doctor','new','retime','check','review','preview','render'])
    p.add_argument('plan',type=Path,nargs='?')
    p.add_argument('--out',type=Path)
    p.add_argument('--title',default='城市同弧短片')
    p.add_argument('--count',type=int,default=34)
    p.add_argument('--seconds',type=float,default=20)
    p.add_argument('--clean',action='store_true',help='另导出无字幕版')
    music=p.add_mutually_exclusive_group()
    music.add_argument('--audio',type=Path,help='为 new 或 retime 提供自选音乐并重新卡点')
    music.add_argument('--default-bgm',action='store_true',help='恢复内置定稿配乐和默认节奏')
    music.add_argument('--silent',action='store_true',help='明确选择无音轨')
    a=p.parse_args()
    if a.action=='doctor':return runtime.doctor()
    if not a.plan:p.error('Please specify a project JSON')
    if a.action=='new':return init(a)
    if a.action=='retime':return retime(a)
    require(not a.audio and not a.default_bgm,'更换配乐请先运行 retime 生成新分镜')

    data,total=load(a.plan); rows=data['shots']
    print(f"{data['title']} / {len(rows)} 镜 / {total} 帧 / {total/30:.3f} 秒",flush=True)
    if a.action=='check':return
    out=a.out
    require(out and (not out.exists() or not any(out.iterdir())),'请用 --out 指向新目录或空目录')
    if a.action=='review':
        out.mkdir(parents=True,exist_ok=True)
        return review(data,out)
    engine=a.engine
    if engine=='auto':
        engine='native' if (shutil.which('clang++') or shutil.which('g++')) and os.name!='nt' else 'portable'
    print('Renderer:',engine,flush=True)
    if engine=='portable' and any(s.get('effect','none')!='none' for s in rows):
        print('Portable mode keeps camera motion and fades, skipping native particle effects.')
    music=None
    if a.action=='render' and not a.silent and data.get('audio'):
        path=data['audio']
        if path=='@default':
            music=DEFAULT
        else:
            music=(a.plan.parent/path).resolve()
            require(music.is_relative_to(a.plan.parent.resolve()),'请将配乐放入项目目录')
        require(music.is_file(),'找不到配乐，请检查 audio 或指定 --silent')
        raw=run(*ff('-i',music,'-map','0:a:0','-t',total/30,'-ac',1,'-ar',8000,'-f','s16le','pipe:1'))
        require(len(raw)>=2*(round(total*8000/30)-2),'音频短于成片，请先处理音乐尾音')
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        tmp=Path(d)
        prepare(rows,tmp,out,engine)
        encode(tmp,out,len(rows),total,None,'preview',engine)
        if a.action=='render':
            encode(tmp,out,len(rows),total,music,'main',engine)
            if a.clean:encode(tmp,out,len(rows),total,music,'clean',engine)
if __name__=='__main__':
    try:main()
    except ImportError as exc:
        sys.exit('Run scripts/setup.py first: '+str(exc))
    except (ValueError,KeyError,StopIteration,TypeError,OSError,sp.CalledProcessError) as exc:
        sys.exit('处理失败 '+str(exc))
