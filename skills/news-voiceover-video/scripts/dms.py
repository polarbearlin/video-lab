# 案例库工具：用法见 references/cases.md 第四节
import json,sys,urllib.request,urllib.parse,datetime
for q in sys.argv[1:]:
    u="https://api.dailymotion.com/videos?"+urllib.parse.urlencode({"search":q,"fields":"id,title,owner.screenname,duration,created_time","limit":12,"sort":"relevance","longer_than":0.3,"shorter_than":15})
    d=json.load(urllib.request.urlopen(u,timeout=30))
    print("##",q)
    for v in d["list"]:
        print(f'  {v["id"]} {v["duration"]:>4}s {datetime.date.fromtimestamp(v["created_time"])} [{v["owner.screenname"][:22]}] {v["title"][:90]}')
