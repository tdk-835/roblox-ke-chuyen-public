# -*- coding: utf-8 -*-
"""
Ghép tập 2 từ khung đã render (render/quay/khung<RES>/<góc>/<khung 5 số>.png), cắt cứng đúng lịch góc (render/quay/lich.json,
do quay_tap2.py ghi), tiếng giọng + nhạc am-thanh/tap2-giong-nhac.wav, phụ đề đốt sẵn render/phu-de-ban6.ass.

  python ghep_tap2.py --res 540 --ra ../render/tap2-xem-thu-540.mp4     bản xem thử
  python ghep_tap2.py --res 1080 --ra ../render/nha-cao-nguoi-thap.mp4  bản cuối
  python ghep_tap2.py --res 540 --kiem                                  chỉ đếm khung còn thiếu
  --am <wav>   đổi file tiếng (mặc định am-thanh/tap2-giong-nhac-dong.wav; bản chưa tiếng động: tap2-giong-nhac.wav)
"""
import os, sys, json, subprocess

FPS = 24
HERE = os.path.dirname(os.path.abspath(__file__))
TAP = os.path.normpath(os.path.join(HERE, ".."))


def _arg(n, d):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d


RES = int(_arg("--res", "540"))
KHUNG = os.path.join(TAP, "render", "quay", f"khung{RES}")
TMP = os.path.join(TAP, "render", "quay", f"_ghep{RES}")
OUT = os.path.abspath(_arg("--ra", os.path.join(TAP, "render", f"tap2-xem-thu-{RES}.mp4")))
AUDIO = os.path.abspath(_arg("--am", os.path.join(TAP, "am-thanh", "tap2-giong-nhac-dong.wav")))   # mặc định: giọng + nhạc + tiếng động
ASS_DIR = os.path.join(TAP, "render")
W, H = 1080, 1920


def main():
    lich = json.load(open(os.path.join(TAP, "render", "quay", "lich.json"), encoding="utf-8"))
    thieu = {}
    for gid, n, t0, t1, f0, f1 in lich:
        m = [f for f in range(f0, f1) if not os.path.exists(os.path.join(KHUNG, gid, f"{f:05d}.png"))]
        if m: thieu[gid] = len(m)
    if "--kiem" in sys.argv or thieu:
        print(json.dumps({"goc": len(lich), "goc_thieu": len(thieu), "khung_thieu": sum(thieu.values()), "chi_tiet": thieu},
                         ensure_ascii=False))
        if thieu: raise SystemExit(1)
        return
    os.makedirs(TMP, exist_ok=True)
    ds = []
    for gid, n, t0, t1, f0, f1 in lich:
        seg = os.path.join(TMP, gid + ".mp4")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", str(f0),
               "-i", os.path.join(KHUNG, gid, "%05d.png"), "-frames:v", str(f1 - f0),
               "-vf", f"scale={W}:{H}:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
               "-pix_fmt", "yuv420p", "-r", str(FPS), seg]
        subprocess.run(cmd, check=True)
        ds.append(seg)
    cl = os.path.join(TMP, "ds.txt")
    with open(cl, "w", encoding="utf-8") as f:
        for s in ds:
            f.write(f"file '{s.replace(os.sep, '/')}'\n")
    noi = os.path.join(TMP, "_noi.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", cl, "-c", "copy", noi], check=True)
    # phụ đề: chạy trong render/ để đường dẫn ass= không có ổ đĩa (bộ lọc ass không ưa dấu ':')
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", noi, "-i", AUDIO, "-map", "0:v", "-map", "1:a",
                    "-vf", "eq=saturation=0.9,ass=phu-de-ban6.ass"   # bão hòa x0,9 (17/12): 0,486 -> ~0,46, giữa khoảng kênh mẫu 0,39-0,48
                   , "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], check=True, cwd=ASS_DIR)
    tong = sum(f1 - f0 for *_, f0, f1 in lich)
    print(json.dumps({"ra": OUT, "goc": len(lich), "khung": tong, "giay": round(tong / FPS, 2)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
