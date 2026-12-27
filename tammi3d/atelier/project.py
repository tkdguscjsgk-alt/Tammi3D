"""Local workspace and explicit command-line build for illustration-specific models.

The HTTP server only prepares requests, opens an interactive coding-agent client
on request and reads finished files. It never imports user-authored Python.
"""
from datetime import datetime, timezone
import base64
import html
import importlib.util
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import zipfile

import numpy as np
from PIL import Image
from .. import pipeline, providers, render
from ..sculpt.motion import motion
from . import weave
from .publish import write

ROOT = Path(__file__).resolve().parents[2]
SAMPLE = ROOT / "examples" / "pipra"
PROMPTS = {
    'ko': ('이 폴더의 source.png 한 장으로 탐미 3D 정밀 모델을 만들어 줘. AGENTS.md와 '
           'GUIDE.md를 먼저 읽고 캐릭터별 곡면, 앞뒤 의상과 소품, 손, 표정, 뼈대를 design/에 '
           '직접 설계해. 예제 모델을 재사용하지 마. 네 방향, 사선과 인사 렌더를 직접 열어 원화와 '
           '대조하고 문제를 고친 뒤 최종 파일을 내보내. 작업물은 이 폴더에서만 관리해.'),
    'en': ('Create a custom Tammi 3D model of source.png in this project. Read AGENTS.md and '
           'GUIDE.md. Author original surfaces, costume, hidden sides, hands, expression shapes '
           'and joints in design/. Do not reuse the sample character. Open the four views, diagonals '
           'and greeting renders, compare to the drawing, fix defects and finish the exports. '
           'Keep all work inside this project.'),
}


def describe(folder):
    installed = bool(providers.program("codex"))
    cmd = ['codex','--cd',str(folder),'--image',str(folder/'source.png'),'--',PROMPTS['en']]
    if os.name == 'nt':
        command = ' '.join("'"+s.replace("'","''")+"'" if ' ' in s or "'" in s or '\\' in s
                           else s for s in cmd)
    else:
        command = shlex.join(cmd)
    info = json.loads((folder/'project.json').read_text('utf8'))
    return dict(id=folder.name, stage='prepared', provider='atelier',
                created=info['created'], name='Tammi 3D · '+folder.name[-6:],
                files={'source':'/files/'+folder.name+'/source.png'},
                folder=str(folder.resolve()), prompt=PROMPTS, codex=installed,
                launch=installed and os.name=='nt', command=command)


def launch(folder, language):
    program = providers.program('codex')
    if os.name!='nt' or not program:
        raise ValueError('Open the project in a local coding assistant.')
    # Fixed executable, project and request. No shell and no executable text from HTTP.
    # The interactive session uses the user's own approval settings.
    env = os.environ.copy()
    for key in ('GH_TOKEN','GITHUB_TOKEN','OPENAI_API_KEY','ANTHROPIC_API_KEY',
                'GEMINI_API_KEY','TAMMI3D_API_KEY','ORBIT_API_KEY'):
        env.pop(key,None)
    return subprocess.Popen([*program,'--cd',str(folder),'--image',str(folder/'source.png'),
                             '--',PROMPTS['ko' if language=='ko' else 'en']],
                            cwd=folder,env=env,creationflags=subprocess.CREATE_NEW_CONSOLE)


def prepare(folder, data, blend=False):
    folder=Path(folder).resolve()
    folder.mkdir(parents=True,exist_ok=False)
    try:
        pipeline.prepare(data,folder,original_size=True)
    except Exception:
        (folder/'source.png').unlink(missing_ok=True)
        folder.rmdir()
        raise
    (folder/'design').mkdir()
    (folder/'reference').mkdir()
    for p in SAMPLE.glob('*.py'):
        shutil.copyfile(p,folder/'reference'/p.name)
    for p in ('weave.py','publish.py'):
        shutil.copyfile(Path(__file__).parent/p,folder/'reference'/p)
    shutil.copyfile(ROOT/'docs'/'atelier.md',folder/'GUIDE.md')
    shutil.copyfile(ROOT/'skills'/'tammi3d'/'SKILL.md',folder/'AGENTS.md')
    # Relative to the installed studio. Only studio-owned runtime paths enter the launcher.
    exe = str(Path(sys.executable).resolve())
    if os.name == 'nt':
        esc = lambda s: str(s).replace('%','%%')
        script = ('@echo off\nsetlocal\nchcp 65001 >nul\nset "PROJECT=%~dp0."\n'
                  'cd /d "'+esc(ROOT)+'" || exit /b 1\n"'+esc(exe)+
                  '" -B -X utf8 -m tammi3d finish "%PROJECT%" %*\n')
        (folder/'build.cmd').write_text(script,encoding='utf8',newline='\r\n')
    else:
        script = ('#!/bin/sh\nset -eu\nproject=$(cd "$(dirname "$0")" && pwd)\ncd '+
                  shlex.quote(str(ROOT))+'\nexec '+shlex.quote(exe)+
                  ' -B -X utf8 -m tammi3d finish "$project" "$@"\n')
        (folder/'build.sh').write_text(script,encoding='utf8')
    with Image.open(folder/'source.png') as im:
        w,h=im.size
    pipeline.save_json(folder/'project.json',dict(width=w,height=h,blend=bool(blend),
                        created=datetime.now(timezone.utc).isoformat()))
    return describe(folder)


def archive(src, folder):
    # Include only deliverable model modules and the approved working reference.
    # No environment, local launcher, prompt history, keys, caches or unrelated files.
    with zipfile.ZipFile(folder/'design.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(src.glob('*.py')):
            if p.is_symlink() or not p.is_file():
                raise ValueError('Expected regular Python source files in design/.')
            z.write(p,'design/'+p.name)
        z.write(folder/'source.png','source.png')


def pose_studio(folder,job,meshes,source_size):
    """Embed the very same GLB and drawing in the offline posing workspace."""
    length=float(job['metres_per_pixel'])
    floor=float(job['floor'])
    top=min(float(m[0][:,1].min()) for m in meshes.values())
    x0=min(float(m[0][:,0].min()) for m in meshes.values())
    x1=max(float(m[0][:,0].max()) for m in meshes.values())
    h=max(.01,(floor-top)*length)
    face_y=float(weave.B['head']['a'][1])
    face=max(.1,min(h,(floor-(.69*face_y+.31*top))*length))
    name=str(job["name"])[:48]
    w,ph=source_size
    meta=dict(name=name,w=w,h=ph,start3d=True,height=h,fit=(x1-x0)*length*1.21,
              zoom=2.22,faceWidth=h*.47,face=face)
    text=(ROOT/'tammi3d'/'pose.html').read_text('utf8')
    for tag,value in [('DATA',json.dumps(meta,ensure_ascii=True).replace('<',r'\u003c')),
                     ('CAPTION','탐미 3D · 정밀 모델'),('BRAND',html.escape(name)),
                     ('DISPLAY',html.escape(name))]:
        text=text.replace('@@'+tag+'@@',value)
    for tag,filename in [('FRAMES','source.png'),('GLB','character.glb')]:
        encoded=base64.b64encode((folder/filename).read_bytes()).decode('ascii')
        text=text.replace('::'+tag+'::',json.dumps(encoded) if tag=='FRAMES' else encoded)
    (folder/'pose.html').write_text(text,'utf8',newline='\n')


def sculpt(src,folder):
    # Called by an explicit, trusted local CLI build or the bundled example only.
    # Prepend the chosen directory for sibling imports and discard them after.
    code = src/'model.py'
    if not code.is_file():
        raise ValueError('Please author design/model.py for this illustration first.')
    siblings={p.stem for p in src.glob('*.py')}
    if any(k in sys.modules for k in siblings):
        raise ValueError('Rename the conflicting design module: '+str(siblings.intersection(sys.modules)))
    sys.path.insert(0,str(src.resolve()))
    try:
        spec=importlib.util.spec_from_file_location('model',code)
        model=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(model)
        weave.begin()
        with Image.open(folder/'source.png') as im:
            source_size=im.size
            job=model.sculpt(*source_size)
        meshes=weave.flush()
        if not meshes or not weave.B or next(iter(weave.B))!='root':
            raise ValueError('Build visible meshes and a root-first skeleton.')
        label=job['name']
        art=job.get('art',{})
        if any(v!='source.png' for v in art.values()):
            raise ValueError('This builder only embeds the working PNG.')
        textures={k:str(folder/'source.png') for k in art}
        joints={k:(v['parent'],np.asarray(v['a'],float)) for k,v in weave.B.items()}
        def wave():
            return motion(SimpleNamespace(joints=joints))
        write(meshes,folder/'character.glb',animate=job.get('motion',wave),art=textures,
              floor=job['floor'],scale=job['metres_per_pixel'],name=label,line=job['line'])
        render.statistics(folder/'character.glb')
        pose_studio(folder,job,meshes,source_size)
        return label
    finally:
        sys.path.pop(0)
        for k in siblings:
            sys.modules.pop(k,None)
        weave.begin()


def build(folder, *, preview=False, blend=False, sample=False):
    folder=Path(folder).resolve()
    if sample:
        folder.mkdir(parents=True,exist_ok=True)
        src=SAMPLE
    else:
        src=folder/'design'
        metadata=folder/'project.json'
        if metadata.is_file():
            blend=blend or json.loads(metadata.read_text('utf8')).get('blend',False)
    with tempfile.TemporaryDirectory(dir=folder,prefix='build-') as temp:
        tmp=Path(temp)
        if sample:
            # Match an actual studio import, including PNG normalization.
            pipeline.prepare((ROOT/'examples'/'sprout.png').read_bytes(),tmp,original_size=True)
        else:
            shutil.copyfile(folder/'source.png',tmp/'source.png')
        name=sculpt(src,tmp)
        if sample:
            render.view(tmp)
            shutil.copyfile(ROOT/'examples'/'pipra-four.png',tmp/'four.png')
        else:
            render.capture(tmp,inspect=True)
        if preview:
            for f in ['four.png','inspect.png','viewer.html','pose.html','character.glb']:
                (folder/'preview').mkdir(exist_ok=True)
                os.replace(tmp/f,folder/'preview'/f)
            print('Check the actual PNGs and viewer under',folder/'preview')
            return
        archive(src,tmp)
        info=pipeline.artifacts(tmp,name,[],'sample' if sample else 'atelier',
                                 lambda *args:None,blend=blend,source_kind='image')
        info['id']=folder.name
        for key in list(info['files']):
            f=pipeline.FILES[key]
            info['files'][key]=f'/files/{folder.name}/{f}'
            os.replace(tmp/f,folder/f)
        if (tmp/'inspect.png').is_file():
            os.replace(tmp/'inspect.png',folder/'inspect.png')
        pipeline.save_json(folder/'result.json',info)
        return info
