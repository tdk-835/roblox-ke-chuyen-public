# Doc lai mot so cau thanh nhieu ban (take), Whisper nghe tung ban, chon ban khop loi nhat.
# python -X utf8 doc_lai_cau.py <thu-muc-tung-cau> <ra.json>
import sys, os, re, json, shutil, subprocess, difflib, concurrent.futures as cf
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # genmax_tts.py cùng thư mục
import genmax_tts as g
KEY = g.find_key("genmax", os.environ.get("GENMAX_KEY_FILE"))   # khóa: biến GENMAX_KEY_FILE (đường dẫn file khóa) hoặc GENMAX_API_KEY
VID = os.environ.get("GENMAX_VOICE_ID") or sys.exit("Thiếu biến GENMAX_VOICE_ID: id giọng kênh trên GenMax (HUONG-DAN-LAM-TAP.md mục 0)")   # id giọng kênh trên GenMax
MODEL, SPEED = "speech-2.8-hd", 1.15
cfg = {"provider": "minimax", "voice_id": VID, "model": MODEL, "name": "Giong anh Cay ban day du", "speed": SPEED}
D, OUT = sys.argv[1], sys.argv[2]
# ten file goc -> (loi chuan de cham, [cac ban doc them])
CAU = {
 "cau06a": ("Kẻ trộm cũng tính. Tên trộm khét nhất giờ cao tám mươi phân, trèo cửa sổ không tới.",
            ["Kẻ trộm cũng tính. Tên trộm khét nhất giờ cao tám mươi phân, trèo cửa sổ không tới.",
             "Kẻ trộm cũng tính! Tên trộm khét nhất, giờ cao tám mươi phân, trèo cửa sổ không tới."]),
 "cau10a": ("Thằng Tin nhà một trăm hai mươi tầng, ngày nào cũng hỏi: nhà mày mấy tầng rồi? Tôi bảo: đang sửa.",
            ["Thằng Tin nhà một trăm hai mươi tầng, ngày nào cũng hỏi: nhà mày mấy tầng rồi? Tôi bảo: đang sửa.",
             "Thằng Tin, nhà một trăm hai mươi tầng, ngày nào cũng hỏi: nhà mày mấy tầng rồi? Tôi bảo: đang sửa."]),
 "cau18a": ("Đoàng. Bốn giờ chiều, kho pháo hoa ở tầng một trăm năm mươi bén lửa.",
            ["Đoàng. Bốn giờ chiều, kho pháo hoa ở tầng một trăm năm mươi bén lửa.",
             "Đoàng! Bốn giờ chiều, kho pháo hoa ở tầng một trăm năm mươi bén lửa."]),
 "cau29a": ("Tên trộm vào đầu tiên, lần đầu đi cửa chính. Bụp. Nhà tôi lên hai tầng, hắn còn bảy mươi chín phân. Cô Ba vào, ba tầng.",
            ["Tên trộm vào đầu tiên, lần đầu đi cửa chính. Bụp. Nhà tôi lên hai tầng, hắn còn bảy mươi chín phân. Cô Ba vào, ba tầng.",
             "Tên trộm vào đầu tiên, lần đầu đi cửa chính. Bụp! Nhà tôi lên hai tầng, hắn còn bảy mươi chín phân. Cô Ba vào, ba tầng."]),
 "cau34a": ("Thằng Tin bước sang mái đầu tiên. Ông thị trưởng kẹt bụng ở cửa sổ mất mười giây.",
            ["Thằng Tin bước sang mái đầu tiên. Ông thị trưởng kẹt bụng ở cửa sổ mất mười giây.",
             "Thằng Tin bước sang mái đầu tiên. Ông thị trưởng, kẹt bụng ở cửa sổ mất mười giây."]),
 "cau35a": ("Ba mươi hai người đứng kín mái, rồi từng người chui xuống cửa mái. Bụp, bụp, ba mươi mốt lần.",
            ["Ba mươi hai người đứng kín mái, rồi từng người chui xuống cửa mái. Bụp, bụp, ba mươi mốt lần.",
             "Ba mươi hai người đứng kín mái, rồi từng người chui xuống cửa mái. Bụp! Bụp! Ba mươi mốt lần."]),
 "cau36b": ("Không tiếng bụp. Không mất phân nào. Mẹ đâu phải khách. Mẹ về nhà.",
            ["Không tiếng bụp. Không mất phân nào. Mẹ đâu phải khách. Mẹ về nhà.",
             "Không tiếng bụp! Không mất phân nào. Mẹ đâu phải khách. Mẹ về nhà."]),
 "cau40a": ("Thằng Tin không hỏi nhà tôi mấy tầng nữa. Nó hỏi: bao giờ mày sang nhà tao?",
            ["Thằng Tin không hỏi nhà tôi mấy tầng nữa. Nó hỏi: bao giờ mày sang nhà tao?",
             "Thằng Tin, không hỏi nhà tôi mấy tầng nữa. Nó hỏi: bao giờ mày sang nhà tao?"]),
}
jobs = []
for k, (_, vs) in CAU.items():
    for n, text in enumerate(vs, 2):
        jobs.append((k, n, text, os.path.join(D, f"{k}_t{n}_x{SPEED}.mp3")))
def make(j):
    k, n, text, dest = j
    if not os.path.exists(dest) or os.path.getsize(dest) < 2000:
        g.run_task(KEY, cfg, "vi", text, dest, f"{k} t{n}")
    return dest
with cf.ThreadPoolExecutor(5) as ex: list(ex.map(make, jobs))
# ban goc = t1
for k in CAU:
    t1 = os.path.join(D, f"{k}_t1_x{SPEED}.mp3")
    if not os.path.exists(t1): shutil.copy(os.path.join(D, f"{k}_x{SPEED}.mp3"), t1)

from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", local_files_only=True)
U = ['không','một','hai','ba','bốn','năm','sáu','bảy','tám','chín']
def doc(n):
    if n < 10: return U[n]
    if n < 20: return 'mười ' + ('lăm' if n % 10 == 5 else U[n % 10]) if n % 10 else 'mười'
    if n < 100:
        c, d = divmod(n, 10); s = U[c] + ' mươi'
        if d: s += ' ' + ('mốt' if d == 1 else 'lăm' if d == 5 else U[d])
        return s
    c, r = divmod(n, 100); s = U[c] + ' trăm'
    if r: s += ' ' + (('lẻ ' + U[r]) if r < 10 else doc(r))
    return s
def norm(s):
    s = re.sub(r'\d+', lambda x: doc(int(x.group())), s.lower())
    return re.findall(r'[a-zà-ỹđ]+', s)
ket = {}
for k, (chuan, vs) in CAU.items():
    ket[k] = []
    for n in range(1, len(vs) + 2):
        f = os.path.join(D, f"{k}_t{n}_x{SPEED}.mp3")
        a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],
                                         capture_output=True, check=True).stdout, np.float32)
        segs, _ = m.transcribe(a, language="vi", beam_size=5, vad_filter=False, condition_on_previous_text=False)
        nghe = " ".join(s.text.strip() for s in segs)
        A, B = norm(chuan), norm(nghe)
        sm = difflib.SequenceMatcher(None, A, B)
        sai = [(' '.join(A[i1:i2]), ' '.join(B[j1:j2])) for t, i1, i2, j1, j2 in sm.get_opcodes() if t != 'equal']
        ket[k].append({"take": n, "khop": round(sm.ratio(), 3), "sai": sai, "nghe": nghe})
        print(k, f"t{n}", round(sm.ratio(), 3), sai, flush=True)
json.dump(ket, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
