---
name: hd-gif
description: "Manual invocation only. Convert a video to a high-quality GIF with gifski, up to 1080p at 30 fps and under a configurable size limit."
disable-model-invocation: true
license: MIT
---

# HD GIFs

Use this skill only when the user explicitly invokes it by name in their current request. A general request to make or convert a GIF is not an invocation of this skill.

A GIF stores each image with a palette of at most 256 colors and compresses frames without the motion prediction video codecs use, so GIF files are large. Most sites that show "GIFs" serve video transcoded from them. X does too, but it treats an uploaded GIF differently from a video: it labels it "GIF" and always autoplays and loops it. X accepts GIFs up to 15 MB from its website and 5 MB from its mobile app ([X Help](https://web.archive.org/web/20261124231409/https://help.x.com/en/using-x/posting-gifs-and-pictures)).

gifski shows thousands of colors per frame by using "pngquant's fancy features for efficient cross-frame palettes and temporal dithering" ([gifski](https://github.com/ImageOptim/gifski)). `{baseDir}/scripts/make-gif` runs the whole technique: it samples the video at 30 fps, scales it down to fit 1920×1080 (never up), writes every frame to a PNG in a temporary folder and encodes the PNGs with gifski, stepping down from the highest-quality settings until the GIF fits under 15 MB.

```sh
{baseDir}/scripts/make-gif recording.mov                    # writes recording.gif
{baseDir}/scripts/make-gif --start 3 --end 9.5 demo.mp4 demo.gif
{baseDir}/scripts/make-gif --max-size 5 demo.mp4            # for X's mobile app
```

make-gif needs ffmpeg, gifski and the `ssimulacra2` tool from JPEG XL (`brew install ffmpeg gifski jpeg-xl`), and `make-gif --help` lists every option.

## Make a GIF for X

1. Start from a 16:9 video, the aspect ratio X displays best. make-gif prints a note when the GIF is not 16:9; pass it on to the user, since recording at 16:9 is the fix and cropping would cut content.
2. Trim to the moment worth showing with `--start` and `--end`. A shorter clip gets better settings: in the tests below, the first 3 seconds of a scrolling app fit at 1080p with lossless LZW and palette quality 70, while all 8 seconds went down to 720p.
3. Run make-gif, allowing its command up to 10 minutes, since the search on a long or busy clip can outlast a 2-minute default timeout. It prints each setting it tries and the size it gave, then the GIF it kept. Exit code 3 means even its smallest settings are over the limit: it still writes that GIF, but the GIF is not ready for X. Trim to the part the user wants and rerun with `--force`; when they have not said which part, ask, or keep the seconds that matter most and tell them which you kept.
4. Tell the user the GIF's path and the line make-gif printed, with any notes it printed. When it went below the requested height, its note says so and suggests a shorter clip.

For a GIF that is not for X, pass the destination's limit with `--max-size`.

The search costs one gifski encode per step: on an Apple silicon Mac mini, 29 s for the 8-second scroll below and 22 s for the 3-second full-frame clip, against 5 to 7 s for one encode. Skip it in two cases. For a quick preview, such as while choosing `--start` and `--end`, or a GIF with no size limit, pass `--max-size 0`, which encodes once at the highest-quality settings. When the user names settings, pass them: any of `--quality`, `--motion-quality` or `--lossy-quality` encodes once with those, still exiting 3 if the GIF is over the limit.

## How make-gif chooses settings

make-gif tries `--height` (1080), then two thirds and half of it. At each height it tries gifski's palette quality 90 and 70 with motion quality 100 and lossless LZW, then palette quality 70 with motion quality 90 and gifski's lossy LZW, and takes the first GIF that fits. A GIF that fits at palette quality 90 ends the search. Otherwise make-gif takes the first GIF that fits at the next lower height too, keeps whichever of the two scores higher on SSIMULACRA 2 against the full-size frames, and goes on down while the lower height wins. When the highest-quality GIF at a height is over 3 times the limit, make-gif skips that height's other settings, because they saved at most 64% in the measurements below. When nothing fits, it tries palette quality 50 at the lowest height before giving up.

The order comes from measurements on three 1920×1080 clips, which `{baseDir}/benchmark/run` reproduces:
- 8 seconds of an app page that scrolls and pauses.
- 3 seconds of ffmpeg's `mandelbrot` zoom, where nearly every pixel changes every frame as in camera footage.
- 3 seconds of ffmpeg's `gradients` source, where smooth gradients in eight colors fill the frame as in a sky.

All three are synthetic, and the app page is flatter than most real apps, with few colors and no photos. Each cell gives the GIF's size, then two scores against the source at 1920×1080 and 30 fps:

- [SSIMULACRA 2](https://github.com/cloudinary/ssimulacra2), the score make-gif compares resolutions with, as `{baseDir}/scripts/score-gif` computes it: the 10th percentile over every third frame, so a burst of bad frames during a scroll counts. 100 means identical, 70 high quality and 90 visually lossless.
- [ColorVideoVDP](https://github.com/gfxdisp/ColorVideoVDP), which models how a viewer sees the whole video, here on a 24-inch 1080p monitor. It scores in just-objectionable differences (JOD), where 10 means identical. make-gif does not use it, because it needs PyTorch and takes longer per GIF than gifski's encode.

| Settings | Scrolling UI, 8 s | Full-frame motion, 3 s | Gradients, 3 s |
| --- | --- | --- | --- |
| `--quality 90 --motion-quality 90 --lossy-quality 90` (gifski's defaults) | 23.0 MB, 66.5, 9.91 JOD | 53.3 MB, 50.8, 9.56 JOD | 18.2 MB, 43.8, 9.09 JOD |
| `--quality 90 --motion-quality 100 --lossy-quality 100` | 30.8 MB, 67.5, 9.99 JOD | 66.4 MB, 55.9, 9.82 JOD | 38.5 MB, 65.4, 9.81 JOD |
| `--quality 70 --motion-quality 100 --lossy-quality 100` | 19.2 MB, 66.8, 9.96 JOD | 62.9 MB, 54.0, 9.65 JOD | 24.9 MB, 53.5, 9.56 JOD |
| `--quality 70 --motion-quality 90 --lossy-quality 90` | 17.8 MB, 65.8, 9.91 JOD | 50.0 MB, 47.3, 9.40 JOD | 14.1 MB, 38.4, 8.94 JOD |
| `--quality 50 --motion-quality 100 --lossy-quality 100` | 15.2 MB, 36.9, 9.49 JOD | 54.3 MB, 47.3, 9.40 JOD | 13.8 MB, 3.5, 8.47 JOD |
| `--quality 50 --motion-quality 90 --lossy-quality 90` | 14.6 MB, 31.4, 9.37 JOD | 47.0 MB, 43.5, 9.29 JOD | 10.4 MB, 2.1, 8.15 JOD |
| `--height 720 --quality 90 --motion-quality 100 --lossy-quality 100` | 18.2 MB, 54.0, 9.58 JOD | 31.2 MB, 47.4, 9.58 JOD | 19.5 MB, 65.3, 9.81 JOD |
| `--height 720 --quality 70 --motion-quality 100 --lossy-quality 100` | 12.3 MB, 53.5, 9.57 JOD | 30.0 MB, 46.2, 9.53 JOD | 12.3 MB, 52.2, 9.50 JOD |
| `--height 720 --quality 70 --motion-quality 90 --lossy-quality 90` | 11.6 MB, 52.6, 9.56 JOD | 24.0 MB, 39.2, 9.23 JOD | 7.1 MB, 34.4, 8.50 JOD |
| `--height 540 --quality 90 --motion-quality 100 --lossy-quality 100` | 11.5 MB, 38.9, 9.04 JOD | 18.3 MB, 42.8, 9.48 JOD | 11.5 MB, 63.9, 9.78 JOD |

| Clip | make-gif picks | Result |
| --- | --- | --- |
| Scrolling UI, 8 s | `--height 720 --quality 70 --motion-quality 100 --lossy-quality 100` | 12.3 MB, 53.5, 9.57 JOD |
| Scrolling UI, first 3 s | `--height 1080 --quality 70 --motion-quality 100 --lossy-quality 100` | 9.5 MB, 66.7, 9.96 JOD |
| Full-frame motion, 3 s | `--height 540 --quality 70 --motion-quality 90 --lossy-quality 90` | 14.2 MB, 33.6, 9.04 JOD |
| Gradients, 3 s | `--height 540 --quality 90 --motion-quality 100 --lossy-quality 100` | 11.5 MB, 63.9, 9.78 JOD |
| Gradients, 3 s, under 8 MB | `--height 540 --quality 70 --motion-quality 100 --lossy-quality 100` | 7.2 MB, 48.7, 9.37 JOD |

- **Motion quality 100 and lossless LZW first.** gifski's defaults (`--quality 90`, with motion and lossy quality following it) left faint ghosts of text behind scrolling content and streaky noise in smooth gradients. Settings with motion quality 100 and lossless LZW showed neither, and on the gradients clip they scored 9.81 JOD against 9.09 for the defaults. Motion quality sets the threshold below which gifski's denoiser keeps a pixel's old color ([denoise.rs](https://github.com/ImageOptim/gifski/blob/1.34.0/src/denoise.rs#L91)).
- **Palette before lossy LZW.** On the UI clip, palette quality 70 with lossless LZW is both smaller than gifski's defaults and closer to the source. Lossy LZW is all or nothing: any lossy quality below 100 turns on gifski's port of giflossy at a strength of at least 110 ([lib.rs](https://github.com/ImageOptim/gifski/blob/1.34.0/src/lib.rs#L117-L123)). As a result, lossy quality 98, 95 and 90 differ by under 1% in size.
- **No palette quality 50 above the lowest height.** At 1080p, palette quality 50 with lossy LZW scored lowest on every clip; on the UI clip it bands the soft card shadows and leaves specks behind scrolling content. On all three clips, palette quality 70 at 720p scored more JOD than both palette-50 settings at 1080p, and on the UI and motion clips it was also smaller.
- **A lower resolution when it scores higher.** On the gradients clip, 540p at the highest-quality settings scored 9.78 JOD at 11.5 MB, against 9.50 for palette quality 70 at 720p. Under 8 MB, 720p fits only with lossy LZW, which bands and streaks visibly and scored 8.50 JOD; 540p at palette quality 70 fits at 7.2 MB and scored 9.37.
- **SSIMULACRA 2 for that comparison.** At size limits from 1 to 80 MB, make-gif makes 14 different comparisons between rows of the table, and SSIMULACRA 2 and ColorVideoVDP choose the same GIF in all 14. Across all 81 pairs of rows at different resolutions they agree in 72; make-gif never makes the other nine, such as palette quality 50 at 1080p against 540p.
- **Not SSIM.** SSIM barely counts banding: on the [LIVE-YT-Banding](https://arxiv.org/abs/2508.08700) videos, its ranking matched viewers' banding scores with a Spearman correlation of 0.21, against 0.71 for Netflix's banding detector CAMBI.
- **Not CAMBI.** CAMBI is tuned to the one-level steps that compression leaves in 8-bit video ([cambi.md](https://github.com/Netflix/vmaf/blob/master/resource/doc/cambi.md)), not to the coarser steps and dithering of a 256-color palette.

## Why the script does what it does

Keep these when running the tools by hand or changing the script.

- **30 fps.** GIF frame delays are whole hundredths of a second. Chromium, WebKit and Firefox play delays of 2 hundredths and up as written and slow down 0 and 1 to 100 ms ([Chromium](https://chromium.googlesource.com/chromium/src/+/41727a1abe9595e0ea0191e4b52cfa987e3c636e/third_party/blink/renderer/platform/graphics/deferred_image_decoder.cc#306), [WebKit](https://github.com/WebKit/WebKit/blob/e148dd221054294ec8fd9def7e32cf739eb0e03e/Source/WebCore/platform/graphics/cg/ImageDecoderCG.cpp#L580-L596), [Firefox](https://github.com/mozilla-firefox/firefox/blob/5d22f867081d257e2a77b3c11b3c6fd89c1a081d/image/FrameTimeout.h#L53-L55)), so a GIF plays at most 50 fps, and gifski caps 60 fps at 50, which plays 60 fps footage at five-sixths speed. X serves GIFs as MP4s, and the `tweet_video` MP4s examined keep each frame's GIF delay, such as 60 and 70 ms. At 30 fps gifski writes delays of 3, 3 and 4 hundredths, which average exactly 1/30 s, so when a player shows each frame at the first screen refresh after it is due, every frame lasts the same number of refreshes on a 60 Hz or 120 Hz screen; at 25, 33.3 and 50 fps, frames alternate between one and two refreshes on a 60 Hz screen.
- **gifski `--width`.** gifski shrinks frames to about 800×600 unless told their size, which turns 1920×1080 into 960×540. make-gif passes each frame's width and height.
- **Every quality option, every time.** gifski's motion and lossy quality follow `--quality` unless set, so make-gif always passes all three.
- **No intermediate encode.** ffmpeg's `fps` and `scale` filters convert the source straight to PNG frames, with no lossy re-encode in between, such as a HandBrake pass to 1080p30.
- **Color.** ffmpeg reads video without color tags as BT.601, which shifts the colors of HD video; make-gif reads untagged HD video as BT.709, the HD standard. HDR video, which iPhone cameras record, would come out washed out; make-gif converts it to SDR with VideoToolbox, the same conversion `avconvert` applies, so HDR needs macOS.

These did not help in the alternatives table that `{baseDir}/benchmark/run` prints, so leave them out:

- **gifsicle after gifski.** `gifsicle -O3` made gifski's GIFs 5% to 33% larger. Adding `--lossy=80` left none of them smaller than gifski's own.
- **ffmpeg's `palettegen` and `paletteuse`.** This uses `stats_mode=diff` and `diff_mode=rectangle` from its author's guide ([High quality GIF with FFmpeg](http://blog.pkh.me/p/21-high-quality-gif-with-ffmpeg.html)). With its default dithering, its GIFs were 4% to 18% larger than gifski's at the highest-quality settings and scored at most 0.01 JOD higher. Without dithering, it bands smooth gradients visibly and scored lower.

Uploading through the X API rather than the website? The API docs also recommend at most 1280×1080, 350 frames and 300 million pixels in total (width × height × frames) ([X media best practices](https://docs.x.com/x-api/media/quickstart/best-practices)). `--height 720` meets the resolution; at 1280×720, 300 million pixels is 325 frames, or 10.8 s at 30 fps.
