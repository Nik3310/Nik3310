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
Path("assets").mkdir(exist_ok=True)
def project_card(repo, key):
    import textwrap
    name=repo["name"]
    description=repo["description"] or "Software project"
    language=repo["language"] or "Mixed languages"
    rows=textwrap.wrap(description, width=78)[:2] or [""]
    h=78+16*(len(rows)-1)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{h}" viewBox="0 0 720 {h}"><rect x="1" y="1" width="718" height="{h-2}" rx="10" fill="#161b22" stroke="#30363d"/><rect x="22" y="15" width="3" height="{h-30}" rx="1.5" fill="{accent}"/>',f'<text x="40" y="30" font-family="system-ui,sans-serif" font-size="17" font-weight="600" fill="{accent}">{e(name[:48])}</text>',f'<text x="652" y="29" text-anchor="end" font-family="system-ui,sans-serif" font-size="11" fill="#b9c0ca">{e(language)}</text>',f'<path d="M676 37 H694 M687 30 L694 37 L687 44" fill="none" stroke="{accent}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>']
    for i,row in enumerate(rows):
        parts.append(f'<text x="40" y="{53+i*16}" font-family="system-ui,sans-serif" font-size="13" fill="#b9c0ca">{e(row)}</text>')
    parts.append("</svg>")
    Path(f"assets/{key}.svg").write_text("".join(parts),encoding="utf-8")
    return f'[<img width="100%" src="assets/{key}.svg" alt="{e(name)}" />]({repo["html_url"]})'
lines=["<div align=\"center\"><img width=\"100%\" src=\"assets/header-v16.svg\" alt=\"Nik3310 — Developer, Linux enthusiast\" /></div>","","### Featured project","",f'[<img width="100%" src="assets/featured-v12.svg" alt="SeqLinux — featured project" />]({seq["html_url"]})', "", f"Release: {release} · {seq['stargazers_count']} stars","","---","","### Recent projects",""]
for i,r in enumerate(active[:5]):
    lines.append(project_card(r,f"project-card-v15-{i}")+"  ")
lines+=["","---","","### Technologies","","<div align=\"center\"><img width=\"100%\" src=\"assets/languages-v12.svg\" alt=\"Languages by source code size\" /></div>","","<div align=\"center\"><sub>Automatically maintained by AutoProfile</sub></div>",""]
Path("README.md").write_text("\n".join(lines),encoding="utf-8")
Path("assets").mkdir(exist_ok=True)
def start(h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{h}" viewBox="0 0 720 {h}"><rect x="1" y="1" width="718" height="{h-2}" rx="12" fill="#161b22" stroke="#30363d"/>']
def label(x,y,t,size=13,color="#b9c0ca",anchor="start",weight="400"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="system-ui,sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}">{e(t)}</text>'
svg=start(202)
svg += [f'<rect x="25" y="25" width="4" height="50" rx="2" fill="{accent}"/>',label(43,49,"Nik3310",32,"#e6edf3",weight="700"),label(44,72,"Developer / Linux enthusiast / IT student",14),label(695,36,"AutoProfile",10,accent,"end"),label(26,104,"Creating things I wish existed.",15,accent),'<path d="M25 121 H695" stroke="#30363d"/>']
for i,(v,l) in enumerate([(sum(r["stargazers_count"] for r in repos),"Project stars"),(u["public_repos"],"Public repositories"),(u["followers"],"Followers")]):
    x=120+240*i
    svg.extend([label(x,157,v,25,accent,"middle","600"),label(x,179,l,12,"#b9c0ca","middle")])
    if i<2: svg.append(f'<path d="M{240*(i+1)} 136 v48" stroke="#30363d"/>')
svg.append("</svg>")
Path("assets/header-v16.svg").write_text("".join(svg),encoding="utf-8")
top=langs.most_common(6)
total=sum(langs.values()) or 1
svg=start(46+len(top)*28)
svg.append(label(24,27,"LANGUAGES / BY SOURCE SIZE",11,accent))
for i,(k,v) in enumerate(top):
    y=43+i*28
    svg.extend([label(24,y+12,k,13,"#e6edf3"),f'<rect x="175" y="{y+3}" width="450" height="8" rx="4" fill="#30363d"/>',f'<rect x="175" y="{y+3}" width="{450*v/total:.2f}" height="8" rx="4" fill="{accent}"/>',label(695,y+12,f"{100*v/total:.1f}%",12,"#b9c0ca","end")])
svg.append("</svg>")
Path("assets/languages-v12.svg").write_text("".join(svg),encoding="utf-8")

svg=start(112)
svg.extend([f'<rect x="22" y="22" width="4" height="68" rx="2" fill="{accent}"/>',label(42,32,"FEATURED / LINUX",11,accent),label(42,63,"SeqLinux",25,accent,weight="700"),label(42,88,"An Arch-based Linux distribution.",14),label(685,63,"→",24,accent,"end")])
svg.append("</svg>")
Path("assets/featured-v12.svg").write_text("".join(svg),encoding="utf-8")
