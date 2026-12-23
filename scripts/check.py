"""Verify a Roblox production and lock its choice of source audio."""
import argparse
import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path
import random
import subprocess
import sys
from tempfile import NamedTemporaryFile

SKILL_ROOT = Path(__file__).resolve().parents[1]
AUDIO_EXTENSIONS = {".aac", ".aif", ".aiff", ".flac", ".m4a", ".mp3", ".ogg", ".opus", ".wav"}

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

def audio_info(path):
    data = probe(path)
    audio = stream(data, "audio")
    return dict(file=str(path.resolve()), seconds=duration(data, audio),
                codec=audio["codec_name"], sha256=hashlib.sha256(path.read_bytes()).hexdigest())

def asset_folders(folder, category):
    return tuple(dict.fromkeys((root / "assets" / category).resolve()
                               for root in (folder, SKILL_ROOT)))

def pick_music(folder, voice):
    folders = asset_folders(folder, "bg_music")
    for assets in folders:
        candidates = sorted({path.resolve() for path in assets.rglob("*")
                             if path.suffix.lower() in AUDIO_EXTENSIONS and path.is_file()
                             and path.resolve().is_relative_to(assets)})
        random.shuffle(candidates)
        for path in candidates:
            try:
                music = audio_info(path)
            except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError):
                continue
            if music["sha256"] != voice["sha256"]:
                return music
    locations = ", ".join(map(str, folders))
    raise ValueError(f"No usable background music in {locations}. Add a track or supply --music.")

def load_input_lock(args):
    path = args.inputs_report
    if path is None:
        return None
    if args.stage == "inputs" and not path.exists():
        return None
    saved = json.loads(path.read_text())
    require(saved["stage"] == "inputs" and saved["status"] == "PASS",
            "Supply a passing report from the inputs stage")
    return saved["inputs"]

def inputs(args, saved):
    if saved is not None:
        found = {
            role: audio_info(getattr(args, role) or Path(saved[role]["file"]))
            for role in ("voice", "music")
        }
        require(saved == found,
                "Audio files changed since the inputs check. Use a new inputs report and re-align.")
    else:
        require(args.stage == "inputs" or args.music,
                "Supply --inputs-report to reuse the selected music, or supply --music explicitly")
        voice = audio_info(args.voice or args.folder / "voiceover.mp3")
        music = audio_info(args.music) if args.music else pick_music(args.folder, voice)
        found = dict(voice=voice, music=music)
    require(found["voice"]["sha256"] != found["music"]["sha256"], "Duplicate sources")
    return found

def save_input_lock(path, report):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as temp:
        temporary = Path(temp.name)
    try:
        temporary.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        # Publish the first complete report without replacing another run's choice.
        path.hardlink_to(temporary)
        return True
    except FileExistsError:
        return False
    finally:
        temporary.unlink(missing_ok=True)

def sound_effects(path, folder, seconds=None):
    cues = json.loads(path.read_text())
    require(isinstance(cues, list), "SFX plan must be a JSON array")
    folders = asset_folders(folder, "sfx")
    sources = {}
    verified = []
    for number, item in enumerate(cues, 1):
        require(isinstance(item, dict), f"SFX cue {number} must be an object")
        name = item["cue"]
        t = item["time"]
        gain = item["gain_db"]
        require(isinstance(name, str) and name.strip(), f"SFX cue {number} needs a visible beat")
        require(type(t) in (float, int) and math.isfinite(t) and t >= 0,
                f"SFX cue {number} needs a nonnegative playback time")
        require(seconds is None or t < seconds, f"SFX cue {number} starts after the export")
        require(type(gain) in (float, int) and math.isfinite(gain), f"SFX cue {number} needs gain_db")
        asset = Path(item["file"])
        require(asset.is_absolute(), f"SFX cue {number} needs an absolute file path")
        asset = asset.resolve()
        require(any(asset.is_relative_to(assets) for assets in folders),
                f"SFX cue {number} must use a file under assets/sfx")
        if asset not in sources:
            sources[asset] = audio_info(asset)
        verified.append(dict(cue=name, time=t, gain_db=gain, source=sources[asset]))
    return verified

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
    p.add_argument('--inputs-report',type=Path,
                   help="Write or reuse the inputs selection. Later checks read the locked sources.")
    p.add_argument('--sfx-plan',type=Path,help="Optional JSON array of timed sound-effect cues.")
    a=p.parse_args()
    if a.stage=='final':
        require(a.inputs_report,"Supply --inputs-report from the inputs stage")
    saved = load_input_lock(a)
    report=dict(stage=a.stage,inputs=inputs(a, saved))
    if a.stage!='inputs':
        require(a.scene,"Supply --scene from measure.luau")
        report['scene']=scene(a.scene)
    if a.stage in ('preflight','final'):
        require(a.raw,"Supply the original Studio --raw files")
        require(len({x.resolve() for x in a.raw})==len(a.raw),"Repeated raw take")
        report['takes']=[video(x) for x in a.raw]
    if a.stage=='final':
        require(a.output and a.seconds,"Supply --output and --seconds")
        require(all(a.output.resolve()!=x.resolve() for x in a.raw),"Export and source must differ")
        report['output']=video(a.output,True)
        require(abs(report['output']['seconds']-a.seconds)<=.05,"Unexpected runtime")
        require(sum(x['seconds'] for x in report['takes'])+.1 >= report['scene']['last']-report['scene']['first'],
                "Raw takes shorter than measured production")
    if a.sfx_plan:
        report["sfx"] = sound_effects(a.sfx_plan, a.folder,
                                       report.get("output", {}).get("seconds"))
    result = dict(status='PASS', **report)
    if a.stage == "inputs" and a.inputs_report and saved is None:
        if not save_input_lock(a.inputs_report, result):
            result["inputs"] = inputs(a, load_input_lock(a))
    print(json.dumps(result, indent=2))

if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,KeyError,TypeError,ZeroDivisionError,subprocess.CalledProcessError) as e:
        print(json.dumps(dict(status='FAIL',error=str(e))))
        sys.exit(1)
