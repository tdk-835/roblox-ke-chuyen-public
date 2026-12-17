# -*- coding: utf-8 -*-
"""
Phụ đề tập 2 từ mốc từng chữ (am-thanh/moc-tu-ban6.json, Whisper + đối chiếu lời bình):
  - gộp cụm chữ số đọc thành chữ số đỏ ("hai trăm sáu mươi tám" -> 268), "một" chỉ đổi khi đứng trước đơn vị
  - "năm" chỉ là số 5 khi mở đầu số (năm mươi, năm giờ); sau một số thì là "năm" (12 năm)
  - cụm 1–3 chữ, hết vế (dấu câu) hoặc giọng nghỉ > 0,3 s thì sang cụm mới; chữ thường (giữ hoa tên Kay, Tin, cô Ba)
  - tâm 68% chiều cao, trắng đậm viền đen, số + từ mấu chốt đỏ, nảy nhẹ khi hiện
Ra: am-thanh/phu-de-ban6.json (để soát) + render/phu-de-ban6.ass (ffmpeg -vf "ass=...")
  python cong-cu/phu_de_tap2.py          (chạy trong thư mục tập)
"""
import json, os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
TAP = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TU = json.load(open(os.path.join(TAP, "am-thanh", "moc-tu-ban6.json"), encoding="utf-8"))["tu"]
OUT_JSON = os.path.join(TAP, "am-thanh", "phu-de-ban6.json")
OUT_ASS = os.path.join(TAP, "render", "phu-de-ban6.ass")

SO = {"một": 1, "mốt": 1, "hai": 2, "ba": 3, "bốn": 4, "tư": 4, "năm": 5, "lăm": 5, "sáu": 6, "bảy": 7,
      "tám": 8, "chín": 9, "mười": 10}
DON_VI = {"phân", "tầng", "người", "giây", "phút", "giờ", "năm", "tuổi", "nhà", "đứa", "lần"}
TRUOC_SO = {"lần", "tầng", "lớp"}           # "lần hai", "tầng ba mươi", "lớp sáu A"
KHONG_SO = {"thứ", "cô"}                     # "thứ Bảy", "cô Ba"
DO = {"bụp", "đoàng", "kẹt", "trệt"}         # từ mấu chốt tô đỏ (ngoài con số)
GIU_HOA = {"kay": "Kay", "tin": "Tin"}
MAX_CHU, MAX_KY, NGHI = 3, 15, 0.30
DO_ASS, TRANG_ASS = r"{\c&H303BFF&}", r"{\c&HFFFFFF&}"     # #FF3B30


def tach(w):
    m = re.match(r"^(.*?)([.,!?:;…]*)$", w)
    return m.group(1), m.group(2)


def doc_so(toks):
    """đọc số 0–999 ở đầu toks (chữ thường, không dấu câu). Trả (giá trị, số chữ dùng) hoặc (None, 0).
    hàng đơn vị chỉ nhận khi đứng một mình hoặc sau hàng chục: "mười hai năm" -> 12 rồi dừng trước "năm"."""
    i, tram, chuc, dv = 0, None, None, None
    if i + 1 < len(toks) and toks[i] in SO and toks[i] != "mười" and toks[i + 1] == "trăm":
        tram = SO[toks[i]]; i += 2
    if i < len(toks) and toks[i] == "mười":
        chuc = 1; i += 1
    elif i + 1 < len(toks) and toks[i] in SO and toks[i + 1] == "mươi":
        chuc = SO[toks[i]]; i += 2
    if i < len(toks) and toks[i] in SO and toks[i] != "mười" and (chuc is not None or tram is None):
        if not (i + 1 < len(toks) and toks[i + 1] in ("mươi", "trăm")):
            dv = SO[toks[i]]; i += 1
    if i == 0:
        return None, 0
    return (tram or 0) * 100 + (chuc or 0) * 10 + (dv or 0), i


def lam_tu():
    """danh sách chữ hiển thị: {w, t, e, cau, do, dau}"""
    raw = [dict(x) for x in TU]
    out, i = [], 0
    while i < len(raw):
        x = raw[i]
        goc, dau = tach(x["w"])
        lo = goc.lower()
        truoc = tach(raw[i - 1]["w"])[0].lower() if i else ""
        dau_truoc = tach(raw[i - 1]["w"])[1] if i else "."
        if lo in SO and truoc not in KHONG_SO:
            # gom các chữ số liền nhau trong cùng câu, dừng ở dấu câu
            toks, j = [], i
            while j < len(raw) and raw[j]["cau"] == x["cau"]:
                g, d = tach(raw[j]["w"])
                toks.append(g.lower())
                j += 1
                if d: break
            val, n = doc_so(toks)
            sau = toks[n] if n < len(toks) else ""
            sau_goc = tach(raw[i + n]["w"])[0] if i + n < len(raw) and raw[i + n]["cau"] == x["cau"] else ""
            nhieu_chu = n >= 2
            # "năm" đứng sau số khác là "năm" (năm tháng); "năm" một mình mở đầu số chỉ khi theo sau là đơn vị
            la_so = val is not None and (nhieu_chu or sau in DON_VI or truoc in TRUOC_SO or sau_goc == "A")
            if lo == "một" and n == 1 and sau not in DON_VI:
                la_so = False
            if lo == "năm" and n == 1 and sau not in ("giờ",):
                la_so = False
            if la_so:
                last = raw[i + n - 1]
                d_last = tach(last["w"])[1]
                s = str(val)
                if sau_goc == "A" and n < len(toks):            # "lớp sáu A" -> "6A"
                    s += "A"; last = raw[i + n]; d_last = tach(last["w"])[1]; n += 1
                out.append(dict(w=s, t=x["t"], e=last["e"], cau=x["cau"], do=True, dau=d_last))
                i += n
                continue
        hien = GIU_HOA.get(lo, lo)
        if lo == "ba" and truoc == "cô": hien = "Ba"
        out.append(dict(w=hien, t=x["t"], e=x["e"], cau=x["cau"], do=lo in DO, dau=dau))
        i += 1
    return out


DINH = {("thị", "trấn"), ("thị", "trưởng"), ("cửa", "sổ"), ("sân", "thượng"), ("điện", "thoại"), ("thang", "máy"),
        ("cứu", "hỏa"), ("pháo", "hoa"), ("cầu", "thang"), ("chuồng", "gà"), ("bầu", "cử"), ("thắng", "cử"),
        ("bán", "xôi"), ("trà", "dạo"), ("khét", "nhất"), ("bao", "giờ"), ("phòng", "khi"), ("đầu", "tiên"),
        ("cửa", "chính"), ("cửa", "trước"), ("cửa", "sau"), ("cửa", "mái"), ("sau", "cùng"), ("lần", "đầu"),
        ("kẻ", "trộm"), ("tên", "trộm"), ("ngửa", "cổ"), ("tự", "tắt"), ("làm", "sao"), ("mở", "tiệc"), ("dự", "tiệc"),
        ("bậc", "cửa"), ("tầng", "trệt"), ("người", "ta"), ("tụi", "bạn"), ("chiều", ""), ("ấm", "trà")}


def _noi_chat(w1, w2):
    """phạt khi cắt giữa w1 | w2 (cao = đừng cắt)"""
    a, b = w1["w"].lower(), w2["w"].lower()
    if (a, b) in DINH: return 6.0
    if w1["do"] and re.match(r"^\d", w1["w"]) and b in DON_VI | {"trên", "người"}: return 8.0   # 1 | phân
    if b in ("đi", "thêm", "nữa", "rồi", "lên", "xuống", "ra", "vào") and len(a) > 1: return 1.0
    return 0.0


def chia_cum(ws):
    """chia từng đoạn (giữa hai dấu câu / chỗ giọng nghỉ) thành cụm 1–3 chữ, tổng phạt nhỏ nhất (quy hoạch động)"""
    doan, cur = [], []
    for w in ws:
        if cur and (w["cau"] != cur[-1]["cau"] or w["t"] - cur[-1]["e"] > NGHI):
            doan.append(cur); cur = []
        cur.append(w)
        if w["dau"]:
            doan.append(cur); cur = []
    if cur: doan.append(cur)
    cums = []
    for d in doan:
        n = len(d)
        best = [0.0] + [1e9] * n
        tu = [0] * (n + 1)
        for j in range(1, n + 1):
            for k in (1, 2, 3):
                i = j - k
                if i < 0: break
                txt = " ".join(x["w"] for x in d[i:j])
                if len(txt) > MAX_KY and k > 1: continue
                c = best[i] + {1: 1.2, 2: 0.0, 3: 0.15}[k]
                if j < n: c += _noi_chat(d[j - 1], d[j])
                if c < best[j]: best[j], tu[j] = c, i
        ra, j = [], n
        while j > 0:
            ra.append(d[tu[j]:j]); j = tu[j]
        cums += ra[::-1]
    # mốc dồn (chữ số Whisper chung một mốc): mỗi cụm hiện ít nhất 0,2 s, đẩy cụm sau nếu cần
    for k in range(1, len(cums)):
        if cums[k][0]["t"] < cums[k - 1][0]["t"] + 0.2:
            cums[k][0]["t"] = round(cums[k - 1][0]["t"] + 0.2, 3)
    return cums


def ts(t):
    t = max(0.0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def main():
    ws = lam_tu()
    cums = chia_cum(ws)
    ev = []
    for k, c in enumerate(cums):
        a = c[0]["t"]
        nxt = cums[k + 1][0]["t"] if k + 1 < len(cums) else c[-1]["e"] + 0.8
        b = nxt if nxt - c[-1]["e"] <= NGHI else c[-1]["e"] + 0.15     # giọng nghỉ lâu thì tắt chữ sớm
        if k + 1 == len(cums): b = c[-1]["e"] + 0.8
        chu = []
        for w in c:
            dau = w["dau"] if w["dau"] in ("?", "!") else ""
            chu.append((w["w"] + dau, w["do"]))
        ev.append(dict(a=round(a, 3), b=round(b, 3), chu=chu))
    json.dump(dict(nguon="moc-tu-ban6.json", cum=[dict(a=e["a"], b=e["b"], chu=" ".join(c for c, _ in e["chu"]),
              do=[c for c, d in e["chu"] if d]) for e in ev]), open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    hdr = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n"
           "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
           "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           "Style: PhuDe,Arial,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,8,0,5,40,40,0,1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    lines = []
    for e in ev:
        txt = " ".join((DO_ASS + c + TRANG_ASS) if d else c for c, d in e["chu"])
        lines.append(f"Dialogue: 0,{ts(e['a'])},{ts(e['b'])},PhuDe,,0,0,0,,"
                     r"{\pos(540,1306)\fscx112\fscy112\t(0,90,\fscx100\fscy100)}" + txt)
    os.makedirs(os.path.dirname(OUT_ASS), exist_ok=True)
    open(OUT_ASS, "w", encoding="utf-8-sig").write(hdr + "\n".join(lines) + "\n")
    n_chu = [len(e["chu"]) for e in ev]
    dur = sorted(e["b"] - e["a"] for e in ev)
    so = [c for e in ev for c, d in e["chu"] if d]
    print(json.dumps(dict(cum=len(ev), chu_moi_cum={k: n_chu.count(k) for k in (1, 2, 3)},
                          giay_cum=dict(min=round(dur[0], 2), trung_vi=round(dur[len(dur) // 2], 2), max=round(dur[-1], 2)),
                          chu_do=so), ensure_ascii=False))


if __name__ == "__main__":
    main()
