# -*- coding: utf-8 -*-
"""Phụ đề nhảy chữ 1–3 chữ cho đường Blender/ffmpeg (bài học tập Cây Cầu, 16/12/2026).

Tập Cây Cầu đốt nguyên câu 2–3 dòng lên từng góc máy (drawtext trong script ghép),
dù bản Studio đã có sẵn 256 cụm 1–3 chữ theo mốc từng chữ. Kênh mẫu hiện 1–3 chữ một lần,
con số tô đỏ. Script này làm phụ đề đúng kiểu đó rồi đốt vào video, và chấm file phụ đề.

Cách chạy:
    python phu_de_cum.py tao moc_chu.json --ra phu_de.ass [--do "nói dối,cầu"] [--lech 0]
    python phu_de_cum.py kiem phu_de.ass
    python phu_de_cum.py dot video_chua_chu.mp4 phu_de.ass --ra ban_cuoi.mp4 [--am loi_binh.wav]

File mốc chữ nhận 3 dạng:
    {"chu": [{"t": 0.02, "w": "Ở"}, ...]}              (moc_chu của Studio; "red": true để tô đỏ)
    [{"t": 0.0, "chu": "ở thị", "cau": 1}, ...]        (cụm đã chia sẵn, có <font color> tô đỏ)
    {"segments": [{"words": [{"word", "start", "end"}]}]}  (Whisper, word_timestamps=True)

Chuẩn (SKILL.md mục "Phụ đề đốt sẵn", bảng tiêu chí hàng "Phụ đề"):
    - Mỗi cụm 1–3 chữ, hết vế (dấu , . ! ? : ;) thì sang cụm mới, nghỉ >0,5 s cũng sang cụm mới.
    - Chữ thường, trắng đậm viền đen, tâm ở 68% chiều cao (chuẩn 65–72%), căn giữa.
    - Con số và từ mấu chốt tô đỏ (#FF3B30). Tự tô: chữ số, cụm số đếm (≥2 chữ số đếm liền,
      hoặc số đếm + đơn vị như "bốn mươi cân", "bảy tháng"). Từ khác thêm bằng --do.
    - Hiện theo mốc từng chữ của giọng, lệch ≤0,1 s.
Cần ffmpeg có libass (bộ lọc "subtitles") để đốt.
"""
import argparse
import json
import os
import re
import subprocess
import sys

RONG, CAO = 1080, 1920
TAM_Y = 0.68
CO_CHU = 92
VIEN = 7
DO_ASS = r"{\c&H303BFF&}"
TRANG_ASS = r"{\c&HFFFFFF&}"
HET_VE = re.compile(r"[.,!?:;…]$")
SO = {"một", "hai", "ba", "bốn", "tư", "năm", "lăm", "sáu", "bảy", "tám", "chín", "mười",
      "mươi", "mốt", "trăm", "nghìn", "ngàn", "triệu", "tỉ", "linh", "lẻ", "rưỡi", "nửa"}
DON_VI = {"cân", "giây", "phút", "giờ", "ngày", "tuần", "tháng", "năm", "hào", "đồng", "dòng", "lần",
          "người", "tạ", "tấn", "mét", "bước", "câu", "quả", "đêm", "tuổi", "bao", "chén", "cái"}
DANH_XUNG = {"ông", "bà", "cô", "chú", "bác", "anh", "chị", "cậu", "mợ", "dì", "thím", "thằng", "con", "em"}


def _sach(w):
    return re.sub(r"[^\wÀ-ỹ]", "", w.lower())


def doc_moc(path):
    """Trả về (danh sách chữ [{t, w, red}], hoặc None) và (danh sách cụm có sẵn, hoặc None)."""
    d = json.load(open(path, encoding="utf-8"))
    if isinstance(d, dict) and "chu" in d:
        return [{"t": float(x["t"]), "w": x["w"], "red": bool(x.get("red"))} for x in d["chu"]], None
    if isinstance(d, dict) and ("segments" in d or "words" in d):
        ws = d.get("words") or [w for s in d["segments"] for w in s.get("words", [])]
        return [{"t": float(w["start"]), "w": w["word"].strip(), "red": False} for w in ws if w["word"].strip()], None
    if isinstance(d, list) and d and "chu" in d[0]:
        return None, d
    if isinstance(d, list) and d and "w" in d[0]:
        return [{"t": float(x["t"]), "w": x["w"], "red": bool(x.get("red"))} for x in d], None
    raise SystemExit("không nhận ra dạng file mốc chữ: " + path)


def to_do(chu, them=()):
    """Đánh dấu đỏ: chữ số, cụm số đếm, số đếm + đơn vị, và các cụm trong --do."""
    s = [_sach(x["w"]) for x in chu]
    n = len(chu)
    nhom = [0]

    def danh(a, b):                                  # mỗi nhóm đỏ một số riêng để chia cụm không cắt đôi nhóm
        nhom[0] += 1
        for k in range(a, b):
            chu[k]["red"] = True
            chu[k]["nhom"] = nhom[0]
    for i, x in enumerate(chu):
        if x.get("red"):
            danh(i, i + 1)
    for i, x in enumerate(chu):
        if re.search(r"\d", x["w"]) and "nhom" not in x:
            danh(i, i + 1)
    i = 0
    while i < n:
        if s[i] in SO and not (i > 0 and s[i - 1] in DANH_XUNG and (i + 1 >= n or s[i + 1] not in SO)):
            j = i                                        # bỏ tên kiểu "ông Sáu", "cô Ba"
            while j < n and s[j] in SO:
                j += 1
            co_dv = j < n and s[j] in DON_VI
            if j - i >= 2 or co_dv:
                danh(i, j + (1 if co_dv else 0))
            i = max(j, i + 1)
        else:
            i += 1
    for cum in them:
        tk = [_sach(w) for w in cum.split()]
        if not tk:
            continue
        for i in range(n - len(tk) + 1):
            if s[i:i + len(tk)] == tk:
                danh(i, i + len(tk))
    return chu


def chia_cum(chu, toi_da=3, nghi=0.5):
    cums, cur = [], []
    for i, x in enumerate(chu):
        g = x.get("nhom")
        if g and (i == 0 or chu[i - 1].get("nhom") != g) and cur:
            j = i                                        # nhóm đỏ không bị cắt đôi: "chịu được bốn" | "mươi cân"
            while j < len(chu) and chu[j].get("nhom") == g:
                j += 1
            if len(cur) + (j - i) > toi_da:
                cums.append(cur)
                cur = []
        cur.append(x)
        sau = chu[i + 1]["t"] if i + 1 < len(chu) else None
        if len(cur) >= toi_da or HET_VE.search(x["w"]) or sau is None or sau - x["t"] > nghi + 0.3:
            cums.append(cur)
            cur = []
    if cur:
        cums.append(cur)
    out = []
    for k, c in enumerate(cums):
        t0 = c[0]["t"]
        sau = cums[k + 1][0]["t"] if k + 1 < len(cums) else None
        t1 = c[-1]["t"] + 0.8
        if sau is not None:
            t1 = min(sau, t1) if sau - c[-1]["t"] > 1.2 else sau
        out.append({"t0": t0, "t1": max(t1, t0 + 0.15), "chu": c})
    return out


def _ass_tg(t):
    t = max(0.0, t)
    h, m = int(t // 3600), int(t % 3600 // 60)
    return f"{h}:{m:02d}:{t % 60:05.2f}"


def _chu_ass(c):
    parts = []
    for x in c:
        w = x["w"].lower().replace("{", "(").replace("}", ")")
        parts.append(f"{DO_ASS}{w}{TRANG_ASS}" if x["red"] else w)
    return " ".join(parts).replace(f"{TRANG_ASS} {DO_ASS}", " ")


def cum_tu_studio(ds):
    """Cụm đã chia sẵn (Studio): đổi <font color> sang mã màu ASS."""
    out = []
    for k, x in enumerate(ds):
        txt = x["chu"].strip()
        if not txt:
            continue
        t1 = ds[k + 1]["t"] if k + 1 < len(ds) else x["t"] + 0.8
        chu = []
        for m in re.finditer(r'<font[^>]*>(.*?)</font>|([^\s<]+)', txt):
            if m.group(1) is not None:
                chu += [{"w": w, "red": True} for w in m.group(1).split()]
            else:
                chu.append({"w": m.group(2), "red": False})
        out.append({"t0": float(x["t"]), "t1": float(t1), "chu": chu})
    return out


def viet_ass(cums, ra, lech=0.0, tam_y=TAM_Y, co=CO_CHU):
    y = round(CAO * tam_y)
    dong = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {RONG}", f"PlayResY: {CAO}",
            "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
            "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
            "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, "
            "MarginV, Encoding",
            f"Style: PhuDe,Arial,{co},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,{VIEN},2,5,50,50,0,1",
            "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for c in cums:
        dong.append(f"Dialogue: 0,{_ass_tg(c['t0'] + lech)},{_ass_tg(c['t1'] + lech)},PhuDe,,0,0,0,,"
                    f"{{\\pos({RONG // 2},{y})}}{_chu_ass(c['chu'])}")
    with open(ra, "w", encoding="utf-8-sig") as f:
        f.write("\n".join(dong) + "\n")


def kiem(path):
    """Chấm file .ass (hoặc cụm Studio .json) theo chuẩn phụ đề. Trả về True nếu ĐẠT."""
    if path.lower().endswith(".json"):
        ds = cum_tu_studio(json.load(open(path, encoding="utf-8")))
        cues = [(c["t0"], c["t1"], " ".join(x["w"] for x in c["chu"]), any(x["red"] for x in c["chu"]), TAM_Y) for c in ds]
    else:
        txt = open(path, encoding="utf-8-sig").read()
        cao = float((re.search(r"PlayResY:\s*(\d+)", txt) or [0, CAO])[1])
        kieu = {}
        for m in re.finditer(r"^Style:\s*([^,]+),(.*)$", txt, re.M):
            f = m.group(2).split(",")
            kieu[m.group(1)] = (int(f[17]), int(f[20]))          # Alignment, MarginV
        cues = []
        for m in re.finditer(r"^Dialogue:\s*\d+,([^,]+),([^,]+),([^,]*),(?:[^,]*,){5}(.*)$", txt, re.M):
            def giay(s):
                h, mi, se = s.strip().split(":")
                return int(h) * 3600 + int(mi) * 60 + float(se)
            body = m.group(4)
            p = re.search(r"\\pos\(\s*[\d.]+\s*,\s*([\d.]+)\s*\)", body)
            if p:
                yy = float(p.group(1)) / cao
            else:
                al, mv = kieu.get(m.group(3).strip(), (2, 20))
                yy = (1 - mv / cao) if al <= 3 else (0.5 if al <= 6 else mv / cao)
            red = False
            for mc in re.finditer(r"\\1?c&H([0-9A-Fa-f]{6})&", body):          # màu ASS viết BBGGRR
                bb, gg, rr = (int(mc.group(1)[k:k + 2], 16) for k in (0, 2, 4))
                red |= rr > 0xC0 and gg < 0x90 and bb < 0x90
            plain = re.sub(r"\{[^}]*\}", "", body).replace(r"\N", " ")
            cues.append((giay(m.group(1)), giay(m.group(2)), plain, red, yy))
    if not cues:
        print("Không có dòng phụ đề nào.")
        return False
    so_chu = [len(c[2].split()) for c in cues]
    dai = [c for c, n in zip(cues, so_chu) if n > 3]
    ys = sorted({round(c[4], 3) for c in cues})
    co_do = sum(1 for c in cues if c[3])
    hoa = sum(1 for c in cues if c[2] != c[2].lower())
    ngan = sum(1 for c in cues if c[1] - c[0] < 0.12)
    ok_chu = not dai
    ok_y = all(0.65 <= y <= 0.72 for y in ys)
    ok_do = co_do >= max(1, len(cues) // 20)
    ok_hoa = hoa <= len(cues) // 20
    print(f"{len(cues)} cụm; ≤3 chữ: {len(cues) - len(dai)}/{len(cues)}; cụm dài nhất {max(so_chu)} chữ  "
          f"{'ĐẠT' if ok_chu else 'CHƯA ĐẠT'} (chuẩn 1–3 chữ mỗi cụm)")
    for c in dai[:5]:
        print(f"   {c[0]:7.2f}s  \"{c[2]}\"")
    print(f"tâm phụ đề ở {', '.join(f'{y:.0%}' for y in ys[:4])} chiều cao  {'ĐẠT' if ok_y else 'CHƯA ĐẠT'} (chuẩn 65–72%)")
    print(f"cụm có tô đỏ: {co_do}  {'ĐẠT' if ok_do else 'CHƯA ĐẠT'} (con số và từ mấu chốt phải đỏ, ít nhất 1/20 số cụm)")
    print(f"cụm có chữ hoa: {hoa}  {'ĐẠT' if ok_hoa else 'CHƯA ĐẠT'} (chuẩn chữ thường)")
    if ngan:
        print(f"lưu ý: {ngan} cụm hiện <0,12 s (khó đọc), xem lại mốc chữ")
    dat = ok_chu and ok_y and ok_do and ok_hoa
    print("KẾT LUẬN:", "ĐẠT" if dat else "CHƯA ĐẠT")
    return dat


def dot(video, ass, ra, am=None):
    """Đốt .ass vào video bằng libass. Chạy ffmpeg trong thư mục chứa .ass để khỏi phải thoát dấu ':' của ổ đĩa."""
    thu_muc, ten = os.path.split(os.path.abspath(ass))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.abspath(video)]
    if am:
        cmd += ["-i", os.path.abspath(am), "-map", "0:v", "-map", "1:a", "-shortest"]
    cmd += ["-vf", f"subtitles={ten}", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p"]
    cmd += ["-c:a", "aac", "-b:a", "192k"] if am else ["-c:a", "copy"]
    cmd += ["-movflags", "+faststart", os.path.abspath(ra)]
    subprocess.run(cmd, check=True, cwd=thu_muc)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("viec", choices=["tao", "kiem", "dot"])
    ap.add_argument("vao", nargs="+")
    ap.add_argument("--ra")
    ap.add_argument("--do", default="", help="từ/cụm tô đỏ thêm, cách nhau bằng dấu phẩy")
    ap.add_argument("--lech", type=float, default=0.0, help="dời mọi mốc (giây) nếu giọng không bắt đầu ở giây 0 của video")
    ap.add_argument("--tam-y", type=float, default=TAM_Y)
    ap.add_argument("--co", type=int, default=CO_CHU, help="cỡ chữ ở khung 1080×1920")
    ap.add_argument("--am", help="file âm thanh ghép vào khi đốt")
    a = ap.parse_args()
    if a.viec == "tao":
        chu, cums = doc_moc(a.vao[0])
        if chu is not None:
            cums = chia_cum(to_do(chu, [x.strip() for x in a.do.split(",") if x.strip()]))
        else:
            cums = cum_tu_studio(cums)
        ra = a.ra or os.path.splitext(a.vao[0])[0] + ".ass"
        viet_ass(cums, ra, a.lech, a.tam_y, a.co)
        print(f"đã viết {ra}: {len(cums)} cụm")
        sys.exit(0 if kiem(ra) else 1)
    if a.viec == "kiem":
        sys.exit(0 if all([kiem(p) for p in a.vao]) else 1)
    if a.viec == "dot":
        if len(a.vao) != 2 or not a.ra:
            raise SystemExit("cách dùng: dot video.mp4 phu_de.ass --ra ra.mp4 [--am giong.wav]")
        dot(a.vao[0], a.vao[1], a.ra, a.am)
        print("đã đốt phụ đề:", a.ra)


if __name__ == "__main__":
    main()
