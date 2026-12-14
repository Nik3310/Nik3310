import os,json,io,colorsys,html
from pathlib import Path
from collections import Counter
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from PIL import Image
U="Nik3310"
def api(p):
    with urlopen(Request("https://api.github.com/"+p,headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Accept":"application/vnd.github+json"}),timeout=30) as f:
        return json.load(f)
def e(s): return html.escape(str(s or "")).replace("\n"," ")
u=api("users/"+U)
repos=[]
for p in range(1,100):
    batch=api(f"users/{U}/repos?type=owner&per_page=100&page={p}")
    repos.extend(r for r in batch if not r["private"] and not r["fork"] and r["name"].lower()!=U.lower())
    if len(batch)<100: break
seq=api("repos/SeqLinux/seqlinux")
active=sorted([r for r in repos if not r["archived"]],key=lambda r:r["pushed_at"] or "",reverse=True)
with urlopen(u["avatar_url"],timeout=30) as f:
    im=Image.open(io.BytesIO(f.read())).convert("RGB").resize((96,96))
pink=green=0
for r,g,b in im.getdata():
    h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255)
    if s>.22 and v>.25:
        pink+=h>.82 or h<.035
        green+=.19<h<.48
accent="#e5a0b7" if pink>green and pink>100 else "#79c99e"
langs=Counter()
for r in active+[seq]:
    langs.update(api("repos/"+r["full_name"]+"/languages"))
release="No published release"
try:
    rel=api("repos/SeqLinux/seqlinux/releases/latest")
    release=f"[{e(rel['tag_name'])}]({rel['html_url']})"
except HTTPError as ex:
    if ex.code!=404: raise
lines=["# nik3310.","","IT student / Developer / Linux enthusiast","","Creating things I wish existed.","","![Overview](assets/profile.svg)","","### SeqLinux","","An Arch-based Linux distribution.","",f"[Repository]({seq['html_url']}) · {seq['stargazers_count']} stars · {release}","","### Projects",""]
for r in active[:5]:
    lines.append(f"- [{e(r['name'])}]({r['html_url']}) — {e(r['description'] or r['language'] or 'Project')}")
lines+=["","### Technologies",""," · ".join(e(k) for k,v in langs.most_common(8)) or "No language data","","---","","<sub>Automatically maintained by SeqProfile.</sub>",""]
Path("README.md").write_text("\n".join(lines),encoding="utf-8")
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="100" viewBox="0 0 720 100">','<rect width="720" height="100" rx="8" fill="#161b22"/>']
for i,(v,l) in enumerate([(sum(r["stargazers_count"] for r in repos),"Project stars"),(u["public_repos"],"Public repositories"),(u["followers"],"Followers")]):
    x=120+240*i
    svg.append(f'<text x="{x}" y="45" text-anchor="middle" font-family="sans-serif" font-size="29" fill="{accent}">{v}</text><text x="{x}" y="73" text-anchor="middle" font-family="sans-serif" font-size="13" fill="#b9c0ca">{l}</text>')
svg.append(f'<path d="M16 98 H704" stroke="{accent}" stroke-width="2"/></svg>')
Path("assets").mkdir(exist_ok=True)
Path("assets/profile.svg").write_text("".join(svg),encoding="utf-8")
