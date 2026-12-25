# -*- coding: utf-8 -*-
# 音声がいくつできたかと、サイトごとの大きさ（GitHub Pages は1つのサイトにつき1GBまで）を調べる。
import glob, json, os, re, sys
LIMIT = 950   # MB。上限1GBの少し手前で止める
SIDE = 3      # 例題以外の音声を分けて置くリポジトリの数（gen_voice.py・voice.js と同じ）
if not os.path.exists("voice_texts.json"):
    print("voice_texts.json がありません。サイトのフォルダ（docs）で動かしてください。"); sys.exit(1)
core, every = set(), set()
for f in glob.glob("*.html"):
    m = re.search(r'id="voice-data">(.*?)</script>', open(f, encoding="utf-8").read(), re.S)
    if not m: continue
    d = json.loads(m.group(1).replace("<\\/", "</"))     # side：あとから足した難問。音声は voice1〜3 に置く
    for p in d["parts"]:
        every.add(p["h"])
        if not d.get("side") and re.match(r"(q|h|a|s\d+)$", p["id"]): core.add(p["h"])
base = os.path.dirname(os.path.dirname(os.path.abspath(".")))
sites = [("suurabo-oni（例題）", ".", core)]
for i in range(SIDE):
    sites.append(("suurabo-oni-voice%d（練習・章末・追加の難問）" % (i + 1), os.path.join(base, "suurabo-oni-voice%d" % (i + 1)), {h for h in every - core if int(h[:4], 16) % SIDE == i}))
for title, root, need in sites:
    ok = True; print("■ " + title)
    for name, d in (("ずんだもん", "audio"), ("もち子さん", "audio_mochiko")):
        p = os.path.join(root, d); fs = os.listdir(p) if os.path.isdir(p) else []
        have = {os.path.splitext(f)[0] for f in fs if f.endswith((".mp3", ".wav"))}
        wav = sum(f.endswith(".wav") for f in fs)
        print("  %s：%d 個のうち、できた %d 個 / まだ %d 個" % (name, len(need), len(need & have), len(need - have)))
        if need - have or "manifest.json" not in fs: ok = False
        if have - need: print("    （ここでは使わない音声が %d 個あります）" % len(have - need))
        if wav: ok = False; print("    → 大きいままの wav が %d 個あります。ffmpeg を入れてから作り直してください。" % wav)
    mb = 0
    for r, ds, fs in os.walk(root):
        if ".git" in ds: ds.remove(".git")
        mb += sum(os.path.getsize(os.path.join(r, f)) for f in fs) / 1e6
    print("  大きさ：%.0f MB（上限 1000 MB）" % mb)
    if mb > LIMIT: print("  [NG] 大きすぎます。プッシュしないで、この画面を Claude に見せてください。")
    elif not ok: print("  [NG] まだ途中です。make_voice_fast.bat をもう一度動かすと、続きから作ります。")
    else: print("  [OK] プッシュできます。")
    print()
