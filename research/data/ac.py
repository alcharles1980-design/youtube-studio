import json,urllib.parse,subprocess,concurrent.futures as cf,string,collections
def ac(q):
    u="https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&hl=en&gl=us&q="+urllib.parse.quote(q)
    r=subprocess.run(['curl','-s','--max-time','15',u],capture_output=True,text=True).stdout
    try: return json.loads(r)[1]
    except: return []
SEEDS=["stock market","stock market crash","index funds","s&p 500","etf","dividend stocks","how to invest","investing for beginners","compound interest","recession","inflation","interest rates","federal reserve","fed rate","national debt","us debt","tariffs","housing market","gold price","bitcoin","nvidia","tesla stock","apple stock","berkshire hathaway","warren buffett","charlie munger","michael burry","ray dalio","jim simons","blackrock","vanguard","costco","walmart","amazon","enron","lehman brothers","wework","ftx","private equity","hedge funds","short selling","bonds","treasury bonds","401k","roth ira","ai bubble","ai stocks","dot com bubble","2008 financial crisis","great depression","why is","how does","what happens if","the rise and fall of","how did","why did"]
ALPHA=["stock market","why is","how does","what happens if","the rise and fall of","warren buffett","how did","why did","recession","fed"]
qs=SEEDS+[f"{a} {c}" for a in ALPHA for c in string.ascii_lowercase]
with cf.ThreadPoolExecutor(8) as ex: res=dict(zip(qs,ex.map(ac,qs)))
json.dump(res,open('ac.json','w'))
print(len(qs), sum(1 for v in res.values() if v))
