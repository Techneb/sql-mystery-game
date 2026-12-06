#!/usr/bin/env python3
"""Closing films, version 2 (prototype, 2026-12-04): re-cut from the same OpenGen clips, no new generation.

What changes from assemble-video*.sh: a title card and an end card that say what happened; name captions the
first time someone appears; pauses frozen into the lip-synced dialogue so lines do not run into each other;
hard cuts through a short dip instead of 0.8 s dissolves (no ghosted faces under a subtitle); large upright
subtitles on a dark band (readable at phone width); speaker names on off-screen lines; loudness to -16 LUFS.

The local ffmpeg has no drawtext/libass, so every caption is a PNG drawn by headless Chrome and overlaid.
Usage: python3 films_v2.py part1|part2 CLIPDIR OUTDIR [--lang fr|es]
--lang burns in that language's cards, names and subtitles (docs/mockups/films_<lang>.json, keyed by the English
text; a missing one fails) over the same English voices.
CLIPDIR holds s1..sN.mp4 and nar*.mp4 (assets-source/part1|part2, renamed as in assemble-video*.sh).
"""
import subprocess, sys, html, os, json

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
NORM = "scale=1280:720,setsar=1,fps=24,format=yuv420p"
INK, PAPER = "#2b2118", "#F3E9D2"

# A shot: clip, pieces [(from, to, freeze_after)], video filter extra, clip-audio volume,
# subs [(clip_time_from, clip_time_to, text)] in the clip's own time (pieces map them), name caption.
# A card: ("card", seconds, title, body).
PART1 = dict(
    shots=[
        ("card", 4.0, "The Boat Train", "Gare du Nord, Paris. 20 May 1912."),
        dict(clip="s1", pieces=[(0, 5.6, 0)], vol=0.35,
             nar=[("nar1", 0.0, 4.42, 0.4, "Paris. The Gare du Nord, the twentieth of May, 1912.")]),
        dict(clip="s2", pieces=[(0, 4, 0.6)], vol=0.35, vf="delogo=x=1120:y=670:w=125:h=48",
             name=(0.2, 4.4, "Rupert Blakeney, alias Lupin"),
             nar=[("nar1", 4.58, 7.75, 0.5, "Mr. Rupert Blakeney, of Bath, had a train to catch.")]),
        dict(clip="s3", pieces=[(0, 6, 0.4)], vol=0.35, name=(0.2, 4.0, "Inspector Ganimard"),
             nar=[("nar2", 0.0, 2.02, 0.4, "Inspector Ganimard was early."),
                  ("nar2", 2.05, 4.38, 3.0, "Lupin had asked him not to be late.")]),
        dict(clip="s4", pieces=[(0, 4.16, 0.7), (4.16, 5.6, 0.9)], vol=1.0, vf="crop=782:440:250:0",
             subs=[(0.0, 4.16, "'Mr. Blakeney. You are under arrest.'"), (4.16, 5.6, "'Delighted, Inspector.'")]),
        dict(clip="s5", pieces=[(0, 6, 0.6)], vol=0.35,
             nar=[("nar2", 4.55, 5.80, 3.3, "The case was empty.")]),
        dict(clip="s6", pieces=[(0, 4, 0.4)], vol=0.35, vf="delogo=x=6:y=668:w=135:h=48",
             nar=[("nar3", 2.80, 5.70, 0.5, "Lupin was taken. The stone was not.")]),
        # paid 2026-12-04: the boat train leaves (Veo 3.1, 4 s) under the corrected narrator line (nar4)
        dict(clip="s7", pieces=[(0, 4, 1.6)], vol=0.3,
             nar=[("nar4", 0.0, 3.85, 0.6, "The Blue Star had left the day before, in a trunk.")]),
    ])

PART2 = dict(
    shots=[
        ("card", 4.0, "Case Closed, Twice", "The Ritz, Paris. June 1912."),
        dict(clip="s1", pieces=[(0, 4, 1.8)], vol=0.4,
             nar=[("nar", 0.0, 2.92, 0.3, "Forty thousand francs went through seven banks."),
                  ("nar", 2.92, 4.95, 3.4, "They came home to the Comtesse.")]),
        ("card", 6.5, "", "The Blue Star was worth 40,000 francs and insured for 300,000. The Comtesse paid Lupin to steal it."),
        dict(clip="s2", pieces=[(0, 1.3, 0.6), (1.3, 6, 0)], vol=1.0, name=(0.1, 4.5, "The Comtesse and Inspector Ganimard"),
             subs=[(0.0, 1.3, "'Tea, Inspector?'"), (1.3, 3.9, "'No, thank you, Madame.'")]),
        # paid 2026-12-04: Ganimard's line re-voiced with "three hundred thousand" (s3b), then the old shot from "Arithmetic"
        dict(clip="s3b", pieces=[(0, 3.85, 0.8)], vol=1.0, cut_out=True,
             subs=[(0.0, 3.85, "'Sold for forty thousand. Insured for three hundred thousand.'")]),
        dict(clip="s3", pieces=[(3.37, 4.95, 0.9), (4.95, 8, 0.6)], vol=1.0, cut_in=True,
             subs=[(3.37, 4.95, "'Arithmetic, Inspector.'"),
                   (4.95, 8.0, "'Madame la Comtesse, you are under arrest.'")]),
        dict(clip="s4", pieces=[(0, 3.15, 0.8), (3.15, 6, 0.6)], vol=1.0,
             subs=[(0.0, 3.15, "'I do hope your prison is warm, Inspector.'"), (3.15, 6.0, "'Case closed. Twice.'")]),
        dict(clip="s5", pieces=[(0, 6, 0.4)], vol=1.0, vf="delogo=x=1155:y=668:w=110:h=46",
             name=(0.1, 4.5, "London. Lupin, free again"),
             subs=[(0.0, 4.2, "'To the Prefecture of Police, Paris. For the curious clerk.'")]),
        dict(clip="s6", pieces=[(0, 4, 0.8)], vol=0.5, vf="delogo=x=1188:y=670:w=88:h=46",
             nar=[("nar", 4.92, 7.95, 0.4, "Enclosed, a photograph. No message.")]),
        dict(clip="s7", pieces=[(0, 2.39, 0.6), (2.39, 4.31, 0.5), (4.31, 6, 1.4)], vol=1.0,
             subs=[(0.0, 2.39, "Ganimard: 'Your new desk, clerk.'"), (2.39, 4.31, "Ganimard: 'It has a window.'"),
                   (4.31, 6.0, "Ganimard: 'Do not get used to it.'")]),
        ("card", 5.0, "", "Lupin stole the stone. The Comtesse paid him to. Two cases, both closed."),
    ])

FONT = "Georgia, serif"  # no quotes: it sits inside single-quoted style attributes


def png(path, body, opaque=False):
    page = path + ".html"
    bg = PAPER if opaque else "transparent"
    with open(page, "w") as f:
        f.write(f"<html><body style='margin:0;width:1280px;height:720px;background:{bg};overflow:hidden'>{body}</body></html>")
    args = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1280,720",
            f"--screenshot={path}", "file://" + page]
    if not opaque:
        args.insert(4, "--default-background-color=00000000")
    subprocess.run(args, check=True, capture_output=True)


def sub_png(path, text):
    png(path, "<div style='position:absolute;bottom:34px;left:60px;right:60px;text-align:center'>"
        f"<span style='font:700 46px/1.45 {FONT};color:#FFF7E6;background:rgba(10,6,2,.78);padding:6px 20px;"
        f"border-radius:8px;-webkit-box-decoration-break:clone;box-decoration-break:clone'>{html.escape(text)}</span></div>")


def name_png(path, text):
    png(path, "<div style='position:absolute;top:30px;left:34px'>"
        f"<span style='font:italic 700 34px {FONT};color:{INK};background:rgba(243,233,210,.92);padding:6px 16px;"
        f"border-left:6px solid #9b1c1c;border-radius:4px'>{html.escape(text)}</span></div>")


def card_png(path, title, body):
    t = f"<div style='font:700 76px {FONT};margin-bottom:26px'>{html.escape(title)}</div>" if title else ""
    size = 40 if title else 50
    png(path, f"<div style='height:720px;display:flex;flex-direction:column;justify-content:center;align-items:center;"
        f"text-align:center;color:{INK};padding:0 130px;box-sizing:border-box;border:14px double {INK}'>{t}"
        f"<div style='font:{'italic ' if title else ''}{size}px/1.4 {FONT}'>{html.escape(body)}</div></div>", opaque=True)


TR = None  # films_<lang>.json, or None for English


def T(text):
    if TR is None or not text:
        return text
    if text not in TR:
        sys.exit(f"films_v2: no translation for {text!r}")
    return TR[text]


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def build(part, clips, out):
    spec = PART1 if part == "part1" else PART2
    os.makedirs(out, exist_ok=True)
    w = os.path.join(out, "work")
    os.makedirs(w, exist_ok=True)
    pieces, overlays, voice, t, k = [], [], [], 0.0, 0
    DIP = 0.25
    for shot in spec["shots"]:
        if isinstance(shot, tuple):
            _, dur, title, body = shot
            img = f"{w}/card{k}.png"; card_png(img, T(title), T(body))
            p = f"{w}/p{k:02d}.mp4"
            ff("-loop", "1", "-t", str(dur), "-i", img, "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo",
               "-vf", f"{NORM},fade=in:d=0.4,fade=out:st={dur-0.4}:d=0.4", "-c:v", "libx264", "-crf", "16", "-c:a", "pcm_s16le", "-shortest",
               p.replace(".mp4", ".mkv"))
            pieces.append(p.replace(".mp4", ".mkv")); t += dur; k += 1
            continue
        src = f"{clips}/{shot['clip']}.mp4"
        starts = []  # (clip_from, clip_to, absolute start)
        n = len(shot["pieces"])
        for i, (a, b, hold) in enumerate(shot["pieces"]):
            dur = b - a + hold
            vf = NORM + ("," + shot["vf"] if shot.get("vf") else "")
            vf = vf.replace(NORM + ",crop", "crop") + ("," + NORM if "crop" in vf else "")
            vf += f",tpad=stop_mode=clone:stop_duration={hold}"
            if i == 0 and not shot.get("cut_in"): vf += f",fade=in:d={DIP}"
            if i == n - 1 and not shot.get("cut_out"): vf += f",fade=out:st={dur-DIP}:d={DIP}"
            af = (f"aresample=48000,aformat=channel_layouts=stereo,volume={shot['vol']},afade=t=in:d=0.04,"
                  f"afade=t=out:st={b-a-0.08}:d=0.08,apad=whole_dur={dur}")
            p = f"{w}/p{k:02d}.mkv"
            ff("-ss", str(a), "-t", str(b - a), "-i", src, "-vf", vf, "-af", af, "-t", str(dur),
               "-c:v", "libx264", "-crf", "16", "-c:a", "pcm_s16le", p)
            pieces.append(p); starts.append((a, b, t)); t += dur; k += 1
        shot_start = starts[0][2]
        for (sa, sb, text) in shot.get("subs", []):
            for (a, b, at) in starts:
                if a <= sa < b:
                    s0 = at + (sa - a)
                    # show until the next line starts (pauses included), never past the shot
                    s1 = at + (min(sb, b) - a) + ([h for (pa, pb, h) in shot["pieces"] if pa == a][0])
                    overlays.append(("sub", T(text), s0 + 0.05, s1 - 0.1))
        for (nf, a, b, at, text) in shot.get("nar", []):
            voice.append((nf, a, b, shot_start + at))
            overlays.append(("sub", T(text), shot_start + at, shot_start + at + (b - a) + 0.5))
        if shot.get("name"):
            na, nb, text = shot["name"]
            overlays.append(("name", T(text), shot_start + na, shot_start + nb))
    total = t
    subs = sorted((o for o in overlays if o[0] == "sub"), key=lambda o: o[2])
    for i in range(len(subs) - 1):  # a line leaves before the next one comes in, never under it
        if subs[i][3] > subs[i + 1][2] - 0.05:
            j = overlays.index(subs[i]); overlays[j] = subs[i] = (*subs[i][:3], subs[i + 1][2] - 0.05)
    with open(f"{w}/list.txt", "w") as f:
        f.writelines(f"file '{p}'\n" for p in pieces)
    ff("-f", "concat", "-safe", "0", "-i", f"{w}/list.txt", "-c", "copy", f"{w}/joined.mkv")
    # narration on top of the clips' own sound, then loudness to -16 LUFS
    ins, fl = ["-i", f"{w}/joined.mkv"], ""
    for i, (nf, a, b, at) in enumerate(voice, 1):
        ins += ["-i", f"{clips}/{nf}.mp4"]
        fl += (f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
               f"afade=t=in:d=0.03,afade=t=out:st={b-a-0.12}:d=0.12,adelay={int(at*1000)}:all=1[n{i}];")
    mix = "[0:a]" + "".join(f"[n{i}]" for i in range(1, len(voice) + 1))
    fl += f"{mix}amix=inputs={len(voice)+1}:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=9[a];"
    # captions: each a looped PNG, faded in and out at its own time
    vchain, last = "", "0:v"
    for j, (kind, text, s0, s1) in enumerate(overlays):
        img = f"{w}/ov{j}.png"
        (sub_png if kind == "sub" else name_png)(img, text)
        idx = len(voice) + 1 + j
        ins += ["-loop", "1", "-t", f"{total:.2f}", "-i", img]
        vchain += (f"[{idx}:v]format=rgba,fade=t=in:st={s0:.2f}:d=0.2:alpha=1,fade=t=out:st={s1-0.2:.2f}:d=0.2:alpha=1[o{j}];"
                   f"[{last}][o{j}]overlay=0:0:shortest=1:enable='between(t,{s0:.2f},{s1:.2f})'[v{j}];")
        last = f"v{j}"
    vchain += f"[{last}]format=yuv420p[v]"
    ff(*ins, "-filter_complex", fl + vchain, "-map", "[v]", "-map", "[a]", "-t", f"{total:.2f}",
       "-c:v", "libx264", "-crf", "25", "-preset", "slow", "-profile:v", "high", "-movflags", "+faststart",
       "-c:a", "aac", "-b:a", "96k", f"{out}/{part}.mp4")
    print(f"{out}/{part}.mp4  {total:.1f} s")


if __name__ == "__main__":
    if "--lang" in sys.argv:
        lang = sys.argv[sys.argv.index("--lang") + 1]
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"films_{lang}.json"), encoding="utf-8") as f:
            TR = json.load(f)
    build(sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]))
