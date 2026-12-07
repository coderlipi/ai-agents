# Motion graphics with Claude Code (Opus 5.5)

Make a 15 second animation from a prompt, fix it, export it as an MP4, make a vertical version, and edit the code by hand. Plantwink and Crumb Clock are invented examples.

## Files

| File | What it is |
|---|---|
| `before-fix/promo.html` | The first result of prompt 1. At about second 6 the fern grows into the rain cloud. |
| `promo.html` | The same promo after prompt 2 fixed the overlap. |
| `export.py` | Turns `promo.html` into `promo.mp4` (1920x1080, 15 seconds). |
| `short.html` | The vertical version for Shorts. |
| `export_short.py` | Turns `short.html` into `short.mp4` (1080x1920). |
| `idea.html` | The second example, an invented bakery called Crumb Clock. |

## You need

- Claude Code (needs a paid Claude plan), only if you want to run the prompts yourself
- Python, then `pip install playwright`
- ffmpeg: on Windows, `winget install Gyan.FFmpeg`, then open a new terminal
- Google Chrome

## Run the finished files

Open `promo.html`, `short.html` or `idea.html` in Chrome to watch it. To export the videos, run these in this folder:

```
python export.py
python export_short.py
```

## Build it yourself

Start in an empty folder:

```
claude --model claude-opus-5-5 --effort medium --permission-mode acceptEdits
```

`acceptEdits` lets Claude write files in that folder without asking. Read any other permission request before you say yes. Your result will differ from the files here.

### Prompt 1: the animation

```text
Make a 15 second motion graphics promo for an invented app called Plantwink that reminds you to water your plants. Use one file, promo.html, sized 1920x1080, with no libraries and no outside files. Show four scenes: a thirsty plant, the app arriving, three features, and the name with the line Never forget a leaf. Use smooth easing and big readable text. Add a function window.seek(seconds) that draws the exact frame at that time so I can export a video, and play it automatically when I open the page.
```

### Prompt 2: a fix

```text
In promo.html, at about second 6, the fern grows up into the rain cloud. Fix it so the cloud and the fern never overlap, and the cloud stays clear of the headline. Change nothing else. Do not run any commands.
```

### Prompt 3: the export (I pre-allowed only: python export.py)

```text
Python, Playwright, ffmpeg and Chrome are already installed, so do not check for them. Write export.py that opens promo.html in my installed Chrome with Playwright, calls window.seek for each frame at 30 frames per second for 15 seconds, and sends the screenshots to ffmpeg to make promo.mp4. Then run exactly the command python export.py and run no other commands.
```

### Prompt 4: the vertical Short (I pre-allowed only: python export_short.py)

```text
Make a vertical version of promo.html for YouTube Shorts. Write short.html at 1080x1920 with the layout rearranged for a tall screen, not cropped or just shrunk. Keep the same timing, the same words and window.seek. Keep text in the middle area so the Shorts buttons do not cover it. Also write export_short.py, like export.py, that makes short.mp4 at 1080x1920. Use your file tools only. Then run exactly the command python export_short.py and run no other commands.
```

### Prompt 5: your own idea

```text
Make a 15 second motion graphics promo for [your thing] called [name] that [does what]. Use one file, idea.html, sized 1920x1080, with no libraries and no outside files. Show four scenes: [the problem], [your thing arriving], [three features], and the name with the line [your tagline]. Do not add prices, numbers, ratings or store names. Use smooth easing and big readable text. Add a function window.seek(seconds) that draws the exact frame at that time, and play it automatically when I open the page. Do not run any commands.
```

## Edit it by hand

In `promo.html`:

- Colour: find `pot: '#D0693F', potDark: '#A9532F'` and use `pot: '#3F7FD0', potDark: '#2F5CA9'`.
- Timing: find `k = E.out(P(t, 1.2, 1.9));` and change it to `k = E.out(P(t, 2.2, 2.9));`, so the small line arrives a second later.

Reload the page to see the change, then export again.
