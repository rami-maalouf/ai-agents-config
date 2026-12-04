# hd-gif

An agent skill that makes high-quality GIFs from video with [gifski](https://gif.ski), sized for posting on X: up to 1920×1080 at 30 fps, at the best settings that fit X's 15 MB limit.

- [`SKILL.md`](SKILL.md) is what the agent reads: when to use the skill, how to run it, and the measurements behind its choices.
- [`scripts/make-gif`](scripts/make-gif) does the work and runs without an agent too: `scripts/make-gif recording.mov` writes `recording.gif`, and `--help` lists every option.
- [`benchmark/run`](benchmark/run) reproduces the measurements in `SKILL.md`.

## Install

This copy is based on [ide/hd-gif at `0e4e0d6`](https://github.com/ide/hd-gif/tree/0e4e0d619e49464509f5dd489797fead4c45ba19).
From the `ai-agents-config` checkout on each Mac, run:

```sh
brew install ffmpeg gifski jpeg-xl
bash setup_symlinks.sh --hd-gif-only
```

Type `/hd-gif` in Claude Code, Cursor, Grok Build, Gemini CLI, or Antigravity,
`$hd-gif` in Codex, and `@hd-gif` in OpenCode v2. Gemini CLI uses a custom
command so the skill stays outside its automatic skill discovery. HDR
conversion uses macOS VideoToolbox.
