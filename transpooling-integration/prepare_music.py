import json, subprocess, sys
from pathlib import Path
music=Path(sys.argv[1])/"music"
music.mkdir(exist_ok=True)
titles=[]
tracks = sorted((p for p in Path(".").iterdir() if p.is_file() and p.suffix.lower() == ".mp3"), key=lambda p:p.name.casefold())
if len(tracks) != 3:
    raise SystemExit(f"Expected exactly three MP3s in repository root; found {len(tracks)}")
display_names = {"Harry_Styles_-_As_It_Was_Official_(getmp3.pro).mp3":"As It Was — Harry Styles", "Jaan - Nimrat Khaira.mp3":"Jaan — Nimrat Khaira", "Phut-Hon_320(PaglaSongs).mp3":"Phut Hon"}
for i, source in enumerate(tracks, 1):
    if not source.is_file() or not 0<source.stat().st_size<=25*1024*1024:
        raise SystemExit(f"Missing or oversized track: {source}")
    metadata=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(source)]))
    if not any(s.get("codec_type")=="audio" for s in metadata.get("streams",[])):
        raise SystemExit(f"No audio stream: {source}")
    tags={k.lower():v for k,v in metadata.get("format",{}).get("tags",{}).items()}
    titles.append(str(display_names.get(source.name) or tags.get("title") or source.stem)[:100])
    subprocess.run(["ffmpeg","-v","error","-xerror","-y","-i",str(source),"-map","0:a:0","-vn","-map_metadata","-1","-c:a","libvorbis","-q:a","4","-ar","44100",str(music/f"song-{i}.ogg")],check=True)
(music/"playlist.json").write_text(json.dumps(titles,ensure_ascii=False),encoding="utf-8")
