"""Make an Overcast-friendly copy of the mohlio Tellement hockey feed.

mohlio's feed points each episode at an HLS playlist (.m3u8), which Overcast
cannot play. Radio-Canada publishes the same audio as a plain MP4 file at a
predictable address, so this rewrites every enclosure:

  https://rcavmedias-static.akamaized.net/hls/<id>/<name>_master.m3u8
  -> https://rcavmedias-download.akamaized.net/mp4/<id>/<name>_128.mp4

Usage: python convert.py [source_url_or_file] [output_file]
"""
import re
import sys
import urllib.request

SOURCE = "https://ouellettejeanphilippe-source.github.io/mohlio/feed_6104.xml"
OUTPUT = "feed.xml"

HLS = re.compile(
    r"https://rcavmedias-static\.akamaized\.net/hls/([^/\"]+)/([^\"]+?)_master\.m3u8"
)


def load(src: str) -> str:
    if src.startswith("http"):
        req = urllib.request.Request(src, headers={"User-Agent": "th-overcast/1.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read().decode("utf-8")
    with open(src, encoding="utf-8") as f:
        return f.read()


def convert(xml: str) -> tuple[str, int]:
    xml, n = HLS.subn(
        r"https://rcavmedias-download.akamaized.net/mp4/\1/\2_128.mp4", xml
    )
    # Declare the real type of the new files on each enclosure.
    xml = re.sub(
        r'(<enclosure[^>]*\.mp4"[^>]*?)type="audio/mpeg"', r'\1type="audio/mp4"', xml
    )
    xml = re.sub(
        r'(<enclosure[^>]*?)type="audio/mpeg"([^>]*\.mp4")', r'\1type="audio/mp4"\2', xml
    )
    return xml, n


def main() -> None:
    src = sys.argv[1] if len(sys.argv) > 1 else SOURCE
    out = sys.argv[2] if len(sys.argv) > 2 else OUTPUT
    xml, n = convert(load(src))
    if n == 0:
        sys.exit("No stream links found to convert; leaving the old feed in place.")
    with open(out, "w", encoding="utf-8") as f:
        f.write(xml)
    print(f"Converted {n} episodes -> {out}")


if __name__ == "__main__":
    main()
