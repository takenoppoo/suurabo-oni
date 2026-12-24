# -*- coding: utf-8 -*-
# 例題の音声がいくつできたかと、サイト全体の大きさ（GitHub Pages は1GBまで）を調べる。
import glob, json, os, re, sys
LIMIT = 950   # MB。上限1GBの少し手前で止める
if not os.path.exists("voice_texts.json"):
    print("voice_texts.json がありません。サイトのフォルダ（docs）で動かしてください。"); sys.exit(1)
need = set()
for f in glob.glob("*.html"):
    m = re.search(r'id="voice-data">(.*?)</script>', open(f, encoding="utf-8").read(), re.S)
    if m: need |= {p["h"] for p in json.loads(m.group(1).replace("<\\/", "</"))["parts"] if re.match(r"(q|h|a|s\d+)$", p["id"])}
ok = True
print("例題の音声：1つの声につき %d 個" % len(need))
for name, d in (("ずんだもん", "audio"), ("もち子さん", "audio_mochiko")):
    fs = os.listdir(d) if os.path.isdir(d) else []
    have = {os.path.splitext(f)[0] for f in fs if f.endswith((".mp3", ".wav"))}
    wav = sum(f.endswith(".wav") for f in fs)
    print("%s：できた %d 個 / まだ %d 個 / 例題以外 %d 個" % (name, len(need & have), len(need - have), len(have - need)))
    if need - have or "manifest.json" not in fs: ok = False; print("  → まだ途中です。make_voice_fast.bat をもう一度動かすと、続きから作ります。")
    if wav: ok = False; print("  → 大きいままの wav が %d 個あります。ffmpeg を入れてから作り直してください。" % wav)
mb = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(".") for f in fs) / 1e6
print("サイト全体の大きさ：%.0f MB（上限 1000 MB）" % mb)
if mb > LIMIT: ok = False; print("  → 大きすぎます。プッシュしないで、この画面を Claude に見せてください。")
print("\n[OK] プッシュできます。" if ok else "\n[NG] まだプッシュしないでください。")
