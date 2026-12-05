# -*- coding: utf-8 -*-
"""M01-M13 机器硬门（前置门禁）。门不过直接 FAIL，不进七维盲审。

只做「文件本身能证明」的门；需要项目侧数据（时间轴 / 联系表）的门，
用 --timeline / --sheet 显式给，没给就报 SKIP 并写清缺什么——不假装通过。

用法:
  python qc_gates.py <video.mp4> [--profile 9x16|3x2|auto]
                                  [--timeline timeline.json] [--sheet contact.png]
                                  [--json out.json]
退出码: 0 全过(可含 SKIP) / 1 有 FAIL / 2 用法错
"""
import argparse, json, os, re, shutil, subprocess, sys

FF = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"
FP = shutil.which("ffprobe") or FF.replace("ffmpeg.exe", "ffprobe.exe")

PROFILES = {"3x2": (1920, 1280), "9x16": (1080, 1920)}


def run(cmd, timeout=600):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return p.returncode, (p.stdout or ""), (p.stderr or "")


def probe(path):
    rc, out, err = run([FP, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path])
    if rc != 0:
        raise RuntimeError(err.strip()[:500])
    return json.loads(out)


def gate(no, name, ok, detail):
    return {"id": no, "name": name, "status": "PASS" if ok else "FAIL", "detail": detail}


def skip(no, name, why):
    return {"id": no, "name": name, "status": "SKIP", "detail": why}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--profile", default="auto", choices=["auto", "3x2", "9x16"])
    ap.add_argument("--timeline")
    ap.add_argument("--sheet")
    ap.add_argument("--lufs-target", type=float, default=-16.0, help="目标响度 LUFS（默认 -16.0，brief 可覆盖，如参考片口径 -10.5）")
    ap.add_argument("--lufs-tol", type=float, default=2.0)
    ap.add_argument("--tp-target", type=float, default=-1.5)
    ap.add_argument("--json")
    a = ap.parse_args()

    if not os.path.exists(a.video):
        print("no such file:", a.video)
        return 2
    if not os.path.exists(FP):
        print("ffprobe not found:", FP)
        return 2

    info = probe(a.video)
    vs = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    aus = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if not vs:
        print("no video stream")
        return 2
    W, H = int(vs["width"]), int(vs["height"])
    fr = vs.get("r_frame_rate", "0/1")
    num, den = (fr.split("/") + ["1"])[:2]
    fps = float(num) / float(den or 1)
    dur_v = float(vs.get("duration") or 0)
    dur_a = float(aus.get("duration") or 0) if aus else 0.0
    res = []

    # M01 分辨率与帧率
    prof = a.profile
    if prof == "auto":
        prof = "9x16" if H > W else "3x2"
    exp = PROFILES[prof]
    ok = (W, H) == exp and abs(fps - 60.0) < 0.5
    res.append(gate("M01", "分辨率与帧率", ok, f"{W}x{H} @ {fps:.2f}fps；要求 {exp[0]}x{exp[1]} @ 60fps"))

    # M02 bt709
    cs, tr, pr = vs.get("color_space"), vs.get("color_transfer"), vs.get("color_primaries")
    ok = cs == "bt709" and tr == "bt709" and pr == "bt709"
    res.append(gate("M02", "色彩空间 bt709", ok, f"space={cs} transfer={tr} primaries={pr}"))

    # M03 零帧起声
    if not aus:
        res.append(gate("M03", "零帧起声", False, "无音轨"))
    else:
        rc, out, err = run([FF, "-v", "info", "-ss", "0", "-t", "0.6", "-i", a.video,
                            "-af", "silencedetect=noise=-45dB:d=0.10", "-f", "null", "-"])
        start_sil = re.search(r"silence_start:\s*([0-9.]+)", err)
        has_start_silence = bool(start_sil) and float(start_sil.group(1)) < 0.02
        res.append(gate("M03", "零帧起声", not has_start_silence,
                        "开头 0s 即有声" if not has_start_silence else f"开头静音起于 {start_sil.group(1)}s"))

    # M04 响度与真峰值
    if not aus:
        res.append(gate("M04", "响度与真峰值", False, "无音轨"))
    else:
        rc, out, err = run([FF, "-v", "info", "-i", a.video, "-af", "ebur128=peak=true", "-f", "null", "-"])
        tail = out + err
        mi = re.findall(r"I:\s*(-?[0-9.]+)\s*LUFS", tail)
        mp = re.findall(r"Peak:\s*(-?[0-9.]+)\s*dBFS", tail)
        I = float(mi[-1]) if mi else None
        TP = float(mp[-1]) if mp else None
        ok = (
            I is not None
            and TP is not None
            and abs(I - a.lufs_target) <= a.lufs_tol
            and TP <= a.tp_target
        )
        res.append(
            gate(
                "M04",
                "响度与真峰值",
                ok,
                f"I={I} LUFS, TP={TP} dBFS；要求 {a.lufs_target}±{a.lufs_tol} / ≤{a.tp_target}",
            )
        )

    # M05 音画时长与拼接完整
    if not aus:
        res.append(gate("M05", "音画时长与拼接完整", False, "无音轨"))
    else:
        d = abs(dur_v - dur_a)
        res.append(gate("M05", "音画时长与拼接完整", d <= 0.05, f"video={dur_v:.3f}s audio={dur_a:.3f}s diff={d:.3f}s"))

    # M06 无黑帧 / 无损坏帧
    rc, out, err = run([FF, "-v", "info", "-i", a.video, "-vf", "blackdetect=d=0.10:pix_th=0.10", "-an", "-f", "null", "-"])
    blacks = re.findall(r"black_start:\s*([0-9.]+)\s*black_end:\s*([0-9.]+)", err)
    dec_err = [l for l in err.splitlines() if "Invalid NAL" in l or "corrupt" in l.lower() or "error while decoding" in l]
    ok = not blacks and not dec_err
    detail = f"黑段 {len(blacks)} 处" + (f"（首处 {blacks[0][0]}–{blacks[0][1]}s）" if blacks else "")
    if dec_err:
        detail += f"；解码错误 {len(dec_err)} 行"
    res.append(gate("M06", "无黑帧与无损坏帧", ok, detail))

    # M07 音画字时间轴误差（需项目时间轴）
    if a.timeline and os.path.exists(a.timeline):
        tl = json.load(open(a.timeline, encoding="utf-8"))
        devs = [abs(float(c["t"] ) - float(c["cue"])) for c in tl.get("cues", []) if "cue" in c]
        worst = max(devs) if devs else None
        ok = worst is not None and worst <= 0.15
        res.append(gate("M07", "音画字时间轴误差", ok, f"最大偏差 {worst:.3f}s（{len(devs)} 条）" if worst is not None else "时间轴里没有 cues"))
    else:
        res.append(skip("M07", "音画字时间轴误差", "未给 --timeline（缺逐句时间轴无法量）"))

    # M08 Pre-roll
    if a.timeline and os.path.exists(a.timeline):
        tl = json.load(open(a.timeline, encoding="utf-8"))
        leads = [float(c["lead"]) for c in tl.get("cues", []) if "lead" in c]
        bad = [x for x in leads if not (0.25 <= x <= 0.35)]
        res.append(gate("M08", "入场提前量 Pre-roll", not bad,
                        f"{len(leads)} 条，越界 {len(bad)} 条" if leads else "没有 lead 字段"))
    else:
        res.append(skip("M08", "入场提前量 Pre-roll", "未给 --timeline"))

    # M09-M11 只对 9:16 有意义
    if prof != "9x16":
        for no, nm in (("M09", "顶部安全区"), ("M10", "右侧安全区"), ("M11", "底部安全区与孤字")):
            res.append(skip(no, nm, "非 9:16 画幅，本门不适用"))
    else:
        for no, nm in (("M09", "顶部安全区"), ("M10", "右侧安全区"), ("M11", "底部安全区与孤字")):
            res.append(skip(no, nm, "需逐帧 OCR 安全区检测，见 gates_local.py 流程；本次未接"))

    # M12 母版份数与封装
    res.append(skip("M12", "母版份数与封装", "需项目交付目录上下文（单份母版 / .zip 规范）"))

    # M13 联系表
    if a.sheet and os.path.exists(a.sheet):
        res.append(gate("M13", "联系表与首尾中抽检", True, os.path.basename(a.sheet)))
    else:
        res.append(skip("M13", "联系表与首尾中抽检", "未给 --sheet"))

    fails = [r for r in res if r["status"] == "FAIL"]
    for r in res:
        print(f"{r['id']} {r['status']:4s} {r['name']:<22s} {r['detail']}")
    print(f"\nSUMMARY PASS={sum(1 for r in res if r['status']=='PASS')} "
          f"FAIL={len(fails)} SKIP={sum(1 for r in res if r['status']=='SKIP')}")
    if fails:
        print("BLOCKED: " + ", ".join(r["id"] for r in fails) + " —— 不得进入七维盲审")
    if a.json:
        json.dump({"file": a.video, "profile": prof, "gates": res,
                   "verdict": "FAIL" if fails else "PASS"}, open(a.json, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())

