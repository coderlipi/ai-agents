"""Render short.html frame by frame in installed Chrome and encode short.mp4 (1080x1920, YouTube Shorts) with ffmpeg."""
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

FPS = 30
DURATION = 15
WIDTH, HEIGHT = 1080, 1920

HERE = Path(__file__).resolve().parent
HTML = HERE / "short.html"
OUT = HERE / "short.mp4"


def main() -> int:
    total = FPS * DURATION
    ffmpeg = subprocess.Popen(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "png", "-i", "-",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
            "-preset", "medium", "-movflags", "+faststart", "-r", str(FPS),
            str(OUT),
        ],
        stdin=subprocess.PIPE,
    )

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            page = browser.new_page(
                viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1
            )
            # "#t=0" makes the page draw frame 0 without starting playback.
            page.goto(HTML.as_uri() + "#t=0")
            page.wait_for_function("typeof window.seek === 'function'")
            page.evaluate("document.fonts.ready")
            canvas = page.locator("#c")

            for i in range(total):
                page.evaluate("t => window.seek(t)", i / FPS)
                png = canvas.screenshot(type="png", animations="disabled")
                ffmpeg.stdin.write(png)
                if (i + 1) % FPS == 0 or i + 1 == total:
                    print(f"frame {i + 1}/{total}", flush=True)

            browser.close()
    finally:
        ffmpeg.stdin.close()
        code = ffmpeg.wait()

    if code != 0:
        print(f"ffmpeg failed with exit code {code}", file=sys.stderr)
        return code
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
