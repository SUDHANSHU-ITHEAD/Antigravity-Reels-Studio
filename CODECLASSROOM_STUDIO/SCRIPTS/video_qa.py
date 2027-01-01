#!/usr/bin/env python3
"""Technical QA inspector for CodeClassroom rendered video files."""
import json
import re
import subprocess
import sys
from pathlib import Path


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def inspect_video(video_path: Path, report_path: Path | None = None) -> dict:
    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")

    # 1. ffprobe metadata
    p = run([
        "ffprobe", "-v", "quiet", "-print_format", "json",
        "-show_format", "-show_streams", str(video_path),
    ])
    meta = json.loads(p.stdout)
    fmt = meta.get("format", {})
    streams = meta.get("streams", [])

    v_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})
    sub_streams = [s for s in streams if s.get("codec_type") == "subtitle"]

    duration = float(fmt.get("duration", 0.0))
    width = int(v_stream.get("width", 0))
    height = int(v_stream.get("height", 0))
    r_fps = v_stream.get("r_frame_rate", "0/1")
    num, den = (int(x) for x in r_fps.split("/"))
    fps = num / den if den else 0.0

    # 2. Loudness / EBU R128 scan
    loud_res = run([
        "ffmpeg", "-i", str(video_path), "-af", "ebur128=peak=true",
        "-f", "null", "-",
    ])
    i_match = re.search(r"I:\s+(-?\d+\.?\d*)\s+LUFS", loud_res.stderr)
    tp_match = re.search(r"Peak:\s+(-?\d+\.?\d*)\s+dBFS", loud_res.stderr)
    lufs = float(i_match.group(1)) if i_match else None
    true_peak = float(tp_match.group(1)) if tp_match else None

    # 3. Black frame check
    blk_res = run([
        "ffmpeg", "-i", str(video_path),
        "-vf", "blackdetect=d=1.5:pix_th=0.05",
        "-an", "-f", "null", "-",
    ])
    black_segments = re.findall(r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)", blk_res.stderr)

    # 4. Evaluate acceptance criteria
    checks = {
        "duration_9_to_10_min": 540.0 <= duration <= 605.0,
        "resolution_1080p": width == 1920 and height == 1080,
        "fps_consistent_25_or_30": round(fps, 1) in (25.0, 30.0),
        "video_codec_h264": v_stream.get("codec_name") == "h264",
        "audio_codec_aac": a_stream.get("codec_name") == "aac",
        "audio_stereo": int(a_stream.get("channels", 0)) == 2,
        "has_subtitles_stream_or_srt": len(sub_streams) > 0 or video_path.with_suffix(".srt").exists(),
        "no_excessive_black_segments": len([b for b in black_segments if float(b[2]) > 2.5]) == 0,
        "no_severe_clipping": (true_peak is None) or (true_peak <= -0.1),
    }

    report = {
        "file": str(video_path),
        "size_mb": round(video_path.stat().st_size / (1024 * 1024), 2),
        "duration_sec": round(duration, 2),
        "duration_mmss": f"{int(duration // 60)}:{int(duration % 60):02d}",
        "resolution": f"{width}x{height}",
        "fps": round(fps, 2),
        "video_codec": v_stream.get("codec_name"),
        "pix_fmt": v_stream.get("pix_fmt"),
        "audio_codec": a_stream.get("codec_name"),
        "audio_channels": a_stream.get("channels"),
        "audio_sample_rate": a_stream.get("sample_rate"),
        "subtitle_streams": len(sub_streams),
        "integrated_lufs": lufs,
        "peak_dbfs": true_peak,
        "black_segments_gt_1_5s": black_segments,
        "checks": checks,
        "all_passed": all(checks.values()),
    }

    if report_path:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2))

    print(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: video_qa.py <video.mp4> [report.json]")
        sys.exit(2)
    vp = Path(sys.argv[1])
    rp = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    rep = inspect_video(vp, rp)
    sys.exit(0 if rep["all_passed"] else 1)
