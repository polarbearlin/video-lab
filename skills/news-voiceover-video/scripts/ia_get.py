# 案例库工具：用法见 references/cases.md 第四节
import json,sys,urllib.request,subprocess
for ident,name in [a.split('=') for a in sys.argv[1:]]:
    m=json.load(urllib.request.urlopen(f"https://archive.org/metadata/{ident}",timeout=60))
    fs=[f for f in m.get('files',[]) if f['name'].lower().endswith(('.mp4','.mpeg4','.webm','.mkv'))]
    fs.sort(key=lambda f:-int(f.get('size',0) or 0))
    if not fs: print('NOFILE',ident,[f['name'] for f in m.get('files',[])][:10]); continue
    f=fs[0]; url=f"https://archive.org/download/{ident}/{urllib.parse.quote(f['name'])}"
    print(ident,f['name'],int(f.get('size',0))//1e6,'MB',flush=True)
    subprocess.run(['curl','-sL','--max-time','1200','-o',f"ia/{name}.{f['name'].rsplit('.',1)[1]}",url])
