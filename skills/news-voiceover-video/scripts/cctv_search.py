# 案例库工具：用法见 references/cases.md 第四节
import json,sys,urllib.request,urllib.parse
for q in sys.argv[1:]:
    u="https://search.cctv.com/ifsearch.php?"+urllib.parse.urlencode(dict(page=1,qtext=q,sort='relevance',pageSize=12,type='video',vtime=-1,datepid=1,channel='',pageflag=0,qtext_str=''))
    req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
    try: d=json.load(urllib.request.urlopen(req,timeout=20))
    except Exception as e: print('ERR',q,e); continue
    print('##',q)
    for x in d.get('list',[])[:12]:
        t=x.get('all_title','')
        if t.startswith('《'): continue      # 跳过整档节目
        print(' ',x.get('urllink'),'|',t[:80],'|',x.get('uploadtime','')[:10])
