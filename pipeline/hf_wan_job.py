import os, time, json, torch
from huggingface_hub import HfApi
from diffusers import WanPipeline, AutoencoderKLWan
from diffusers.utils import export_to_video
REPO=os.environ['REPO']; TAG=os.environ['TAG']; api=HfApi()
t0=time.time(); log={}
mid="Wan-AI/Wan2.2-TI2V-5B-Diffusers"
vae=AutoencoderKLWan.from_pretrained(mid,subfolder="vae",torch_dtype=torch.float32)
pipe=WanPipeline.from_pretrained(mid,vae=vae,torch_dtype=torch.bfloat16).to("cuda")
log['load_s']=round(time.time()-t0); print('loaded',log['load_s'],flush=True)
SET=("Grey concrete countertop, terracotta vases and cream ceramic canisters softly blurred in the background, "
     "soft natural window daylight, warm brown, cream and caramel tones, realistic home baking video, shallow depth of field, no text.")
P={
 "1_batter_pour":"Vertical cooking video, static tripod shot at a 45-degree angle. A woman's hands slowly pour thick glossy chocolate cake batter from a cream ceramic bowl into a square aluminium baking tin lined with parchment paper; the batter ribbons and folds as it lands and spreads. "+SET,
 "2_ganache_pour":"Vertical cooking video, static top-down overhead shot. A woman's hands tip a clear glass bowl and pour smooth, shiny melted chocolate ganache onto a baked dark chocolate cake in a square aluminium tin; the ganache spreads slowly towards the edges. "+SET,
 "3_fork_reveal":"Vertical cooking video, static close-up at a 45-degree angle. A square piece of chocolate cake covered in a thick glossy layer of chocolate ganache sits on a white plate; a woman's hand pushes a silver fork into it and lifts out a bite, revealing moist dark chocolate sponge inside. "+SET,
}
NEG=("blurry, low quality, distorted hands, extra fingers, deformed fingers, morphing objects, jittery, flicker, cartoon, "
     "illustration, text, watermark, subtitles, static image, oversaturated")
for name,p in P.items():
    t=time.time()
    fr=pipe(prompt=p,negative_prompt=NEG,height=1280,width=704,num_frames=121,guidance_scale=5.0,
            num_inference_steps=40,generator=torch.Generator("cuda").manual_seed(7)).frames[0]
    fn=f"/tmp/{name}.mp4"; export_to_video(fr,fn,fps=24)
    log[name]=round(time.time()-t); print(name,log[name],'s',flush=True)
    api.upload_file(path_or_fileobj=fn,path_in_repo=f"{TAG}/{name}.mp4",repo_id=REPO,repo_type="dataset",commit_message=f"{TAG} {name}")
log['total_s']=round(time.time()-t0)
json.dump(log,open('/tmp/log.json','w'))
api.upload_file(path_or_fileobj='/tmp/log.json',path_in_repo=f"{TAG}/log.json",repo_id=REPO,repo_type="dataset",commit_message=f"{TAG} log")
print('done',log,flush=True)
