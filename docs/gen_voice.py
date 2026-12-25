# -*- coding: utf-8 -*-
# 数ラボの読み上げ音声を、VOICEVOXで高速に作る。
# 使い方: VOICEVOXを起動したまま、サイトのフォルダ（voice_texts.json がある場所）で
#   python gen_voice.py --all                 … 全部（作ってあるものは飛ばす。途中で止めても続きから）
#   python gen_voice.py                       … 例題（問題・解き方・STEP・答案）だけ
#   python gen_voice.py --all --force         … 全部つくり直す
#   --only=ks,kq   …ファイル名がこれで始まるページだけ     --limit=200 …今回作る数の上限
# 速くするコツ:
#   ・start_engines.bat で VOICEVOX のエンジンを複数（または GPU）で起動 → 自動で全部使います
#   ・--host=http://127.0.0.1:50021,http://127.0.0.1:50022 のように手で指定もできます
#   ・--jobs=N で同時に作る数を変える（既定: エンジン数 x 6）
# 読みの辞書: yomi_dict.json に「語: カタカナ」を足すだけ。足した語を含む音声は自動でつくり直します。
import time, json, re, io, wave, shutil, subprocess, urllib.request, urllib.parse, os, sys, glob, threading, zipfile, http.client
from concurrent.futures import ThreadPoolExecutor
def arg(name, default=None):
    return next((a.split("=", 1)[1] for a in sys.argv if a.startswith(name + "=")), default)
VOICE = arg("--voice", "zunda")      # zunda=ずんだもん（audio/）  mochiko=もち子さん（audio_mochiko/）
SPEAKER = int(arg("--speaker", 20 if VOICE == "mochiko" else 3))   # 3=ずんだもん（ノーマル） 20=もち子さん（ノーマル）
AUD = "audio_mochiko" if VOICE == "mochiko" else "audio"
LIMIT = int(arg("--limit", 10**9))
ONLY = arg("--only"); ONLY = ONLY.split(",") if ONLY else None
ALL = "--all" in sys.argv
FORCE = "--force" in sys.argv
# 数ラボ鬼は、サイト全体を1GBに収めるため、例題だけを32kで作る（--all は付けない）
#   python gen_voice.py --rest   … 例題以外（練習問題・章末・追加の難問）。suurabo-oni の隣の suurabo-oni-voice1〜3 に分けて作る
BITRATE = arg("--bitrate", "32k")
ffmpeg = shutil.which("ffmpeg")
REST = "--rest" in sys.argv
SIDE = 3
def part(h): return int(h[:4], 16) % SIDE        # どのリポジトリに置くか（voice.js の sideDir と同じ）
BASE = os.path.dirname(os.path.dirname(os.path.abspath(".")))   # suurabo-oni フォルダの1つ上
SIDES = [os.path.join(BASE, "suurabo-oni-voice%d" % (i + 1)) for i in range(SIDE)]
def adir(h): return SIDES[part(h)] + "/" + AUD if REST else AUD
DIRS = [s + "/" + AUD for s in SIDES] if REST else [AUD]
for d in DIRS: os.makedirs(d, exist_ok=True)
if REST:
    for s in SIDES:
        open(s + "/.nojekyll", "a").close()
        if not os.path.exists(s + "/index.html"):
            open(s + "/index.html", "w", encoding="utf-8").write('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>数ラボ鬼 音声</title><p>数ラボ鬼の読み上げ音声の置き場です。音声：VOICEVOX:ずんだもん／VOICEVOX:もち子(cv 明日葉よもぎ)</p><p><a href="/suurabo-oni/">数ラボ鬼へ</a></p>')
    print("例題以外の音声を、次のフォルダに分けて作ります:", " / ".join(SIDES))

# ---------- エンジンの検出（50021〜50030 で動いているものを全部使う） ----------
def alive(host):
    try:
        urllib.request.urlopen(host + "/version", timeout=3).read(); return True
    except Exception:
        return False
if arg("--host"):
    HOSTS = [h.strip().rstrip("/") for h in arg("--host").split(",") if h.strip()]
else:
    HOSTS = [h for h in ("http://127.0.0.1:%d" % p for p in range(50021, 50031)) if alive(h)]
if not HOSTS or not all(alive(h) for h in HOSTS):
    print("VOICEVOXにつながりません。VOICEVOXを起動してから、もう一度実行してください。"); sys.exit(1)
JOBS = int(arg("--jobs", min(48, 4 * len(HOSTS))))
print("エンジン %d 個 / 同時 %d 件で作ります" % (len(HOSTS), JOBS))

# ---------- 接続の使い回し（毎回つなぎ直さない） ----------
_tl = threading.local()
def post(host, path, data=None, ctype=None):
    conns = _tl.__dict__.setdefault("c", {})
    for attempt in range(2):
        c = conns.get(host)
        if c is None:
            u = urllib.parse.urlparse(host); c = conns[host] = http.client.HTTPConnection(u.hostname, u.port, timeout=600)
        try:
            c.request("POST", path, body=data, headers={"Content-Type": ctype} if ctype else {})
            r = c.getresponse(); body = r.read()
            if r.status >= 400: raise RuntimeError("HTTP %d %s" % (r.status, path))
            return body
        except (http.client.HTTPException, OSError):
            c.close(); conns.pop(host, None)
            if attempt: raise

# ---------- 読みの辞書（yomi_dict.json）を全エンジンに登録。変えた語は自動で作り直す ----------
def load_dict():
    try: return json.load(open("yomi_dict.json", encoding="utf-8"))
    except Exception: return {}
YOMI = load_dict()
SNAP = DIRS[0] + "/_dict_snapshot.json"
# 記録がないときは、この辞書を作る前の語（旧23語）だけ登録済みだったものとして比べる
V0 = {"底面積":"テイメンセキ","底面":"テイメン","底辺":"テイヘン","正四面体":"セイシメンタイ","正八面体":"セイハチメンタイ","正六面体":"セイロクメンタイ","正四角錐":"セイシカクスイ","正三角錐":"セイサンカクスイ","外心":"ガイシン","内心":"ナイシン","垂心":"スイシン","傍心":"ボウシン","重心":"ジュウシン","外接円":"ガイセツエン","内接円":"ナイセツエン","外接":"ガイセツ","内接":"ナイセツ","正三角形":"セイサンカッケイ","正六角形":"セイロッカッケイ","正八角形":"セイハッカッケイ","外れ値":"ハズレチ","真偽":"シンギ","偽":"ギ"}
try: OLD = json.load(open(SNAP, encoding="utf-8"))
except Exception: OLD = V0
CHANGED = [w for w, y in YOMI.items() if OLD.get(w) != y]
def register_dict(host):
    try:
        have = {w["surface"]: (u, w["pronunciation"]) for u, w in json.loads(urllib.request.urlopen(host + "/user_dict", timeout=30).read().decode()).items()}
    except Exception:
        have = {}
    ok = 0
    for surface, yomi_ in YOMI.items():
        if surface in have and have[surface][1] == yomi_: continue
        try:
            if surface in have:
                req = urllib.request.Request(host + "/user_dict_word/%s?" % have[surface][0] + urllib.parse.urlencode(dict(surface=surface, pronunciation=yomi_, accent_type=1, priority=9)), method="PUT")
                urllib.request.urlopen(req, timeout=30).read()
            else:
                post(host, "/user_dict_word?" + urllib.parse.urlencode(dict(surface=surface, pronunciation=yomi_, accent_type=1, priority=9)))
            ok += 1
        except Exception as e:
            print("  辞書登録できず:", surface, e)
    return ok
for h in HOSTS:
    n = register_dict(h)
    if n: print("%s に読みの辞書を %d 語登録しました" % (h, n))

# ---------- 1つの音声をつくる ----------
def synth_lines(host, lines):
    qs = [json.loads(post(host, "/audio_query?" + urllib.parse.urlencode({"text": l, "speaker": SPEAKER}))) for l in lines]
    if len(qs) > 1:
        try:   # まとめて1回で合成（通信が少なく速い）
            z = zipfile.ZipFile(io.BytesIO(post(host, "/multi_synthesis?speaker=%d" % SPEAKER, json.dumps(qs).encode(), "application/json")))
            names = sorted(z.namelist())
            if len(names) == len(qs): return [z.read(n) for n in names]
        except Exception:
            pass
    return [post(host, "/synthesis?speaker=%d" % SPEAKER, json.dumps(q).encode(), "application/json") for q in qs]

def speak(host, text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    out = io.BytesIO(); w = None
    for data in synth_lines(host, lines):
        wav = wave.open(io.BytesIO(data))
        if w is None:
            w = wave.open(out, "wb"); w.setparams(wav.getparams())
        w.writeframes(wav.readframes(wav.getnframes()))
        w.writeframes(b"\x00\x00" * int(wav.getframerate() * 0.4))   # 文のあいだの間（ま）
    w.close(); return out.getvalue()

bad = {}      # エンジンごとの、続けて失敗した回数
def pick(i):
    """使うエンジンを選ぶ。5回続けて失敗したエンジンは、ほかが動いていれば休ませる"""
    ok = [x for x in HOSTS if bad.get(x, 0) < 5] or HOSTS
    return ok[i % len(ok)]

def make(idx, h, text):
    fn = h + (".mp3" if ffmpeg else ".wav")
    host = pick(idx)
    try: wav = speak(host, text)
    except Exception:
        bad[host] = bad.get(host, 0) + 1
        if bad[host] == 5 and len(HOSTS) > 1: print("%s は失敗が続くので休ませ、ほかのエンジンで作ります" % host, flush=True)
        raise
    bad[host] = 0
    if ffmpeg:
        wav = subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-threads", "1", "-i", "-", "-ac", "1", "-b:a", BITRATE, "-f", "mp3", "-"], input=wav, capture_output=True, check=True).stdout
    tmp = adir(h) + "/" + fn + ".tmp"
    open(tmp, "wb").write(wav); os.replace(tmp, adir(h) + "/" + fn)   # 途中で止めても壊れたファイルを残さない
    return h, fn

texts = json.load(open("voice_texts.json", encoding="utf-8"))
want = {}; cores = set()
for f in sorted(glob.glob("*.html")):
    if ONLY and not any(f.startswith(o) or f.startswith("kaito-" + o) for o in ONLY): continue
    m = re.search(r'id="voice-data">(.*?)</script>', open(f, encoding="utf-8").read(), re.S)
    if not m: continue
    D = json.loads(m.group(1).replace("<\\/", "</"))     # side：あとから足した難問。音声は voice1〜3 に置く
    for p in D["parts"]:
        core = not D.get("side") and (p["id"] in ("q", "h", "a") or re.match(r"s\d+$", p["id"]))
        if core and not f.startswith("kaito-"): cores.add(p["h"])
        if ALL or REST or (core and not f.startswith("kaito-")): want[p["h"]] = texts.get(p["h"]) or p["text"]

if REST:
    want = {h: t for h, t in want.items() if h not in cores}
    mv = 0                      # 前に docs の中に作ってあった分は、作り直さずに移す
    for h in want:
        for e in (".mp3", ".wav"):
            a, b = "%s/%s%s" % (AUD, h, e), "%s/%s%s" % (adir(h), h, e)
            if os.path.exists(a) and not os.path.exists(b): shutil.move(a, b); mv += 1
    if mv: print("すでにあった %d 個を、作り直さずに移しました" % mv)

# 辞書に足した・直した語を含む音声は、作ってあっても消して作り直す
if CHANGED:
    redo = [h for h, t in want.items() if any(w in t for w in CHANGED)]
    for h in redo:
        for e in (".mp3", ".wav"):
            try: os.remove("%s/%s%s" % (adir(h), h, e))
            except OSError: pass
    print("辞書の変更（%d 語）にともない %d 件をつくり直します" % (len(CHANGED), len(redo)))

todo = [(h, t) for h, t in want.items() if FORCE or not (os.path.exists("%s/%s.mp3" % (adir(h), h)) or os.path.exists("%s/%s.wav" % (adir(h), h)))]
print("対象 %d 件のうち、これから作るのは %d 件" % (len(want), len(todo)))
todo = todo[:LIMIT]
done = 0; fail = 0
t0 = time.time(); lock = threading.Lock()
def safe(it):
    global done, fail
    i, (h, t) = it
    err = None
    for attempt in range(3):          # 時間切れなどは、少し待って3回までやり直す
        try:
            make(i + attempt, h, t); err = None; break
        except Exception as e:
            err = e; time.sleep(3 * (attempt + 1))
    if err is not None:
        with lock: fail += 1
        print("失敗", h, err, flush=True); return
    with lock:
        done += 1
        if done % 50 == 0:
            el = time.time() - t0
            print("  %d / %d  （残り およそ %d 分）" % (done, len(todo), int(el / done * (len(todo) - done) / 60) + 1), flush=True)
with ThreadPoolExecutor(max_workers=JOBS) as ex:
    list(ex.map(safe, enumerate(todo)))
if not fail: json.dump(YOMI, open(SNAP, "w", encoding="utf-8"), ensure_ascii=False)   # 全部できたら辞書の状態を記録
total = 0
for d in (DIRS + [AUD] if REST else DIRS):      # 移したあとの docs 側の目録も直す
    man = {}
    for fn in (os.listdir(d) if os.path.isdir(d) else ()):
        b, e = os.path.splitext(fn)
        if e in (".mp3", ".wav") and (b not in man or e == ".mp3"): man[b] = fn
    if man or d in DIRS: json.dump(man, open(d + "/manifest.json", "w"), ensure_ascii=False)
    if d in DIRS: total += len(man)
print("完了: 目録に %d ファイル（%d 秒）%s" % (total, int(time.time() - t0), "" if not fail else " ／ 失敗 %d 件（もう一度実行すると続きから作ります）" % fail))
