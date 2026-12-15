"""Free / near-free images from Cloudflare Workers AI through the cu-imagegen worker.
Key: ~/.config/cu/imagegen.env (CU_IMG_KEY). Free allowance: 10,000 neurons a day (resets 00:00 UTC).
usage: python cf_image.py MODEL OUT.png "prompt" [--ref a.png ...] [--steps N] [--w 1344 --h 768] [--not-for-publication]

RIGHTS GUARD (15 Dec 2026, setup review): only `klein4` (FLUX.2 klein 4B) may make a picture that is published: its page said Apache 2.0 on 14 Dec 2026
(research/licences/2026-12-14_lookups.md). The 9B model is non-commercial and the others have not been checked. Any other model name is REFUSED unless
--not-for-publication is given; then the output file name carries _NOTPUB (a.png -> a_NOTPUB.png) and the model is written beside it (a_NOTPUB.png.model.txt)."""
import argparse, base64, json, os, pathlib, urllib.request
URL = "https://cu-imagegen.alcharles1980.workers.dev/"
M = {"schnell": "@cf/black-forest-labs/flux-1-schnell", "klein4": "@cf/black-forest-labs/flux-2-klein-4b",
     "klein9": "@cf/black-forest-labs/flux-2-klein-9b", "dev2": "@cf/black-forest-labs/flux-2-dev",
     "phoenix": "@cf/leonardo/phoenix-1.0", "lucid": "@cf/leonardo/lucid-origin"}
PUBLISHABLE = {"klein4", "@cf/black-forest-labs/flux-2-klein-4b"}      # the one model checked for commercial use (channel/RIGHTS.md row 4)
def guard(model, out, not_for_publication=False):
    """-> the file name to write. A model that is not checked for commercial use is refused, unless the picture is marked not for publication."""
    if model in PUBLISHABLE: return str(out)
    if not not_for_publication:
        raise SystemExit(f"cf_image: REFUSED model {model!r}: only klein4 (Apache 2.0, read 14 Dec 2026) may make a picture that is published. "
                         f"For a test picture that will never be published, add --not-for-publication (the file name then carries _NOTPUB).")
    p = pathlib.Path(out); return str(p.with_name(p.stem + "_NOTPUB" + p.suffix))
def key():
    for l in open(os.path.expanduser("~/.config/cu/imagegen.env")):
        if l.startswith("CU_IMG_KEY="): return l.split("=", 1)[1].strip()
def gen(model, prompt, out, refs=(), steps=None, w=1344, h=768, not_for_publication=False):
    out = guard(model, out, not_for_publication)          # before any key is read or any request is made
    body = {"model": M.get(model, model), "prompt": prompt, "width": w, "height": h,
            "refs": [base64.b64encode(open(r, "rb").read()).decode() for r in refs]}
    if steps: body["steps"] = steps
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"x-key": key(), "content-type": "application/json", "user-agent": "cu-studio/1.0"})
    d = json.load(urllib.request.urlopen(req, timeout=180))
    if "image" not in d: raise RuntimeError(str(d)[:300])
    open(out, "wb").write(base64.b64decode(d["image"]))
    if "_NOTPUB" in pathlib.Path(out).stem and model not in PUBLISHABLE: open(str(out) + ".model.txt", "w").write(f"{model} ({M.get(model, model)})\nNOT FOR PUBLICATION\n")
    return out
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("model"); a.add_argument("out"); a.add_argument("prompt")
    a.add_argument("--ref", action="append", default=[]); a.add_argument("--steps", type=int); a.add_argument("--w", type=int, default=1344); a.add_argument("--h", type=int, default=768); a.add_argument("--not-for-publication", action="store_true")
    x = a.parse_args(); print(gen(x.model, x.prompt, x.out, x.ref, x.steps, x.w, x.h, x.not_for_publication))
