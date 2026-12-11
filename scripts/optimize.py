"""Make web versions of files uploaded through /admin.
JPG/PNG -> WebP 800/1600/2400; MP4/MOV -> poster WebP, recompress if over 8 MB."""
import pathlib, subprocess
from PIL import Image, ImageOps
Image.MAX_IMAGE_PIXELS = None
up = pathlib.Path("assets/uploads")
if up.exists():
    for f in sorted(up.iterdir()):
        ext = f.suffix.lower()
        if ext in (".jpg", ".jpeg", ".png"):
            im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
            for w in (800, 1600, 2400):
                out = f.with_name(f"{f.stem}-{w}.webp")
                if out.exists():
                    continue
                r = im if im.width <= w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
                r.save(out, "WEBP", quality=80, method=5)
                print("made", out)
        elif ext in (".mp4", ".mov"):
            poster = f.with_name(f"{f.stem}-poster.webp")
            if f.stat().st_size > 8_000_000:
                tmp = f.with_name(f"{f.stem}.tmp.mp4")
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-an", "-vf", "scale='min(1600,iw)':-2,format=yuv420p",
                                "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-movflags", "+faststart", str(tmp)], check=True)
                tmp.replace(f)
                print("compressed", f)
            if not poster.exists():
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.5", "-i", str(f), "-frames:v", "1", "-vf", "scale='min(1600,iw)':-2", str(poster)], check=True)
                print("made", poster)
