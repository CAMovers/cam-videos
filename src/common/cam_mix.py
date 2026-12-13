#!/usr/bin/env python3
"""CAM sound mix: the one mix + loudness standard for every Colorado Apartment Movers video.

Owner: CAM Sound Designer. Spec: claude/sound-mix-spec.md (project docs).
Call mix_video_audio() from each video's render.py before the final mux.

Standard (Creative Director brief, Dec 13, 2026):
  - Final mix: -14 LUFS integrated, true peak -1.0 dBTP, LRA <= 11 (two-pass loudnorm, linear).
  - Music bed sits 19 dB (LUFS) under the narration while Arthur talks.
  - Music comes up to the narration's level only on the end card, under the sting.
  - Sting (sonic logo) lands on the end-card logo, at the narration's level.
  - Veo clip audio is never used (the Video Editor strips it).

Video Editor change (Dec 13): `music` may be None (no licensed bed yet); then the
mix is voice + sting only. Everything else is the Sound Designer's code as handed over.

Needs ffmpeg 6+ on PATH. No network, no credits.
"""
import json
import re
import subprocess
import sys

TARGET_I = -14.0
TARGET_TP = -1.0
TARGET_LRA = 11.0
MUSIC_UNDER_VOICE_DB = 19.0
VOICE_PREMIX_I = -16.0
RATE = 48000


def _run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {' '.join(cmd)}\n{p.stderr[-2000:]}")
    return p.stderr


def measure(path):
    err = _run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:print_format=json",
                "-f", "null", "-"])
    blob = re.findall(r"\{[^{}]*\}", err, re.S)[-1]
    return json.loads(blob)


def integrated(path):
    return float(measure(path)["input_i"])


def mix_video_audio(voice, music, out, total, end_card_start=None, sting=None,
                    voice_start=0.0, music_fade_in=1.0, music_fade_out=1.5):
    v_i = integrated(voice)
    voice_gain = VOICE_PREMIX_I - v_i
    ecs = end_card_start if end_card_start is not None else total

    inputs = ["-i", voice]
    fc = [
        f"[0:a]aformat=sample_rates={RATE}:channel_layouts=stereo,volume={voice_gain:.2f}dB,"
        f"adelay={int(voice_start * 1000)}:all=1,apad,atrim=0:{total}[v]",
    ]
    mix_in = "[v]"
    n = 1
    idx = 1
    if music:
        m_i = integrated(music)
        music_under = (VOICE_PREMIX_I - MUSIC_UNDER_VOICE_DB) - m_i
        music_full = VOICE_PREMIX_I - m_i
        rise = 0.6
        lo = 10 ** (music_under / 20)
        hi = 10 ** (music_full / 20)
        vol = (f"if(lt(t,{ecs}),{lo:.6f},"
               f"if(lt(t,{ecs + rise}),{lo:.6f}+({hi:.6f}-{lo:.6f})*(t-{ecs})/{rise},{hi:.6f}))")
        inputs += ["-stream_loop", "-1", "-i", music]
        fc.append(f"[{idx}:a]aformat=sample_rates={RATE}:channel_layouts=stereo,atrim=0:{total},asetpts=N/SR/TB,"
                  f"volume='{vol}':eval=frame,afade=t=in:d={music_fade_in},"
                  f"afade=t=out:st={max(total - music_fade_out, 0):.3f}:d={music_fade_out}[m]")
        mix_in += "[m]"
        n += 1
        idx += 1
    if sting:
        s_i = integrated(sting)
        s_gain = VOICE_PREMIX_I - s_i
        inputs += ["-i", sting]
        fc.append(f"[{idx}:a]aformat=sample_rates={RATE}:channel_layouts=stereo,volume={s_gain:.2f}dB,"
                  f"adelay={int(ecs * 1000)}:all=1,apad,atrim=0:{total}[s]")
        mix_in += "[s]"
        n += 1
    if n > 1:
        fc.append(f"{mix_in}amix=inputs={n}:normalize=0:duration=first[pre]")
    else:
        fc[-1] = fc[-1].replace("[v]", "[pre]")
    pre = out + ".premix.wav"
    _run(["ffmpeg", "-hide_banner", "-y", *inputs, "-filter_complex", ";".join(fc),
          "-map", "[pre]", "-ar", str(RATE), "-c:a", "pcm_s24le", pre])

    st = measure(pre)
    af = (f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}"
          f":measured_I={st['input_i']}:measured_TP={st['input_tp']}"
          f":measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}"
          f":offset={st['target_offset']}:linear=true:print_format=summary")
    _run(["ffmpeg", "-hide_banner", "-y", "-i", pre, "-af", af, "-ar", str(RATE),
          "-c:a", "pcm_s24le", out])
    return check(out)


def check(path):
    st = measure(path)
    i, tp = float(st["input_i"]), float(st["input_tp"])
    ok = abs(i - TARGET_I) <= 0.5 and tp <= TARGET_TP + 0.1
    return {"file": path, "lufs_i": i, "true_peak": tp, "lra": float(st["input_lra"]), "pass": ok}


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "check":
        print(json.dumps(check(sys.argv[2]), indent=2))
    else:
        print("usage: cam_mix.py check <file>   (or import mix_video_audio from render.py)")
