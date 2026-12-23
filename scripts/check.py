"""Roblox story checks. All paths are supplied by the current production."""
import argparse
import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path
import subprocess
import sys

def require(expr, message):
    if not expr:
        raise ValueError(message)

def probe(path):
    require(path.is_file(), f"Missing file: {path}")
    data = subprocess.check_output(["ffprobe", "-v", "error", "-show_streams",
                                    "-show_format", "-of", "json", str(path.resolve())])
    return json.loads(data)

def stream(data, kind):
    result = next((x for x in data["streams"] if x["codec_type"] == kind), None)
    require(result, f"No {kind} stream")
    return result

def duration(data, st):
    t = float(st.get("duration", data["format"].get("duration", 0)))
    require(0 < t < math.inf, "No usable duration")
    return t

def inputs(args):
    found = {}
    for role, default in (("voice", "voiceover.mp3"), ("music", "roblox_background_music.mp3")):
        path = getattr(args, role) or args.folder / default
        data = probe(path)
        st = stream(data, "audio")
        found[role] = dict(file=str(path.resolve()), seconds=duration(data, st),
                           codec=st["codec_name"], sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    require(found["voice"]["sha256"] != found["music"]["sha256"], "Duplicate sources")
    return found

def scene(path):
    m = json.loads(path.read_text())
    require(m["source"] == "Studio.PlayClient" and isinstance(m["cast"],list) and m["cast"],"Missing Client rig audit")
    n = m["samples"]
    require(isinstance(n,int) and n > 0 and n == math.ceil((m["last"]-m["first"])*4), "Incomplete sampling")
    for key in ("wideLens","high","far","baseDistance","basePitch","close","multi","empty"):
        require(isinstance(m[key],int) and 0<=m[key]<=n, "Invalid sample count "+key)
    require(m["baseDistance"]<=m["far"] and m["multi"]+m["empty"]<=n,"Inconsistent sample counts")
    for key in ("wideLens","high","baseDistance","basePitch"):
        require(m[key]*2>n, f"{key} outside player-camera range for most of the plan")
    require(m["far"]>=.75*n,"Too much time closer than 9 studs")
    require(m["close"]<=.15*n,"Too many close faces")
    return m

def video(path, final=False):
    data=probe(path)
    st=stream(data,"video")
    w,h=st["width"],st["height"]
    fps=float(Fraction(st["avg_frame_rate"]))
    t=duration(data,st)
    require(w>=1080 and h>=1920, f"{path}: source {w}x{h} too small, recapture in Studio")
    require(st.get("sample_aspect_ratio","1:1") in ("1:1","N/A"),"Non-square pixels")
    require(not any(d.get("rotation",0) for d in st.get("side_data_list",[])), "Resolve rotation before measuring")
    if final:
        require((w,h)==(1080,1920) and abs(fps-30)<.01,"Expected 1080x1920 at 30 fps")
        audio=stream(data,"audio")
        require(abs(duration(data,audio)-t)<.1,"Audio and video duration mismatch")
        subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(path.resolve()),
                        "-map","0:v:0","-map","0:a:0","-f","null","-"],check=True)
    else:
        require(29<=fps<=31,"Expected a Studio source near 30 fps")
        require(st.get("tags",{}).get("encoder")=="RobloxGameEngine",
                "Missing RobloxGameEngine tag. Supply the original Studio video_capture file.")
    return dict(file=str(path.resolve()),width=w,height=h,fps=fps,seconds=t)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('stage',choices=['inputs','plan','preflight','final'])
    p.add_argument('folder',type=Path)
    for k in ('voice','music','scene','output'):
        p.add_argument('--'+k,type=Path)
    p.add_argument('--raw',type=Path,nargs='+')
    p.add_argument('--seconds',type=float)
    p.add_argument('--inputs-report',type=Path)
    a=p.parse_args()
    report=dict(stage=a.stage,inputs=inputs(a))
    if a.stage!='inputs':
        require(a.scene,"Supply --scene from measure.luau")
        report['scene']=scene(a.scene)
    if a.stage in ('preflight','final'):
        require(a.raw,"Supply the original Studio --raw files")
        require(len({x.resolve() for x in a.raw})==len(a.raw),"Repeated raw take")
        report['takes']=[video(x) for x in a.raw]
    if a.stage=='final':
        require(a.inputs_report,"Supply --inputs-report from the inputs stage")
        saved=json.loads(a.inputs_report.read_text())
        require(saved['stage']=='inputs' and saved['status']=='PASS' and saved['inputs']==report['inputs'],
                "Audio files changed since the inputs check. Re-align and check again.")
        require(a.output and a.seconds,"Supply --output and --seconds")
        require(all(a.output.resolve()!=x.resolve() for x in a.raw),"Export and source must differ")
        report['output']=video(a.output,True)
        require(abs(report['output']['seconds']-a.seconds)<=.05,"Unexpected runtime")
        require(sum(x['seconds'] for x in report['takes'])+.1 >= report['scene']['last']-report['scene']['first'],
                "Raw takes shorter than measured production")
    print(json.dumps(dict(status='PASS',**report),indent=2))

if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,KeyError,TypeError,ZeroDivisionError,subprocess.CalledProcessError) as e:
        print(json.dumps(dict(status='FAIL',error=str(e))))
        sys.exit(1)
