import os, sys, wave, subprocess, math
sys.path.insert(0, os.path.expanduser("~/workspace/anime-3menit/pylibs"))
from piper import PiperVoice
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.expanduser("~/workspace/nightshift-crew/demo")
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1280, 720, 24
MONO = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 26)
MONOB = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 30)
TITLE = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 54)
SUB = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)

SCENES = [
 ("Nightshift Crew", "Omega two-agent docs-drift crew - solo, Jakarta",
  "Ini Nightshift Crew, proyek solo saya untuk hackathon Night Shift. Kru dua agen berbasis Omega yang menjaga dokumentasi tetap sinkron semalaman.",
  []),
 ("$ omega init", "",
  "Scaffold dibuat dengan Omega init. Dua puluh lima file terbentuk: definisi agen, workflow, eval, dan blueprint.",
  ["omega.agent.json      omega.workflow.json", "omega.eval.json       omega.blueprint.json",
   "quickstart.ts         tools.ts   skills.ts", "25 files generated  -  echo model"]),
 ("$ omega validate", "",
  "Validasi lolos. Quickstart mode echo berjalan. Tapi jujur saja, belum ada model sungguhan yang terhubung, dan tool-nya masih stub.",
  ["validate: ok", "quickstart: echo response received", "model: echo (Gemini key not configured)", "tools: stubs, not live"]),
 ("$ node runs/runner.mjs", "",
  "Runner menulis checkpoint ke disk tiap lima menit, supaya restart melanjutkan dari cycle terakhir, bukan mengulang dari awal.",
  ['{"cycle":1,"validate":"ok","checkpoint":true}', '{"cycle":2,"validate":"ok","checkpoint":true}',
   '{"cycle":3,"validate":"ok","checkpoint":true}', '{"cycle":4,"validate":"ok","checkpoint":true}']),
 ("Honest run log", "github.com/taufik52/nightshift-crew/blob/main/RUN-LOG.md",
  "Hasil jujurnya: tiga percobaan run, semuanya mati dini. Percobaan pertama berhenti di cycle empat, sekitar lima belas menit. Percobaan kedua dan ketiga mati di cycle satu. Syarat run enam jam tidak tercapai.",
  ["attempt 1: died cycle 4  (~15 min)", "attempt 2: died cycle 1", "attempt 3: died cycle 1",
   "6-hour requirement: NOT met"]),
 ("Morning report", "",
  "Yang tetap dihasilkan adalah morning report, dan log lengkapnya saya publikasikan apa adanya di repo publik.",
  ["# Morning report", "Validate: ok", "Model: echo - Gemini key not configured yet", "Last cycle: 1"]),
 ("Feedback", "Omega + Tirion",
  "Masukan saya: Omega cepat untuk init dan validasi, tapi runner mati tiga kali tanpa sebab jelas. Tirion terpasang, namun model lokal di CPU terlalu lambat. Jalur model gratis akan sangat membantu. Terima kasih.",
  ["Omega: fast init/validate, runner died 3x", "Tirion: installed, local CPU model too slow",
   "Ask: watchdog guide + free model path", "", "AI disclosure: narration + visuals AI-generated"]),
]

segs = []
for i, (title, sub, narr, lines) in enumerate(SCENES):
    wav = f"{OUT}/narr{i}.wav"
    if not os.path.exists(wav):
        voice = PiperVoice.load(os.path.expanduser("~/workspace/piper-voice/id_ID-news_tts-medium.onnx"))
        with wave.open(wav, "wb") as wf:
            voice.synthesize_wav(narr, wf)
    with wave.open(wav) as wf:
        dur = wf.getnframes() / wf.getframerate()
    segs.append((title, sub, lines, wav, dur + 0.6))
    print(i, round(dur, 1))

# frames -> raw pipe to ffmpeg with concatenated audio
audio_list = f"{OUT}/audio.txt"
with open(audio_list, "w") as f:
    for _, _, _, wav, _ in segs:
        f.write(f"file '{wav}'\n")
subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", audio_list,
                f"{OUT}/narr.wav"], check=True, capture_output=True)

proc = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
    "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", f"{OUT}/narr.wav",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
    f"{OUT}/nightshift-demo.mp4"], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

for title, sub, lines, wav, dur in segs:
    n = int(dur * FPS)
    total_chars = sum(len(l) for l in lines) or 1
    for fr in range(n):
        t = fr / FPS
        img = Image.new("RGB", (W, H), (13, 17, 23))
        d = ImageDraw.Draw(img)
        # moving starfield dots
        for k in range(60):
            x = (k * 197 + int(t * (10 + k % 5 * 6))) % W
            y = (k * 131) % H
            d.ellipse([x, y, x + 3, y + 3], fill=(60, 80, 110))
        d.rectangle([60, 60, W - 60, H - 60], outline=(48, 54, 61), width=2)
        for j, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            d.ellipse([85 + j * 34, 82, 105 + j * 34, 102], fill=c)
        d.text((90, 140), title, font=TITLE if not lines else MONOB, fill=(88, 166, 255))
        if sub:
            d.text((90, 215), sub, font=SUB, fill=(139, 148, 158))
        # typewriter lines
        reveal = int(total_chars * min(1.0, t / max(1.0, dur - 1.2)))
        y = 290
        for line in lines:
            show = line[:max(0, reveal)]
            reveal -= len(line)
            d.text((90, y), show, font=MONO, fill=(201, 209, 217))
            y += 52
        if int(t * 2) % 2 == 0:
            d.rectangle([90, y + 6, 108, y + 38], fill=(88, 166, 255))
        proc.stdin.write(img.tobytes())
proc.stdin.close(); proc.wait()
print("done", sum(s[4] for s in segs))
