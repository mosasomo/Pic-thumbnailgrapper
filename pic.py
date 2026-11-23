import io
import re
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
from urllib.request import urlopen

from PIL import Image, ImageOps


VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")
THUMBNAILS = ("maxresdefault", "hq720", "sddefault", "hqdefault", "mqdefault", "default")


def video_id(link):
    if VIDEO_ID.fullmatch(link):
        return link

    url = urlsplit(link if "://" in link else f"https://{link}")
    if url.scheme not in ("http", "https"):
        raise ValueError("expected a YouTube video link")

    host = url.hostname or ""
    parts = url.path.strip("/").split("/")
    candidate = ""
    if host in ("youtu.be", "www.youtu.be") and len(parts) == 1:
        candidate = parts[0]
    elif host == "youtube.com" or host.endswith(".youtube.com"):
        if parts == ["watch"]:
            candidate = parse_qs(url.query).get("v", [""])[0]
        elif len(parts) == 2 and parts[0] in ("shorts", "live", "embed", "v"):
            candidate = parts[1]
    elif host in ("youtube-nocookie.com", "www.youtube-nocookie.com"):
        if len(parts) == 2 and parts[0] == "embed":
            candidate = parts[1]

    if not VIDEO_ID.fullmatch(candidate):
        raise ValueError("expected a YouTube video link")
    return candidate


def save_thumbnail(identifier, destination):
    for size in THUMBNAILS:
        url = f"https://i.ytimg.com/vi/{identifier}/{size}.jpg"
        try:
            with urlopen(url, timeout=15) as response:
                data = response.read()
        except HTTPError as error:
            if error.code in (404, 410):
                error.close()
                continue
            raise

        with Image.open(io.BytesIO(data)) as image:
            if size != "default" and image.size == (120, 90):
                continue
            with ImageOps.exif_transpose(image) as thumbnail:
                temporary = None
                try:
                    with NamedTemporaryFile(dir=destination.parent, delete=False) as output:
                        temporary = Path(output.name)
                        thumbnail.save(output, format="PNG")
                    temporary.replace(destination)
                finally:
                    if temporary is not None:
                        temporary.unlink(missing_ok=True)
                return thumbnail.size

    raise ValueError("YouTube has no available thumbnail for this video")


def main():
    args = sys.argv[1:]
    if not args or args in (["--help"], ["-h"]):
        print('Usage: pic "<YouTube link>", "<YouTube link>"')
        print("Saves each thumbnail as <video-id>.png in the current folder.")
        return 0 if args else 2

    links = [link.strip() for arg in args for link in arg.split(",") if link.strip()]
    if not links:
        print("pic: provide at least one YouTube link", file=sys.stderr)
        return 2

    failed = False
    seen = set()
    for link in links:
        try:
            identifier = video_id(link)
            if identifier in seen:
                continue
            seen.add(identifier)
            destination = Path.cwd() / f"{identifier}.png"
            width, height = save_thumbnail(identifier, destination)
            print(f"Saved {destination} ({width} x {height})")
        except (ValueError, OSError) as error:
            print(f"pic: {link}: {error}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
