"""Free / near-free images from Cloudflare Workers AI through the cu-imagegen worker.
Key: ~/.config/cu/imagegen.env (CU_IMG_KEY). Free allowance: 10,000 neurons a day (resets 00:00 UTC).
usage: python cf_image.py MODEL OUT.png "prompt" [--ref a.png ...] [--steps N] [--w 1344 --h 768]"""
import argparse, base64, json, os, urllib.request
URL = "https://cu-imagegen.alcharles1980.workers.dev/"
M = {"schnell": "@cf/black-forest-labs/flux-1-schnell", "klein4": "@cf/black-forest-labs/flux-2-klein-4b",
     "klein9": "@cf/black-forest-labs/flux-2-klein-9b", "dev2": "@cf/black-forest-labs/flux-2-dev",
     "phoenix": "@cf/leonardo/phoenix-1.0", "lucid": "@cf/leonardo/lucid-origin"}
def key():
    for l in open(os.path.expanduser("~/.config/cu/imagegen.env")):
        if l.startswith("CU_IMG_KEY="): return l.split("=", 1)[1].strip()
def gen(model, prompt, out, refs=(), steps=None, w=1344, h=768):
    body = {"model": M.get(model, model), "prompt": prompt, "width": w, "height": h,
            "refs": [base64.b64encode(open(r, "rb").read()).decode() for r in refs]}
    if steps: body["steps"] = steps
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"x-key": key(), "content-type": "application/json", "user-agent": "cu-studio/1.0"})
    d = json.load(urllib.request.urlopen(req, timeout=180))
    if "image" not in d: raise RuntimeError(str(d)[:300])
    open(out, "wb").write(base64.b64decode(d["image"])); return out
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("model"); a.add_argument("out"); a.add_argument("prompt")
    a.add_argument("--ref", action="append", default=[]); a.add_argument("--steps", type=int); a.add_argument("--w", type=int, default=1344); a.add_argument("--h", type=int, default=768)
    x = a.parse_args(); print(gen(x.model, x.prompt, x.out, x.ref, x.steps, x.w, x.h))
