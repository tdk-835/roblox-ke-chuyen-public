# Whisper nghe rieng tung file cau (khong goi y loi), in ra chu nghe duoc.
# python -X utf8 nghe_tung_cau.py <file1.mp3> [file2.mp3 ...]
import sys, subprocess, time
import numpy as np
from faster_whisper import WhisperModel
t0 = time.time()
m = WhisperModel("large-v3", device="cpu", compute_type="int8", local_files_only=True)
for f in sys.argv[1:]:
    a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],
                                     capture_output=True, check=True).stdout, np.float32)
    segs, _ = m.transcribe(a, language="vi", beam_size=5, vad_filter=False, condition_on_previous_text=False)
    print(f.replace("\\", "/").split("/")[-1], "|", " ".join(s.text.strip() for s in segs), flush=True)
print("xong", round(time.time() - t0), "giay")
