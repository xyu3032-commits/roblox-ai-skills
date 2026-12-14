#!/usr/bin/env python3
"""Generate docs/index.html: a static search page over every skill in README.md."""
import json, re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
readme = (root / "README.md").read_text(encoding="utf-8")
skills, category = [], "Other"
for line in readme.splitlines():
    m = re.match(r"^## (.+?)(?: \(\d+\))?$", line)
    if m:
        category = re.sub(r"^[^\w]+", "", m.group(1)).strip()
        continue
    m = re.match(r"^\| \[([^\]]+)\]\(([^)]+)\) \| (.*?) \| (.*?) \|$", line)
    if m and ("SKILL.md" in m.group(2) or "github.com" in m.group(2)):
        url = m.group(2)
        if not url.startswith("http"):
            url = "https://github.com/xyu3032-commits/roblox-ai-skills/blob/main/" + url
        skills.append({"name": m.group(1), "url": url, "purpose": m.group(3).strip(),
                       "source": m.group(4).strip(), "category": category})
html = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Roblox AI Skills — Search</title>
<style>
body{font-family:system-ui,sans-serif;max-width:900px;margin:2rem auto;padding:0 1rem;background:#0d1117;color:#e6edf3}
input,select{width:100%;padding:.7rem;font-size:1rem;margin:.4rem 0;border-radius:8px;border:1px solid #30363d;background:#161b22;color:#e6edf3}
a{color:#58a6ff;text-decoration:none}.card{border:1px solid #30363d;border-radius:8px;padding:.8rem;margin:.5rem 0}
.meta{color:#8b949e;font-size:.85rem}
</style></head><body>
<h1>🎲 Roblox AI Skills — Search</h1>
<p id="count"></p>
<input id="q" type="search" placeholder="Search by name, keyword, source…" autofocus>
<select id="cat"><option value="">All categories</option></select>
<div id="results"></div>
<script>
const SKILLS = __DATA__;
const q=document.getElementById('q'),cat=document.getElementById('cat'),res=document.getElementById('results'),count=document.getElementById('count');
[...new Set(SKILLS.map(s=>s.category))].sort().forEach(c=>{const o=document.createElement('option');o.value=o.textContent=c;cat.appendChild(o)});
function render(){
  const needle=q.value.toLowerCase(), c=cat.value;
  const hits=SKILLS.filter(s=>(!c||s.category===c)&&(!needle||(s.name+' '+s.purpose+' '+s.source+' '+s.category).toLowerCase().includes(needle)));
  count.textContent=hits.length+' / '+SKILLS.length+' skills';
  res.innerHTML=hits.slice(0,300).map(s=>`<div class="card"><a href="${s.url}"><b>${s.name}</b></a><div>${s.purpose}</div><div class="meta">${s.category} · ${s.source}</div></div>`).join('');
}
q.addEventListener('input',render);cat.addEventListener('change',render);render();
</script></body></html>
"""
out = root / "docs" / "index.html"
out.write_text(html.replace("__DATA__", json.dumps(skills, ensure_ascii=False)), encoding="utf-8")
print(f"{len(skills)} skills -> {out}")
