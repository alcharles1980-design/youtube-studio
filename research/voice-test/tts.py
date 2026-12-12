import soundfile as sf, sys, time
from kokoro_onnx import Kokoro
k = Kokoro("kokoro-v1.0.onnx", "voices-v1.0.bin")
text = open("script.txt").read().strip()
for v, lang in [("am_michael","en-us"),("am_adam","en-us"),("am_fenrir","en-us"),("am_puck","en-us"),("bm_george","en-gb"),("bm_lewis","en-gb"),("af_heart","en-us"),("bf_emma","en-gb")]:
    t=time.time(); s, sr = k.create(text, voice=v, speed=1.0, lang=lang)
    sf.write(f"kokoro-{v}.wav", s, sr); print(v, round(len(s)/sr,1), "s audio,", round(time.time()-t,1), "s to make")
