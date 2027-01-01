# CODECLASSROOM STUDIO — ENVIRONMENT AUDIT

**Audit Date:** 2027-01-01 (UTC)  
**Host OS:** Ubuntu 24.04.5 LTS (Noble Numbat)  
**Kernel:** `Linux devbox 6.18.65 #1-DevBox SMP PREEMPT_DYNAMIC x86_64 GNU/Linux`  
**Workspace Root:** `/home/antigravity/SUDHANSHU-ITHEAD/Antigravity-Reels-Studio/CODECLASSROOM_STUDIO`

## 1. Hardware Summary

| Component | Detected Value |
|---|---|
| Architecture | `x86_64` |
| CPU | Intel(R) Xeon(R) CPU @ 2.30GHz — **4 cores** (1 thread/core, 4 cores/socket) |
| CPU Instruction Sets | AVX, AVX2, FMA, SSE4.2, AES |
| RAM | **15 GiB** total (~14 GiB available at audit time) |
| Swap | **8.0 GiB** total (0 B used) |
| Disk (`/`) | **98 GiB** total, 8.1 GiB used, **85 GiB available** (9% used) |
| GPU | **None visible** (`nvidia-smi` not found; `/dev/dri` does not exist) |
| Display | Headless (no physical display; virtual framebuffer `xvfb` installed as needed) |

> **Note vs. Historical Audit:** Previous historical notes reported Debian 12, 2 cores, 8 GB RAM, 20 GB disk, Python 3.11, and restricted network. Current live verification confirms an upgraded Ubuntu 24.04.5 LTS host with 4 CPU cores, 15 GiB RAM, 85 GiB free disk, Python 3.12.16, sudo access, and live outbound HTTPS connectivity.

## 2. Permissions & Security

- **User:** `uid=1001(antigravity) gid=1001(antigravity) groups=1001(antigravity),27(sudo),990(docker)`
- **Sudo:** `SUDO: OK` (authorised non-interactive sudo available)
- **Workspace Permissions:** Read/write for `antigravity`
- **Original Logo Backup:** Copied read-only (`chmod 444`) with SHA-256 checksums recorded in `BACKUPS/CHECKSUMS.sha256`

## 3. Network Connectivity

- `https://github.com`: `HTTP/2 200` (Verified)
- `https://pypi.org`: `HTTP/2 200` (Verified)
- Outbound HTTPS downloads for official fonts, packages, and TTS verified as reachable.

## 4. Pre-installed Software (Before Studio Install)

| Tool | Status | Version |
|---|---|---|
| Python | Available | `Python 3.12.16` (`/opt/pyenv/shims/python3`) |
| pip | Available | `pip 26.3` |
| Node.js | Available | `v22.23.5` |
| npm | Available | `12.2.2` |
| Git | Available | `git version 2.56.1` |
| Google Chrome | Available | `158.0.8127.36` |
| FFmpeg / FFprobe | Not found initially | Installing via `apt-get` |
| Blender | Not found initially | Installing via `apt-get` |
| Manim | Not found initially | Installing in Python studio environment |
| ImageMagick | Not found initially | Installing via `apt-get` |

## 5. Rendering Strategy (CPU-Optimised Headless Pipeline)

Because no hardware GPU (`/dev/dri` or NVIDIA CUDA) is present:
- **Blender:** Headless CLI rendering (`blender -b ...`) using **Cycles CPU** (denoised or sample-optimised) and/or **BLENDER_WORKBENCH** / **EEVEE via Xvfb/Mesa llvmpipe** where practical. We optimise tile size, light bounces, geometry, and texture resolutions for 4-core CPU rendering.
- **Manim Community:** Cairo CPU rendering at `1920x1080`, `30 FPS` for crisp vector mathematical and programming animations.
- **Motion Graphics & Compositing:** Python (`Pillow`, `NumPy`, `OpenCV`, `Matplotlib`) + **FFmpeg** filtergraphs (`overlay`, `xfade`, `colorkey`/`alphamerge`, `eq`, `curves`, `vignette`, `loudnorm`) for razor-sharp 1080p kinetic typography, terminal capture, VFX layers, and final mastering.
- **Final Encoding:** `libx264`, `-preset medium`/`fast`, `-crf 18`, `yuv420p`, `aac` stereo 48kHz @ 192 kbps, `-movflags +faststart`.
