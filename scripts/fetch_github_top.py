#!/usr/bin/env python3
"""Fetch GitHub Top 5000 repositories by stars (fork:false) via Search API.
Shards by star ranges (Search API exposes only first 1000 per query),
deduplicates, sorts, trims to 5000. Writes data/gh-*.json + data/gh-meta.json
only after full success; on any failure exits non-zero and leaves old data intact.
"""
import json, os, sys, time, urllib.request, urllib.parse, datetime

TARGET = 5000
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATA = os.path.join(ROOT, "data")
BOUNDARIES = [2000000, 40000, 30000, 25000, 20000, 17000, 15000, 14000, 13000, 12500, 12000, 11500, 11000, 10000, 9000]

ZH = {"ai":"人工智能","machine-learning":"机器学习","deep-learning":"深度学习","llm":"大语言模型","chatgpt":"ChatGPT","python":"Python","javascript":"JavaScript","typescript":"TypeScript","react":"React","vue":"Vue","framework":"框架","library":"库","tool":"工具","tools":"工具集","awesome":"精选资源清单","list":"清单","api":"API","database":"数据库","docker":"Docker","kubernetes":"Kubernetes","linux":"Linux","web":"Web","frontend":"前端","backend":"后端","mobile":"移动端","android":"安卓","ios":"iOS","game":"游戏","security":"安全","blockchain":"区块链","crypto":"加密货币","data":"数据","visualization":"可视化","editor":"编辑器","cli":"命令行工具","automation":"自动化","open-source":"开源","self-hosted":"自托管","ui":"界面","css":"CSS","html":"HTML","go":"Go","rust":"Rust","java":"Java","c":"C","cpp":"C++","learning":"学习","tutorial":"教程","education":"教育","interview":"面试","algorithm":"算法","design":"设计","image":"图像","video":"视频","audio":"音频","chat":"聊天","bot":"机器人","agent":"智能体","prompt":"提示词","devops":"DevOps","cloud":"云","network":"网络","compiler":"编译器","operating-system":"操作系统","emulator":"模拟器","proxy":"代理","vpn":"VPN","download":"下载","music":"音乐","note":"笔记","productivity":"效率","terminal":"终端","browser":"浏览器","extension":"扩展","plugin":"插件","template":"模板","boilerplate":"脚手架","starter":"入门模板","cheatsheet":"速查表","roadmap":"学习路线","books":"书籍","free":"免费","resources":"资源"}

def zh_brief(repo):
    words = []
    for t in (repo.get("topics") or [])[:6]:
        if t in ZH and ZH[t] not in words:
            words.append(ZH[t])
    lang = repo.get("language") or ""
    head = "、".join(words[:4])
    if head and lang:
        return f"{lang} 项目 · {head}"
    if head:
        return head
    if lang:
        return f"{lang} 开源项目"
    return "开源项目"

_cache = {}
def search(q, page=1):
    key = (q, page)
    if key in _cache:
        return _cache[key]
    url = "https://api.github.com/search/repositories?" + urllib.parse.urlencode(
        {"q": q, "sort": "stars", "order": "desc", "per_page": 100, "page": page})
    for attempt in range(6):
        req = urllib.request.Request(url, headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "wentool-top5000",
            **({"Authorization": "Bearer " + TOKEN} if TOKEN else {})})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r)
            _cache[key] = d
            time.sleep(2.2)  # stay under Search API rate limit (30/min authed)
            return d
        except Exception as e:
            print(f"retry {attempt} {q} p{page}: {e}", flush=True)
            time.sleep(15 * (attempt + 1))
    raise SystemExit(f"FAILED fetching {q} page {page}; old data untouched")

def collect_range(lo, hi, out):
    """Collect repos with lo <= stars < hi (hi exclusive, except top range)."""
    q = f"stars:{lo}..{hi-1} fork:false"
    total = search(q)["total_count"]
    if total == 0:
        return
    if total > 1000 and hi - lo > 1:
        mid = (lo + hi) // 2
        collect_range(mid, hi, out)
        if len(out) < TARGET + 200:
            collect_range(lo, mid, out)
        return
    pages = min(10, (total + 99) // 100)
    for p in range(1, pages + 1):
        for it in search(q, p)["items"]:
            out[it["full_name"]] = it
    print(f"range {lo}-{hi-1}: total {total}, collected {len(out)}", flush=True)

def main():
    out = {}
    for i in range(len(BOUNDARIES) - 1):
        hi, lo = BOUNDARIES[i], BOUNDARIES[i + 1]
        collect_range(lo, hi, out)
        if len(out) >= TARGET:
            break
    repos = sorted(out.values(), key=lambda r: (-r["stargazers_count"], r["full_name"].lower()))[:TARGET]
    if len(repos) != TARGET:
        raise SystemExit(f"only {len(repos)} repos; old data untouched")
    stars = [r["stargazers_count"] for r in repos]
    assert stars == sorted(stars, reverse=True)
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d")
    rows = []
    for i, r in enumerate(repos, 1):
        rows.append({"r": i, "n": r["full_name"], "s": r["stargazers_count"], "f": r["forks_count"],
                     "l": r.get("language") or "", "d": (r.get("description") or "")[:300],
                     "z": zh_brief(r), "t": (r.get("topics") or [])[:5],
                     "u": r["html_url"], "up": (r.get("pushed_at") or "")[:10]})
    meta = {"updated": today, "total": TARGET, "threshold_stars": stars[-1],
            "wanxing_count": sum(1 for s in stars if s >= 10000),
            "top_stars": stars[0], "shards": 5, "source": "GitHub Search API, fork:false, sort=stars"}
    os.makedirs(DATA, exist_ok=True)
    tmp = []
    for i in range(5):
        path = os.path.join(DATA, f"gh-{i+1}.json.tmp")
        with open(path, "w") as fh:
            json.dump(rows[i*1000:(i+1)*1000], fh, ensure_ascii=False, separators=(",", ":"))
        tmp.append(path)
    mpath = os.path.join(DATA, "gh-meta.json.tmp")
    with open(mpath, "w") as fh:
        json.dump(meta, fh, ensure_ascii=False)
    for p in tmp + [mpath]:  # atomic replace only after everything succeeded
        os.replace(p, p[:-4])
    print(json.dumps(meta, ensure_ascii=False))

if __name__ == "__main__":
    main()
