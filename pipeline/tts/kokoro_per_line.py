import soundfile as sf, numpy as np, json
from kokoro_onnx import Kokoro
k=Kokoro("kokoro.onnx","voices.bin")
lines=["Hi Tanya! A structured product is two investments, wrapped into one.",
"Say you invest one hundred dollars. About ninety goes into a safe bond, that grows back to one hundred by the end.",
"The other ten buys a derivative, called an option, that pays off if the market rises.",
"Market up? You share in the gains. Market down? You still get your hundred back.",
"The catch: gains are often capped, your money is locked in, and it's only as safe as the bank that issued it."]
gap=np.zeros(int(24000*0.3),dtype=np.float32)
out=[];durs=[]
for t in lines:
    a,sr=k.create(t,voice="af_heart",speed=1.08,lang="en-us")
    out+=[a,gap]; durs.append(round(len(a)/sr+0.3,3))
sf.write("voice.wav",np.concatenate(out),24000)
json.dump(durs,open("durs.json","w")); print(durs,sum(durs))
