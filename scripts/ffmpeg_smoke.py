"""Developer smoke ONLY: original silent local geometry, no remote inputs.
Run explicitly with user authorization on known local binary; no installation.
"""
import argparse, json, pathlib, shutil, subprocess, tempfile, time, hashlib, platform
root = pathlib.Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("--ffmpeg", default="ffmpeg")
ap.add_argument("--ffprobe", default="ffprobe")
ap.add_argument("--out", default=str(root/"evidence/ffmpeg-smoke.json"))
args = ap.parse_args()
ff = shutil.which(args.ffmpeg); probe=shutil.which(args.ffprobe)
if not ff or not probe:
    raise SystemExit("SKIPPED: local executable missing")
def run(argv, cwd=None):
    start=time.monotonic()
    data=subprocess.run(argv,cwd=cwd,check=True,capture_output=True,text=True,timeout=60)
    return data.stdout,round((time.monotonic()-start)*1000)
version,_=run([ff,"-version"])
licenseinfo,_=run([ff,"-buildconf"])
result={"status":"smoke_linux_only" if platform.system()=="Linux" else "local_smoke_only",
        "os":platform.platform(),"ffmpeg_version":version.splitlines()[0],
        "build_configuration":next((x for x in version.splitlines() if x.startswith("configuration:")),None),
        "binary_sha256":hashlib.file_digest(open(ff,"rb"),"sha256").hexdigest(),
        "profile":{"width":360,"height":640,"fps":30,"frames":180,"audio":"intentional silent"},
        "tests":[],"limitations":"CPU software libx264 on installed local build; no sandbox/Windows/package/license approval, not an app benchmark."}
with tempfile.TemporaryDirectory(prefix="studio-cpu-smoke-") as temp:
    p=pathlib.Path(temp)
    for i,(bg,fg) in enumerate([("0x152b49","0x46c9a8"),("0x293450","0xd9b86b")]):
        # No arbitrary data or upstream assets; explicit local synthetic source.
        a=[ff,"-hide_banner","-loglevel","error","-nostdin","-f","lavfi","-i",f"color=c={bg}:s=360x640:r=30",
           "-vf",f"drawbox=x={40+i*20}:y=220:w=240:h=160:color={fg}:t=fill",
           "-frames:v","90","-an","-c:v","libx264","-pix_fmt","yuv420p","-threads","2","-y",f"s{i}.mp4"]
        _,ms=run(a,p);result["tests"].append({"stage":f"synthetic-scene-{i}","ms":ms})
    cmd=[ff,"-hide_banner","-loglevel","error","-nostdin","-i","s0.mp4","-i","s1.mp4",
         "-filter_complex","[0:v][1:v]concat=n=2:v=1:a=0[out]","-map","[out]","-an","-c:v","libx264","-pix_fmt","yuv420p","-threads","2","-y","out.mp4"]
    _,ms=run(cmd,p);result["tests"].append({"stage":"concat","ms":ms})
    raw,ms=run([probe,"-v","error","-count_frames","-show_streams","-show_format","-of","json","out.mp4"],p)
    info=json.loads(raw);v=next(s for s in info["streams"] if s["codec_type"]=="video")
    assert (v["width"],v["height"],v["r_frame_rate"],int(v["nb_read_frames"]))==(360,640,"30/1",180),v
    assert len(info["streams"])==1 and v["codec_name"]=="h264"
    result["tests"].append({"stage":"probe","ms":ms,"actual_frames":int(v["nb_read_frames"]),
                            "fps":v["r_frame_rate"],"codec":v["codec_name"],"duration_seconds":info["format"]["duration"]})
    _,ms=run([ff,"-v","error","-xerror","-nostdin","-i","out.mp4","-f","null","-"],p)
    result["tests"].append({"stage":"full_decode","ms":ms,"pass":True})
    result["output_sha256"]=hashlib.sha256((p/"out.mp4").read_bytes()).hexdigest()
result["pass"]=True
out=pathlib.Path(args.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"PASS: 180 frames CPU software + full decode; evidence {out}")
