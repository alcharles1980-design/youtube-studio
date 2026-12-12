import json, os, sys, time, urllib.request
KEY=[l.split('=',1)[1].strip() for l in open(os.path.expanduser('~/.config/kie/kie.env')) if l.startswith('KIE_API_KEY')][0]
H={'Authorization':'Bearer '+KEY,'Content-Type':'application/json'}
def call(method,url,body=None):
    r=urllib.request.Request(url,data=json.dumps(body).encode() if body else None,headers=H,method=method)
    return json.load(urllib.request.urlopen(r,timeout=60))
def create(model,inp): return call('POST','https://api.kie.ai/api/v1/jobs/createTask',{'model':model,'input':inp})
def info(tid): return call('GET',f'https://api.kie.ai/api/v1/jobs/recordInfo?taskId={tid}')
def credit(): return call('GET','https://api.kie.ai/api/v1/chat/credit')['data']
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='create':
        print(json.dumps(create(sys.argv[2],json.load(open(sys.argv[3])))))
    elif cmd=='wait':
        tid=sys.argv[2]; out=sys.argv[3]; t0=time.time()
        while time.time()-t0<900:
            d=info(tid)['data']; st=d.get('state')
            if st in('success','fail'):
                print(st,d.get('failMsg'),'credits',d.get('creditsConsumed'),'costTime',d.get('costTime'))
                if st=='success':
                    u=json.loads(d['resultJson'])['resultUrls'][0]; urllib.request.urlretrieve(u,out); print('saved',out)
                break
            time.sleep(15)
        print('balance',credit())
