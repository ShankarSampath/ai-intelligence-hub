"""Collect public feeds into data/items.json. Standard library only."""
import json, os, re, html, urllib.request, datetime as dt, xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

GH = "https://github.com/{}/releases.atom"
SOURCES = [  # name, company, section, url
 ("OpenAI","OpenAI","models","https://openai.com/news/rss.xml"),
 ("Google DeepMind","Google DeepMind","models","https://deepmind.google/blog/rss.xml"),
 ("Hugging Face","Hugging Face","models","https://huggingface.co/blog/feed.xml"),
 ("Microsoft Research","Microsoft","research","https://www.microsoft.com/en-us/research/feed/"),
 ("NVIDIA","NVIDIA","models","https://blogs.nvidia.com/feed/"),
 ("arXiv agents and evals","arXiv","research","https://export.arxiv.org/api/query?search_query=cat:cs.CL+AND+(abs:agent+OR+abs:evaluation)&sortBy=submittedDate&sortOrder=descending&max_results=40"),
 ("arXiv speech","arXiv","voice","https://export.arxiv.org/api/query?search_query=cat:eess.AS&sortBy=submittedDate&sortOrder=descending&max_results=15"),
] + [(r, r.split("/")[0], s, GH.format(r)) for s, repos in {
 "agents":["openai/openai-agents-python","anthropics/claude-code","langchain-ai/langgraph","crewAIInc/crewAI","microsoft/autogen","modelcontextprotocol/python-sdk"],
 "evals":["confident-ai/deepeval","explodinggradients/ragas","promptfoo/promptfoo","Arize-ai/phoenix","UKGovernmentBEIS/inspect_ai"],
 "voice":["livekit/agents","pipecat-ai/pipecat"]}.items() for r in repos]

ROLES = {  # role: keywords
 "agent":["agent","tool call","tool use","mcp","a2a","planning","memory","orchestrat"],
 "eval":["eval","benchmark","judge","hallucinat","faithful","retrieval","rag","red team","trace"],
 "voice":["speech","voice","audio","asr","tts","diariz","turn-taking","transcri"],
}
KEEP_DAYS = 45

def score(text):
    """0-5 keyword relevance per role, with the matched words as the reason."""
    t = text.lower()
    out = {}
    for role, words in ROLES.items():
        hits = [w for w in words if re.search(r"\b" + re.escape(w), t)]
        out[role] = {"score": min(5, len(hits) * 2), "why": ", ".join(hits)}
    return out

def clean(s):
    return " ".join(re.sub(r"<[^>]+>", " ", html.unescape(s or "")).split())[:500]

def iso(s):
    if not s: return None
    try: d = dt.datetime.fromisoformat(s.strip().replace("Z", "+00:00"))
    except ValueError:
        try: d = parsedate_to_datetime(s)
        except (ValueError, TypeError): return None
    return d.replace(tzinfo=d.tzinfo or dt.timezone.utc).astimezone(dt.timezone.utc).isoformat()

def parse(xml, name, company, section):
    out = []
    for e in ET.fromstring(xml).iter():
        if e.tag.split("}")[-1] not in ("item", "entry"): continue
        f, link = {}, ""
        for c in e:
            tag = c.tag.split("}")[-1]
            if tag == "link" and c.get("rel", "alternate") == "alternate": link = c.get("href") or (c.text or "").strip()
            f.setdefault(tag, c.text)
        date = iso(f.get("pubDate") or f.get("published") or f.get("updated"))
        title = clean(f.get("title"))
        if not (date and title and link.startswith("http")): continue
        if "releases.atom" in link or "/releases/" in link: title = f"{name}: {title}"
        summary = clean(f.get("description") or f.get("summary") or f.get("content"))
        out.append({"url": link, "title": title, "summary": summary, "date": date, "source": name,
                    "company": company, "section": section, "roles": score(title + " " + summary)})
    return out

def merge(old, new, now):
    cutoff = (now - dt.timedelta(days=KEEP_DAYS)).isoformat()
    seen, titles, out = set(), set(), []
    for i in sorted(new + old, key=lambda i: i["date"], reverse=True):
        url, title = i["url"].split("?utm")[0].rstrip("/"), re.sub(r"\W+", "", i["title"].lower())
        if i["date"] < cutoff or url in seen or title in titles: continue
        seen.add(url); titles.add(title); out.append(i)
    return out

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ai-intel-hub/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r: return r.read()

def main(path="data/items.json"):
    now = dt.datetime.now(dt.timezone.utc)
    db = json.load(open(path)) if os.path.exists(path) else {"items": [], "status": {}}
    new = []
    for name, company, section, url in SOURCES:
        prev = db["status"].get(name, {})
        try:
            got = parse(fetch(url), name, company, section)
            new += got
            db["status"][name] = {"ok": True, "count": len(got), "last_success": now.isoformat()}
        except Exception as e:  # keep old items and show the failure
            db["status"][name] = {"ok": False, "error": str(e)[:150], "last_success": prev.get("last_success")}
        print(name, db["status"][name])
    db["items"], db["run"] = merge(db["items"], new, now), now.isoformat()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(db, open(path, "w"), indent=1)

if __name__ == "__main__": main()
