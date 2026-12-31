"""Build web-ready media for the site from raw sources.

Raw files live in artifacts/ (git-ignored) or elsewhere on disk; outputs go to media/.
For every entry in MEDIA this writes:
  video:  <id>.mp4 (short silent loop for cards), <id>-full.mp4 (whole clip, compressed),
          <id>.jpg (poster, 4:3 card crop), <id>-t.jpg (240x180 thumb)
  image:  <id>.jpg (1200x900 card crop), <id>-t.jpg (thumb), <id>-full.jpg (fit 1600px)

usage: python tools/build_media.py [--only id1,id2] [--force]
Requires ffmpeg on PATH (or FFMPEG env var) and Pillow.
"""
import os, shutil, subprocess, sys, argparse
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "artifacts"
OUT = ROOT / "media"
HOME = Path.home()
DL = HOME / "Downloads"
SW = HOME / "OneDrive/Documents/work_done/papers_projects/learned_rep_swarm_map/swarm_navigation_latex"
FFMPEG = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or str(next(
    (HOME / "AppData/Local/Microsoft/WinGet/Packages").glob("Gyan.FFmpeg*/*/bin/ffmpeg.exe"), "ffmpeg"))

# id: dict(src, kind, loop=(start, seconds), crop=ffmpeg crop expr applied before scaling,
#          focus=(x, y) for the 4:3 card crop, w=loop width, full_max=seconds cap for the full clip)
# KinesthetIQ: stills only. The videos are private (shared on request) and must never be built into media/.
MEDIA = {
    "kinesthetiq-pick": dict(src=ART / "kinesthetiq_stills/pick.png", kind="image", full=1920, focus=(.12, .5)),
    "kinesthetiq-close": dict(src=ART / "kinesthetiq_stills/close.png", kind="image", full=1920, focus=(.3, .5)),
    "kinesthetiq-can":  dict(src=ART / "kinesthetiq_stills/can.png", kind="image", full=1920, focus=(.3, .5)),
    # --- videos ---
    "ego2sim-wide":    dict(src=DL / "best_ep37_ego_vs_policy.mp4", kind="video", loop=(0, 7.5), w=1280,
                            card=(1200, 450), focus=(.75, .5)),
    "ego-capture":     dict(src=DL / "aims_test1.mp4", kind="video", loop=(0, 10.5), focus=(.6, .5)),
    "franka-lab":      dict(src=DL / "lima_lab2_1.mp4", kind="video", loop=(60, 10), full_max=60),
    "f1tenth-narrow":  dict(src=ART / "f1tenth_narrow.mp4", kind="video", loop=(7, 10), focus=(.7, .6)),
    "f1tenth-test":    dict(src=ART / "f1tenth_test.mp4", kind="video", loop=(2, 8), focus=(.5, .6)),
    "robocon-ballpick":dict(src=ART / "robocon_ballpick_solution.mp4", kind="video", loop=(4, 9)),
    "micromouse-run":  dict(src=ART / "micromouse_run.mp4", kind="video", loop=(10, 10), full_max=39.2),  # last ~4 s is a crash
    "robosoccer":      dict(src=ART / "robosoccer_penalty.mp4", kind="video", loop=(0, 8.3)),
    "fan-qc":          dict(src=ART / "fan_quality_control.mp4", kind="video", loop=(0, 10), focus=(.35, .5)),
    "scribe-run":      dict(src=ART / "autonomy_proj/autonomy_finalProject.mp4", kind="video", loop=(17, 10)),
    "talk-demo":       dict(src=ART / "madhav_kripa/WhatsApp Video 2026-12-27 at 12.28.53 PM.mp4", kind="video", loop=(0, 10), focus=(.5, .6)),
    # --- images ---
    "scribe-samples":  dict(src=ART / "autonomy_proj/figures/samples.png", kind="image"),
    "scribe-lowercase":dict(src=ART / "autonomy_proj/figures/sheet_lowercase.png", kind="image"),
    "scribe-layout":   dict(src=ART / "autonomy_proj/figures/board_layout.png", kind="image"),
    "scribe-glyph":    dict(src=ART / "autonomy_proj/figures/before_after_ae.png", kind="image"),
    "scribe-contact":  dict(src=ART / "autonomy_proj/figures/contact_history.png", kind="image"),
    "talk-group":      dict(src=ART / "madhav_kripa/WhatsApp Image 2026-12-27 at 12.28.53 PM.jpeg", kind="image"),
    "talk-stage":      dict(src=ART / "madhav_kripa/WhatsApp Image 2026-12-27 at 12.28.50 PM.jpeg", kind="image", focus=(.5, .4)),
    "swarm":           dict(src=SW / "murug10.jpg", kind="image", pre_crop=(4, 4, .49, .27)),
    "robocon-line":    dict(src=ART / "robocon_line_following.mp4", kind="video", loop=(3, 9)),
    "robosoccer-team": dict(src=ART / "robosoccer_team.jpeg", kind="image"),
    "robocon-team":    dict(src=ART / "team_robocon.jpeg", kind="image", focus=(.5, .6)),
    "f1tenth-team":    dict(src=DL / "f1tenth_team.jpeg", kind="image", focus=(.5, .6)),
    "makex-world":     dict(src=ART / "bigbang_china_withRobot.jpeg", kind="image"),
    "makex-team":      dict(src=ART / "bigbang_china.jpeg", kind="image"),
    "makex-robot":     dict(src=ART / "bigbang_robot.jpeg", kind="image"),
    "makex-national":  dict(src=ART / "bigbang_award.jpeg", kind="image", focus=(.5, .4)),
    "grade6-elevator": dict(src=ART / "elevator_system_grade6_expo.jpeg", kind="image"),
    "grade6-gears":    dict(src=ART / "gears_grade6_expo.jpeg", kind="image", focus=(.5, .45)),
    "micromouse-1":    dict(src=ART / "micromouse.jpeg", kind="image"),
    "micromouse-2":    dict(src=ART / "micromouse2.jpeg", kind="image"),
    "micromouse-3":    dict(src=ART / "micromouse3.jpeg", kind="image"),
    "micromouse-4":    dict(src=ART / "micromouse4.jpeg", kind="image"),
    "robosoccer-bots": dict(src=ART / "robosoccer_bots.jpeg", kind="image"),
    "scribe-redbull":  dict(src=ART / "autonomy_proj/WhatsApp Video 2026-12-27 at 12.41.05 PM.mp4", kind="video", loop=(60, 10), focus=(.5, .6)),
    "scribe-cat":      dict(src=ART / "autonomy_proj/WhatsApp Video 2026-12-27 at 12.41.24 PM.mp4", kind="video", loop=(15, 10), focus=(.5, .6)),
    "scribe-print":    dict(src=ART / "autonomy_proj/WhatsApp Image 2026-12-27 at 12.41.05 PM (1).jpeg", kind="image"),
    "scribe-merry":    dict(src=ART / "autonomy_proj/WhatsApp Image 2026-12-27 at 12.41.05 PM.jpeg", kind="image"),
    "scribe-sheet":    dict(src=ART / "autonomy_proj/PXL_20261209_203725907.MP.jpg", kind="image", focus=(.5, .3)),
    "rbr-rollouts":    dict(src=ART / "rare_but_right/rollouts.jpg", kind="image", focus=(1, .5)),
    "rbr-kitchen":     dict(src=ART / "rare_but_right/png/kitchen_results.png", kind="image", focus=(.3, .5)),
    "rbr-strategy":    dict(src=ART / "rare_but_right/png/kitchen_strategy.png", kind="image"),
    "rbr-speed":       dict(src=ART / "rare_but_right/png/segment_a_speed.png", kind="image"),
    "rbr-termination": dict(src=ART / "rare_but_right/png/segment_b_termination.png", kind="image"),
    "rbr-clusters":    dict(src=ART / "rare_but_right/png/segment_c_clusters.png", kind="image"),
    "rbr-feature":     dict(src=ART / "rare_but_right/png/segment_c_feature.png", kind="image"),
    "f1tenth-results": dict(src=ART / "f1tenth_leaderboard.png", kind="image", pre_crop=(0, 0, 1, .955), focus=(.5, .35)),
    "rbr-arch":        dict(src=ART / "rare_but_right/architecture.png", kind="image"),
    "me":              dict(src=ART / "me_web.png", kind="image", no_card=True),
}

def ff(*args):
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)

def card_and_thumb(img, mid, focus, size=(1200, 900)):
    ImageOps.fit(img, size, Image.LANCZOS, centering=focus).save(OUT / f"{mid}.jpg", quality=78, optimize=True, progressive=True)
    ImageOps.fit(img, (240, 180), Image.LANCZOS, centering=focus).save(OUT / f"{mid}-t.jpg", quality=72, optimize=True)

def build(mid, m):
    focus = m.get("focus", (.5, .5))
    if m["kind"] == "image":
        img = ImageOps.exif_transpose(Image.open(m["src"])).convert("RGB")
        if "pre_crop" in m:
            x0, y0, fx, fy = m["pre_crop"]; img = img.crop((x0, y0, img.width * fx, img.height * fy))
        full = img.copy(); full.thumbnail((m.get("full", 1600),) * 2, Image.LANCZOS)
        full.save(OUT / f"{mid}-full.jpg", quality=80, optimize=True, progressive=True)
        if not m.get("no_card"): card_and_thumb(img, mid, focus)
        return
    start, dur = m["loop"]
    w = m.get("w", 800)
    vf = (f"crop={m['loop_crop']}," if "loop_crop" in m else "") + f"scale='min({w},iw)':-2,fps=30"
    enc = ["-c:v", "libx264", "-preset", "slow", "-crf", "29", "-pix_fmt", "yuv420p", "-profile:v", "high", "-an", "-map_metadata", "-1", "-movflags", "+faststart"]
    ff("-ss", start, "-t", dur, "-i", m["src"], "-vf", vf, *enc, OUT / f"{mid}.mp4")
    # full clip: long side ≤ 1280, capped duration
    full_vf = "scale='if(gt(iw,ih),min(1280,iw),-2)':'if(gt(iw,ih),-2,min(1280,ih))',fps=30"
    ff(*(["-t", m["full_max"]] if "full_max" in m else []), "-i", m["src"], "-vf", full_vf, *enc, OUT / f"{mid}-full.mp4")
    # card poster = first frame of the loop (cropped); board poster = first frame of the full clip (uncropped)
    tmp = OUT / f"_{mid}.png"
    ff("-i", OUT / f"{mid}.mp4", "-frames:v", "1", tmp)
    img = Image.open(tmp).convert("RGB"); tmp.unlink()
    card_and_thumb(img, mid, focus, m.get("card", (1200, 900)))
    ff("-ss", "0.5", "-i", OUT / f"{mid}-full.mp4", "-frames:v", "1", tmp)
    Image.open(tmp).convert("RGB").save(OUT / f"{mid}-p.jpg", quality=72, optimize=True, progressive=True); tmp.unlink()

def write_manifest():
    """media/manifest.js: which ids are videos, their length and aspect, so the page needs no hand-kept lists."""
    import json
    ffprobe = str(Path(FFMPEG).with_name("ffprobe" + Path(FFMPEG).suffix))
    out = {}
    for mid, m in MEDIA.items():
        if m["kind"] == "video" and (OUT / f"{mid}-full.mp4").exists():
            r = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                                "-of", "json", str(OUT / f"{mid}-full.mp4")], capture_output=True, text=True, check=True)
            j = json.loads(r.stdout); s = j["streams"][0]; d = float(j["format"]["duration"])
            out[mid] = {"v": 1, "d": f"{int(d // 60)}:{int(round(d % 60)):02d}", "ar": round(s["width"] / s["height"], 3)}
        elif m["kind"] == "image" and (OUT / f"{mid}-full.jpg").exists():
            w, h = Image.open(OUT / f"{mid}-full.jpg").size
            out[mid] = {"ar": round(w / h, 3)}
    (OUT / "manifest.js").write_text("// generated by tools/build_media.py\nwindow.MEDIA = " + json.dumps(out, separators=(",", ":")) + ";\n", encoding="utf-8")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--only"); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    ids = a.only.split(",") if a.only else list(MEDIA)
    for mid in ids:
        m = MEDIA[mid]
        if not m["src"].exists(): print(f"MISSING {mid}: {m['src']}"); continue
        if not a.force and (OUT / f"{mid}-t.jpg").exists() and (OUT / f"{mid}-t.jpg").stat().st_mtime > m["src"].stat().st_mtime and not m.get("no_card"):
            continue
        build(mid, m)
        size = sum(f.stat().st_size for f in OUT.glob(f"{mid}*"))
        print(f"{mid:18} {size/1024:7.0f} KB")
    write_manifest()
    total = sum(f.stat().st_size for f in OUT.iterdir())
    print(f"media/ total: {total/1024/1024:.1f} MB")
