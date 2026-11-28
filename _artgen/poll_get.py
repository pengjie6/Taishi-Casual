import urllib.parse, urllib.request, os, time, sys, json

OUT = os.path.join(os.path.dirname(__file__), "poll")
os.makedirs(OUT, exist_ok=True)

PROMPTS = [
    ("decoL",
     "cute clay plasticine candy shop wall shelf with three glass jars full of colorful gumdrops and a swirl lollipop, pastel pink mint cream, plain flat deep plum purple background, soft studio light, no text, straight on view",
     768, 768),
    ("decoR",
     "cute clay plasticine lollipops bunch and macaron stack on a small wooden shelf, pastel pink mint cream, plain flat deep plum purple background, soft studio light, no text, straight on view",
     768, 768),
]


def fetch(name, prompt, w, h, tries=8):
    path = os.path.join(OUT, name + ".img")
    if os.path.exists(path) and os.path.getsize(path) > 20000:
        print("skip", name, os.path.getsize(path))
        return True
    url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt)
           + f"?width={w}&height={h}&nologo=true&seed=4242&model=flux")
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=150) as r:
                data = r.read()
            if len(data) > 20000 and (data[:4] == b"\x89PNG" or data[:3] == b"\xff\xd8\xff"):
                open(path, "wb").write(data)
                print("ok", name, len(data))
                return True
            else:
                print("bad", name, len(data), data[:200])
        except Exception as e:
            print("err", name, i, e)
        time.sleep(25)
    return False


if __name__ == "__main__":
    want = sys.argv[1:] or [p[0] for p in PROMPTS]
    for name, prompt, w, h in PROMPTS:
        if name in want:
            fetch(name, prompt, w, h)
            time.sleep(5)
