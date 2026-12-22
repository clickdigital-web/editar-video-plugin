# editar-video-plugin

Claude Code plugin for video editing, with the `editar`, `marca`, `legendar` and `cortar` skills.

**From raw footage to a finished, on-brand Reel.** A [Claude Code](https://code.claude.com) plugin that runs the whole editing workflow in phases:

- sets up its own environment;
- studies the client's visual identity (website, Instagram, logo);
- analyzes and researches references;
- cuts by speech or by montage;
- adds motion graphics and word-by-word captions in the brand's colors and fonts;
- adds licensed sound;
- renders, checks its own output and exports.

The plugin speaks Brazilian Portuguese by default. Phase guides and script help are in Portuguese.

## Install

```
/plugin marketplace add clickdigital-web/editar-video-plugin
/plugin install editar-video@click-video
```

Then open Claude Code in a working folder, put footage in `vid-1/bruto/`, and run `/editar-video:editar vid-1`.

## Skills
- `/editar-video:editar`: the full workflow below.
- `/editar-video:marca`: create, update, check, import or export a client's brand kit (shareable zip, folder or git URL).
- `/editar-video:legendar`: on-brand captions only (video + `.srt`).
- `/editar-video:cortar`: cutting only (silences, filler, retakes, or a montage of takes).

All skills share one rule set (`skills/editar/regras.md`).

## Full workflow phases
0. Environment check and auto-install: Node, ffmpeg, Python, Whisper, yt-dlp, Remotion, HyperFrames.
1. Brief.
2. Brand identity → `<client>/marca/brand.json` and a brand board (approval). Every client also gets a mandatory `marca.md` + `padrao.md` (approved editing standard), and the workspace a `padrao-geral.md` and `CLAUDE.md`, finalized at export so later sessions reuse them.
3. References: download (TikTok, YouTube and Meta Ad Library, no login), self-sourced references for the client's niche, style variation across the client's videos, rhythm, energy and beat analysis, effect research (approval).
4. Cut. Speech mode uses word-level transcription; montage mode uses shots and beats (approval). The voice is then always cleaned up: noise reduction (DeepFilterNet or ffmpeg RNNoise), presence EQ, de-essing and steady level, with a before/after clip.
5. Motion and captions. Remotion composes the video; HyperFrames registry blocks are used when available.
6. Audio: a page with 3–4 music tracks (alone and under the real speech) and SFX options; the user picks by listening, every video. Licenses go to a credits file; music ducks under speech automatically (approval).
7. Preview, render and self-check of cuts, captions, colors and loudness (approval).
8. Export: -14 LUFS MP4, `.srt` and credits.

## Automatic updates (recommended)
Claude Code keeps auto-update **off** for third-party marketplaces, and the marketplace cannot turn it on for you. Turn it on once: ask Claude to do it, use `/plugin` → **Marketplaces** → `click-video` in the terminal, or set `"autoUpdate": true` next to `source` in `~/.claude/settings.json` (merge it with what is already there):

```json
{
  "extraKnownMarketplaces": {
    "click-video": {
      "source": { "source": "github", "repo": "clickdigital-web/editar-video-plugin" },
      "autoUpdate": true
    }
  }
}
```

You can also add this block before installing, then run the usual `marketplace add` and `install` commands. To update by hand, run these in order and start a new session:

```
claude plugin marketplace update click-video
claude plugin update editar-video@click-video
```

## Requirements and costs
Claude Code (desktop app recommended) on Windows, macOS or Linux. Python, Node 22+ and ffmpeg are installed automatically if missing.

Everything is free by default: local Whisper, Remotion, HyperFrames and ffmpeg. Voice-over for videos without recorded speech uses the ElevenLabs connector (free monthly quota, non-commercial on the free plan), with the Gemini API as an alternative. Optional paid services are ElevenLabs Scribe, the Gemini-based collage b-roll and the Remotion company license. Remotion is free for individuals and teams of up to 3 people.

Third-party license notes (onetake and lemo-opuscar are non-commercial) and credits are in the [Portuguese README](README.md).

## License
[MIT](LICENSE) © Click
