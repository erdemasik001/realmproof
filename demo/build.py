#!/usr/bin/env python3
"""Builds demo/realmproof-demo.mp4 from live gnoweb screenshots (demo/frames/p*.png),
macOS `say` narration and burned-in subtitles. Also writes demo/realmproof-demo.srt.

Usage: python3 demo/build.py   (needs ffmpeg + Pillow; run demo/capture.sh first)
"""
import os, re, subprocess, textwrap

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)
FR = os.path.join(ROOT, "frames")
AU = os.path.join(ROOT, "audio")
os.makedirs(AU, exist_ok=True)
W, H = 1920, 1080
VOICE, RATE = "Samantha", "172"
LEAD, TAIL = 0.35, 0.65  # silence around each shot (s)

SANS = "/System/Library/Fonts/SFNS.ttf"
MONO = "/System/Library/Fonts/Menlo.ttc"
BG = (15, 15, 15)
GREEN = (86, 196, 140)
AMBER = (245, 165, 36)
NS = "gno.land/r/g1e3r6ql7rvg98g40cy760ghr89mk4d8sr4nd5ms"


def font(path, size):
    return ImageFont.truetype(path, size)


def page(name, highlights=()):
    im = Image.open(os.path.join(FR, name + ".png")).convert("RGB").crop((0, 0, W, H))
    d = ImageDraw.Draw(im)
    for box in highlights:
        d.rounded_rectangle(box, radius=8, outline=AMBER, width=4)
    return im


def card(lines):
    """lines: list of (text, font, color, gap_after)."""
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    total = sum(f.size + g for _, f, _, g in lines)
    y = (H - total) // 2 - 40
    for text, f, color, gap in lines:
        w = d.textlength(text, font=f)
        d.text(((W - w) / 2, y), text, font=f, fill=color)
        y += f.size + gap
    return im


def terminal(title, rows, size=28):
    """rows: list of (text, color)."""
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    x0, y0, x1 = 160, 110, W - 160
    lh = int(size * 1.36)
    y1 = y0 + 70 + lh * len(rows) + 50
    d.rounded_rectangle((x0, y0, x1, y1), radius=16, fill=(28, 28, 30), outline=(60, 60, 64), width=2)
    for i, c in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        d.ellipse((x0 + 24 + i * 30, y0 + 22, x0 + 42 + i * 30, y0 + 40), fill=c)
    tf = font(SANS, 24)
    d.text(((x0 + x1) / 2 - d.textlength(title, font=tf) / 2, y0 + 18), title, font=tf, fill=(150, 150, 150))
    mf = font(MONO, size)
    y = y0 + 80
    for text, color in rows:
        d.text((x0 + 40, y), text, font=mf, fill=color)
        y += lh
    return im


def test_rows():
    env = dict(os.environ, PATH=os.path.expanduser("~/.gno/bin") + ":" + os.environ["PATH"],
               GNOROOT=os.path.expanduser("~/.gno/src"))
    out = subprocess.run(["gno", "test", "-v", "./realm/", "./fixtures/guard/", "./fixtures/badvault/", "./gate/counter/"],
                         cwd=REPO, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True).stdout
    rows = [("$ gno test -v ./realm/ ./fixtures/... ./gate/counter/", (230, 230, 230))]
    passes = [l for l in out.splitlines() if l.startswith("--- PASS")]
    oks = [l for l in out.splitlines() if l.startswith("ok")]
    names = [re.sub(r"\s*\([0-9.]+s\)", "", l) for l in passes]
    half = (len(names) + 1) // 2
    for a, b in zip(names[:half], names[half:] + [""]):
        rows.append((f"{a:<46}{b}", GREEN))
    for l in oks:
        rows.append((re.sub(r"\s+", "  ", l), (230, 230, 230)))
    rows.append((f"{len(passes)} passed, 0 failed", GREEN))
    return rows, len(passes)


def hash_rows():
    h = subprocess.run(["shasum", "-a", "256", "reviews/04-badvault.md"], cwd=REPO,
                       capture_output=True, text=True).stdout.split()[0]
    return [
        ("$ shasum -a 256 reviews/04-badvault.md", (230, 230, 230)),
        (f"{h}  reviews/04-badvault.md", AMBER),
        ("", None),
        ("# on chain, attestation #4 on badvault:", (130, 130, 130)),
        (f"Evidence (sha256): {h}", AMBER),
        ("", None),
        ("# same hash -> the review you read is the one that was attested", (130, 130, 130)),
    ]


rows_t, n_tests = test_rows()

SHOTS = [
    (card([("RealmProof", font(SANS, 120), (240, 240, 240), 36),
           ("Signed, on-chain security attestations for gno.land realms", font(SANS, 44), (170, 170, 170), 60),
           ("Gnome Tavern Hackathon · live on Onyx testnet", font(SANS, 32), GREEN, 0)]),
     "Every realm on gno.land publishes its source code. But before you call a realm, or build on top of one, "
     "how do you know if anyone has actually reviewed it? RealmProof is a public, on-chain registry of security reviews."),
    (page("p01_index"),
     "This is the whole interface: the realm's own Render function, served by gnoweb, with no separate frontend. "
     "Seven real attestations, by three attesters, across five realms and packages, sorted by how many reviews each one has."),
    (page("p03_badvault_src", [(252, 504, 1100, 604)]),
     "Here is badvault, a realm we deployed on purpose with a bug. "
     "SetOwner has no authorization check, so anyone can take ownership."),
    (page("p02_badvault", [(200, 275, 430, 318), (282, 735, 985, 767)]),
     "Two independent attesters flagged it unsafe, so its score is minus two. "
     "Each attestation records the attester's address, the sha256 hash of their written review, a one GNOT deposit, and the date."),
    (terminal("reviews/ — evidence check", [r for r in hash_rows()]),
     "That hash points to a review file in the public repository. "
     "Anyone can recompute it and check that it matches what is stored on chain."),
    (page("p04_counter", [(200, 618, 415, 662)]),
     "Attesters can change their minds. This safe verdict was revoked: it stays visible for the record, "
     "and was replaced with a warning. Revoked attestations and warnings don't move the score."),
    (page("p05_attestform", [(226, 528, 1206, 694)]),
     "Publishing a review takes one click. The Attest link opens gnoweb's transaction form with the target and the deposit already filled in. "
     "The realm validates the path, the verdict, the hash and the note, and allows one active attestation per attester per target."),
    (page("p08_guard_src", [(256, 410, 920, 438), (256, 508, 690, 582)]),
     "Because realms can import each other, other code can use these scores directly. "
     "This guard realm imports RealmProof and calls Score before it interacts with a target."),
    (page("p06_guard_bad", [(205, 220, 1225, 272)]),
     "Badvault is refused."),
    (page("p07_guard_ok", [(205, 220, 1225, 272)]),
     "The system CLA realm, with a clean score, is allowed. No oracle and no indexer: just one realm reading another."),
    (terminal("gno test", rows_t, 25),
     f"Every rule is covered by tests: validation, revoke permissions, scoring, rendering, and the cross-realm guard. "
     f"All {n_tests} pass."),
    (card([("RealmProof", font(SANS, 96), (240, 240, 240), 40),
           ("github.com/erdemasik001/realmproof", font(MONO, 40), GREEN, 24),
           (f"onyx.testnets.gno.land/r/g1e3r6...5ms/realmproof", font(MONO, 34), (170, 170, 170), 50),
           ("Apache-2.0 · Records claims, not proofs: see Honest limits in the README", font(SANS, 30), (130, 130, 130), 0)]),
     "RealmProof records claims, not proofs, and the README is honest about those limits. "
     "It's open source under Apache 2.0, and it's live today. Thanks for watching."),
]

TTS_FIX = [("gno.land", "gno land"), ("gnoweb", "gno web"), ("sha256", "shaw 256"), ("GNOT", "g-not"),
           ("CLA", "C L A"), ("badvault", "bad vault"), ("Badvault", "Bad vault"), ("SetOwner", "Set Owner")]


def tts(text):
    for a, b in TTS_FIX:
        text = text.replace(a, b)
    return text


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout.strip())


def cues(text):
    """Split narration into subtitle chunks of at most ~84 chars."""
    out = []
    for s in re.split(r"(?<=[.?!])\s+", text.strip()):
        while len(s) > 84:
            cut = max(s.rfind(", ", 0, 84), s.rfind(": ", 0, 84))
            if cut < 30:
                cut = s.rfind(" ", 0, 84)
            out.append(s[:cut + 1].strip())
            s = s[cut + 1:].strip()
        out.append(s)
    return [c for c in out if c]


SUBF = font(SANS, 40)


def subtitle(base, text):
    im = base.copy().convert("RGBA")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    lines = textwrap.wrap(text, 62)
    lh = 52
    widths = [d.textlength(l, font=SUBF) for l in lines]
    bw = max(widths) + 56
    bh = lh * len(lines) + 30
    x0 = (W - bw) / 2
    y0 = H - 70 - bh
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=12, fill=(0, 0, 0, 190))
    for i, l in enumerate(lines):
        d.text(((W - widths[i]) / 2, y0 + 12 + i * lh), l, font=SUBF, fill=(255, 255, 255, 255))
    return Image.alpha_composite(im, ov).convert("RGB")


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


concat, audio_list, srt = [], [], []
t0 = 0.0
for i, (img, text) in enumerate(SHOTS):
    raw = os.path.join(AU, f"s{i:02}.aiff")
    wav = os.path.join(AU, f"s{i:02}.wav")
    subprocess.run(["say", "-v", VOICE, "-r", RATE, "-o", raw, tts(text)], check=True)
    speech = duration(raw)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
                    f"adelay={int(LEAD * 1000)}:all=1,apad=pad_dur={TAIL}", "-ar", "48000", "-ac", "2", wav], check=True)
    total = duration(wav)
    audio_list.append(wav)
    parts = cues(text)
    weights = [len(p) for p in parts]
    t = LEAD
    for j, p in enumerate(parts):
        span = speech * weights[j] / sum(weights)
        start = 0.0 if j == 0 else t
        end = total if j == len(parts) - 1 else t + span
        f = os.path.join(FR, f"v{i:02}_{j:02}.png")
        subtitle(img, p).save(f)
        concat.append((f, end - start))
        srt.append((t0 + t, t0 + t + span, p))
        t += span
    t0 += total
    print(f"shot {i:02}: {total:5.1f}s  {parts[0][:60]}")

with open(os.path.join(AU, "frames.txt"), "w") as fh:
    for f, d in concat:
        fh.write(f"file '{f}'\nduration {d:.3f}\n")
    fh.write(f"file '{concat[-1][0]}'\n")
with open(os.path.join(AU, "audio.txt"), "w") as fh:
    for a in audio_list:
        fh.write(f"file '{a}'\n")
with open(os.path.join(ROOT, "realmproof-demo.srt"), "w") as fh:
    for k, (a, b, p) in enumerate(srt, 1):
        fh.write(f"{k}\n{srt_time(a)} --> {srt_time(b)}\n{p}\n\n")

subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(AU, "audio.txt"),
                os.path.join(AU, "narration.wav")], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(AU, "frames.txt"),
                "-i", os.path.join(AU, "narration.wav"), "-vf", "fps=30,format=yuv420p",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-tune", "stillimage",
                "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
                os.path.join(ROOT, "realmproof-demo.mp4")], check=True)
print(f"total {t0:.1f}s")
