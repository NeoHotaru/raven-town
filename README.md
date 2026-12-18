<div align="center">

# RAVEN TOWN (`《渡鸦镇》`)

**A 64-second Gothic 3D animated short film built 100% from pure Python scripts in Blender Cycles — no AI video generators, no manual sculpting, no commercial 3D assets.**

4:3 Academy Ratio (`1440×1080`, 24 fps) · 35mm Eastman Double-X 5222 B&W + Selective Crimson · Hand-Written NumPy XPBD Cloth Physics · MPFB2 Procedural Characters · 38 CC0 Field Recordings

[![Blender 5.1](https://img.shields.io/badge/Blender-5.1.2_Cycles-E87D0D?logo=blender&logoColor=white)](https://www.blender.org/)
[![Pure Python](https://img.shields.io/badge/100%25-Python_Scripts-3776AB?logo=python&logoColor=white)](#project-structure)
[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](LICENSE)
[![Release](https://img.shields.io/badge/Releases-.blend_%2B_Film-crimson)](https://github.com/NeoHotaru/raven-town/releases)

<br />

<img src="docs/stills/01_laven_portrait.jpg" width="49%" alt="Laven Gothic Portrait" />
<img src="docs/stills/02_rose_closeup.jpg" width="49%" alt="Selective Red Rose Close-Up" />

</div>

---

## About

*Raven Town* is an experimental gothic short film adapted from the opening chapter of an original novel. Every scene, building, gnarled tree, raven feather, tombstone, horse, camera move, lighting rig, cloth drape, film grain pass, and audio mix was written programmatically in **pure Python** by an AI coding agent driving headless **Blender 5.1.2 (Cycles)**.

> **Download the final film & `.blend` scene files:**  
> To keep `git clone` lightweight (~1.6 MB), the rendered film (`Raven_Town.mp4`) and ready-to-open `.blend` project files (`S01.blend`–`S10.blend`, `S92.blend`, `S93.blend`) are hosted under [**GitHub Releases**](https://github.com/NeoHotaru/raven-town/releases).

---

## Selected Stills (100% Blender Cycles Python)

<table>
  <tr>
    <td width="50%"><img src="docs/stills/03_graveyard_funeral.jpg" alt="Graveyard Funeral" /><br /><sub><b>S06 — Hypocrisy:</b> Victorian graveyard funeral, procedural gnarled oaks, perched ravens, and XPBD-draped mourners.</sub></td>
    <td width="50%"><img src="docs/stills/04_raven_window.jpg" alt="Raven Window Crash" /><br /><sub><b>S04 — Shattered Omen:</b> Raven smashing through a circular leaded-glass rose window with dynamic flying glass shards.</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/stills/05_crimson_moor.jpg" alt="Crimson Cloak on Moor" /><br /><sub><b>S08 — Crisis:</b> Isolated selective-red velvet cloak crossing a monochrome moor via custom Cycles AOV masking.</sub></td>
    <td width="50%"><img src="docs/stills/06_mourner_portrait.jpg" alt="Elderly Mourner Portrait" /><br /><sub><b>S92 — Character Study:</b> MPFB2 elderly mourner with procedural hair curves, cloth cloak drape, and natural finger-to-brim grip solver.</sub></td>
  </tr>
</table>

---

## Engineering Highlights

1. **Custom NumPy XPBD Cloth Solver ([`src/rt/xpbd.py`](src/rt/xpbd.py) & [`src/rt/gothic.py`](src/rt/gothic.py))**  
   Victorian dresses, velvet mantles, hoods, and funeral cloaks are simulated with a bespoke Extended Position-Based Dynamics solver written in pure NumPy, with body-surface SDF collision offsets and baked shape-key caches.
2. **Procedural Uncanny-Valley Debugging ([`src/rt/eyes.py`](src/rt/eyes.py), [`src/rt/lids.py`](src/rt/lids.py), [`src/rt/skin.py`](src/rt/skin.py), [`src/rt/hair.py`](src/rt/hair.py))**  
   Built on top of the open-source **MPFB2** anatomical base mesh & 163-bone rig:
   - Restricted specular eye-light linking to the **cornea** only (eliminating dead-looking sclera highlights);
   - Sculpted explicit **eyelid ledges** and spawned **Blender Hair Curves** eyelashes along surface normals so they clear the lid skin;
   - Added procedural skin pore micro-roughness, hand tendon relief, and center-parted hair strands.
3. **35mm Eastman Double-X 5222 + Selective Red Compositor ([`src/rt/comp.py`](src/rt/comp.py) & [`src/look.json`](src/look.json))**  
   Every Cycles render outputs a custom `RED` AOV pass. The compositor grades luminance with silver-halide film contrast, halation, vignette, and organic 35mm grain while preserving pure crimson solely on the rose, cloak, and blood sheen.
4. **Offline Voiceover & 38 CC0 Field Recordings ([`src/vo2.py`](src/vo2.py), [`src/mix.py`](src/mix.py), [`CREDITS.md`](CREDITS.md))**  
   Narration is generated offline via **Kokoro v1.0** (`bm_lewis`, with a lead-in silence-trimming trick to remove TTS onset artifacts) and mixed at `-16.7 LUFS` with 38 verified **CC0 1.0** Freesound field recordings.

---

## Shot-by-Shot Breakdown (`64.4 s`, `1,545` frames @ `24 fps`)

| Shot | Script | Frames | Duration | Spoken Narration |
|---|---|---:|---:|---|
| S01 | [`src/s01.py`](src/s01.py) | 187 | 7.79 s | *"When first I came unto this place, all things were quickened with life."* |
| S02 | [`src/s02.py`](src/s02.py) | 199 | 8.29 s | *"There prevailed a spirit of concord, and in serene repose they abided."* |
| S03 | [`src/s03.py`](src/s03.py) | 235 | 9.79 s | *"Therefore did I resolve to dwell in this place, to preach, and to scatter abroad the truth."* |
| S04 | [`src/s04.py`](src/s04.py) | 96 | 4.00 s | *"Yet I was mistaken."* |
| S05 | [`src/s05.py`](src/s05.py) | 200 | 8.33 s | *"For when a certain thing came to pass, all began swiftly to turn downward."* |
| S06 | [`src/s06.py`](src/s06.py) | 92 | 3.83 s | *"Hypocrisy."* |
| S07 | [`src/s07.py`](src/s07.py) | 70 | 2.92 s | *"Death."* |
| S08 | [`src/s08.py`](src/s08.py) | 92 | 3.83 s | *"Crisis."* |
| S09 | [`src/s09.py`](src/s09.py) | 97 | 4.04 s | *"Yet despair came not."* |
| S10 | [`src/s10.py`](src/s10.py) | 181 | 7.54 s | *"For the final hour is not yet appointed."* |
| S11 | [`src/s11.py`](src/s11.py) | 96 | 4.00 s | *(Closing title card)* |

---

## Project Structure

```text
raven-town/
├── src/
│   ├── s01.py ... s11.py      # All 11 shot builders & camera/lighting choreography
│   ├── s91.py, s92.py, s93.py # Hero character studio & portrait look-dev scenes
│   ├── laven.py, mourner.py   # Hero character assembly (Gothic Laven & Victorian Mourner)
│   ├── cast.py, red8.py       # Crowd animation cache & S08 crimson cloak simulation
│   ├── render.py, look.json   # Cycles render driver & per-shot film-grade presets
│   ├── vo2.py, mix.py, subs.py# Offline Kokoro narration, 48kHz CC0 audio mix & ASS subtitles
│   ├── final.sh, compall.sh, assemble.sh # End-to-end render → composite → FFmpeg pipeline
│   └── rt/                    # Reusable procedural 3D engine modules
│       ├── core.py, timing.py # Cycles GPU setup, AOV config, master edit timeline
│       ├── xpbd.py, sim.py    # Custom NumPy XPBD cloth physics & shape-key baking
│       ├── mp.py, skel.py     # MPFB2 human/rig loader & vertex-group extraction
│       ├── skin.py, eyes.py, lids.py, hair.py # Photoreal character shading & hair curves
│       ├── gothic.py, folk.py, garment.py, brim.py # Period costume & hat-grip solvers
│       ├── arch.py, church.py, tomb.py, yard.py    # Gothic architecture & graveyard props
│       ├── raven.py, horse.py, flower.py, nature.py# Procedural fauna, crimson rose & trees
│       └── comp.py            # 35mm Eastman Double-X B&W + selective-red compositor
├── audio/raven_town.ass       # Two-layer soft-halo English subtitles
├── docs/stills/               # Selected 1440×1080 rendered frames
└── CREDITS.md                 # Full attribution list of all 38 CC0 Freesound recordings
```

---

## Reproducing Locally

### Requirements
- **Blender 5.1.2** (GPU-enabled Cycles recommended; CPU works but renders slower)
- **MPFB2** Blender Extension (`2.0.x`, installed via Blender Extensions or pointed to via `MPFB_EXT_DIR`)
- **Python packages** inside Blender's Python or `lib/bpy313`: `numpy`, `scipy`, `Pillow`, `soundfile`
- **FFmpeg / FFprobe** for final video assembly
- *(Optional)* **Kokoro ONNX** (`kokoro-v1.0.onnx` + `voices-v1.0.bin`) for regenerating narration, and the 38 CC0 Freesound files listed in [`CREDITS.md`](CREDITS.md)

### Environment Variables
All local paths are configurable via environment variables (defaults assume repo root and tools in `PATH`):

```bash
export RAVEN_ROOT="$(pwd)"
export BLENDER_BIN="blender"                  # Path to Blender 5.1.2 executable
export MPFB_EXT_DIR="~/.config/blender/5.1/extensions/blender_org"
export MPFB_MODULE="bl_ext.blender_org.mpfb"  # Adjust if installed under another repo name
export FFMPEG_BIN="ffmpeg"
export KOKORO_DIR="./kokoro"                  # Optional: for src/vo2.py
```

### Quick Commands

```bash
# 1. Build a single shot .blend (e.g. Laven hero portrait studio or Shot 01)
bash src/b.sh src/s93.py
bash src/b.sh src/s01.py

# 2. Preview specific frames with the 35mm B&W + selective-red compositor
bash src/pv.sh 93 1,2,3 256 100
bash src/pv.sh 1 1,90 128 60

# 3. Full render → composite → assemble pipeline
bash src/final.sh "01 02 03 04 05 06 07 08 09 10 11"
bash src/compall.sh "01 02 03 04 05 06 07 08 09 10 11"
bash src/assemble.sh
```

---

## License & Credits

- **Source code (`src/`):** Released under the [MIT License](LICENSE).
- **Audio & Fonts:** All 38 sound recordings are **CC0 1.0** from Freesound; font is **IM Fell English** (SIL OFL). See [`CREDITS.md`](CREDITS.md) for every link.
- **Character Base Mesh:** Generated at runtime via [MPFB2](https://static.makehumancommunity.org/mpfb.html) (AGPLv3 / CC0 assets).

---

*Built by [@NeoHotaru0](https://x.com/NeoHotaru0) · Also building [MutuCode](https://github.com/NeoHotaru/mutucode), an open-source DAG multi-agent orchestration platform.*
