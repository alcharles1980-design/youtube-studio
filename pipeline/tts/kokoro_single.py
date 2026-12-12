import soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
k=Kokoro("kokoro.onnx","voices.bin")
lines=["An interest rate is the price of borrowing money.",
"Borrow one hundred dollars at five percent, and you pay back one hundred and five.",
"Save it instead, and the bank pays you."]
gap=np.zeros(int(24000*0.25),dtype=np.float32)
out=[];durs=[]
for t in lines:
    a,sr=k.create(t,voice="am_michael",speed=1.1,lang="en-us")
    out+= [a,gap]; durs.append(round(len(a)/sr+0.25,3))
sf.write("voice.wav",np.concatenate(out),24000)
print(durs,sum(durs))
