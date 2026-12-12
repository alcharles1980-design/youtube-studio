from huggingface_hub import HfApi, get_token
api=HfApi(); REPO='Greattests/qrl-exp0070-job'; TAG='recipe_wan_test1'
api.upload_file(path_or_fileobj='/home/claude/wan/gen.py',path_in_repo=f'{TAG}/gen.py',repo_id=REPO,repo_type='dataset',commit_message=f'{TAG} script')
cmd=['bash','-c',f'pip install -q -U "diffusers>=0.35" transformers accelerate ftfy imageio imageio-ffmpeg sentencepiece huggingface_hub && hf download "$REPO" {TAG}/gen.py --repo-type dataset --local-dir /work && python /work/{TAG}/gen.py']
job=api.run_job(image='pytorch/pytorch:2.6.0-cuda12.4-cudnn9-runtime',command=cmd,flavor='a100-large',
                env={'REPO':REPO,'TAG':TAG},secrets={'HF_TOKEN':get_token()},timeout=2700)
print('job',job.id)
