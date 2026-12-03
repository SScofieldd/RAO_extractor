import json, subprocess, sys
from pathlib import Path
music=Path(sys.argv[1])/"music"
music.mkdir(exist_ok=True)
titles=[]
for i in range(1,4):
    source=Path(f"song-{i}.mp3")
    if not source.is_file() or not 0<source.stat().st_size<=25*1024*1024:
        raise SystemExit(f"Missing or oversized track: {source}")
    metadata=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(source)]))
    if not any(s.get("codec_type")=="audio" for s in metadata.get("streams",[])):
        raise SystemExit(f"No audio stream: {source}")
    tags={k.lower():v for k,v in metadata.get("format",{}).get("tags",{}).items()}
    titles.append(str(tags.get("title") or f"Song {i}")[:100])
    subprocess.run(["ffmpeg","-v","error","-xerror","-y","-i",str(source),"-map","0:a:0","-vn","-map_metadata","-1","-c:a","libvorbis","-q:a","4","-ar","44100",str(music/f"song-{i}.ogg")],check=True)
(music/"playlist.json").write_text(json.dumps(titles,ensure_ascii=False),encoding="utf-8")
