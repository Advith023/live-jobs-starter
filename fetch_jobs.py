"""Fetch live jobs from public job boards and write site/jobs.json.

Run it:      python3 fetch_jobs.py
Change it:   edit config.json (your title, companies and places)
Extend it:   add a reader function below and list it in READERS

Uses only Python's standard library, so there is nothing to install.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "config.json"
OUT = ROOT / "site" / "jobs.json"
NOW = datetime.now(timezone.utc)
KEEP_DAYS = 3  # if a board can't be reached, keep its last known jobs for this long
USER_AGENT = "live-jobs-starter (+https://github.com/" + os.environ.get("GITHUB_REPOSITORY", "") + ")"


# ---------- saying clearly what went wrong

class BadConfig(Exception):
    """config.json has a mistake the person can fix."""

    def __init__(self, message, line=1):
        super().__init__(message)
        self.line = line


def flag(level, message, line=1):
    """On GitHub, also show the message at the top of the run, so nobody has to dig through the log."""
    if os.environ.get("GITHUB_ACTIONS") == "true":
        text = message.replace("%", "%25").replace("\r", " ").replace("\n", " ")
        print(f"::{level} file=config.json,line={line}::{text}")


def read_config(text):
    try:
        config = json.loads(text)
    except json.JSONDecodeError as e:
        raise BadConfig(f"config.json has a typing mistake at or just before line {e.lineno}. "
                        "Look for a missing comma or quote mark, or a comma after the last item in a list.", e.lineno) from None
    if not isinstance(config, dict) or not config.get("title"):
        raise BadConfig('config.json needs a "title".')
    companies = config.get("companies")
    if not isinstance(companies, list) or not companies:
        raise BadConfig('config.json needs at least one company in "companies".')
    for n, c in enumerate(companies, 1):
        missing = [k for k in ("name", "system", "board") if not isinstance(c, dict) or not c.get(k)]
        if missing:
            raise BadConfig(f"Company number {n} in config.json is missing: {', '.join(missing)}.")
    return config


# ---------- reading the web

class Unreachable(Exception):
    """We could not get an answer. That is not the same as "there are no jobs"."""


def get_json(url, tries=3):
    reason = "no reply"
    for attempt in range(tries):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=20) as reply:
                return json.loads(reply.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            reason = f"HTTP {e.code}"
            if e.code == 404:
                raise Unreachable("board not found, check its name in config.json") from None
        except (OSError, ValueError) as e:  # timeouts, dropped connections, replies that aren't JSON
            reason = str(e) or type(e).__name__
        if attempt < tries - 1:
            time.sleep(2 * (attempt + 1))
    raise Unreachable(reason)


# ---------- one reader per job system: board name in, list of jobs out

def job(title, location, url, posted=None, remote=False):
    if posted:  # one time zone for all, so newest first really is newest first
        posted = datetime.fromisoformat(posted.replace("Z", "+00:00")).astimezone(timezone.utc).isoformat()
    return {"title": (title or "").strip(), "location": (location or "").strip(), "url": url or "",
            "posted": posted, "remote": bool(remote) or "remote" in (location or "").lower()}


def greenhouse(board):
    data = get_json(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs")
    return [job(j.get("title"), (j.get("location") or {}).get("name"), j.get("absolute_url"), j.get("first_published"))
            for j in data["jobs"]]


def lever(board):
    data = get_json(f"https://api.lever.co/v0/postings/{board}?mode=json")
    jobs = []
    for j in data:
        about = j.get("categories") or {}
        places = about.get("allLocations") or [about.get("location") or ""]
        posted = datetime.fromtimestamp(j["createdAt"] / 1000, timezone.utc).isoformat() if j.get("createdAt") else None
        jobs.append(job(j.get("text"), " / ".join(p for p in places if p), j.get("hostedUrl"), posted, j.get("workplaceType") == "remote"))
    return jobs


READERS = {"greenhouse": greenhouse, "lever": lever}


# ---------- choosing what to show

def place_matches(location, wanted, remote=False):
    """True if any part of the location is one of the wanted places. "Remote" matches any remote job.

    Whole parts are compared, not bits of text: searching for "Wales" inside
    "Sydney, New South Wales" would wrongly say yes."""
    if not wanted:
        return True
    parts = {p.strip().lower() for p in re.split(r"[,;/|•()]| - | or ", location or "")}
    if remote:
        parts.add("remote")
    return any(w.strip().lower() in parts for w in wanted)


def usable(j):
    return bool(j["title"]) and j["url"].startswith(("https://", "http://"))


def last_known(company, previous):
    """Jobs from the last update for a company we couldn't reach, unless they are too old."""
    kept = []
    for old in previous.get("jobs", []):
        seen = old.get("last_seen") or previous.get("updated")
        if old.get("company") == company and seen and NOW - datetime.fromisoformat(seen) <= timedelta(days=KEEP_DAYS):
            kept.append({**old, "last_seen": seen})
    return kept


# ---------- putting it together

def load_previous():
    """The jobs published last time: from the live site if we know its address, else the local file."""
    address = os.environ.get("SITE_URL", "").rstrip("/")
    try:
        return get_json(address + "/jobs.json", tries=1) if address else json.loads(OUT.read_text())
    except (Unreachable, OSError, ValueError):
        return {}


def build(config, previous):
    jobs, problems = [], []
    for c in config["companies"]:
        name = c["name"]
        try:
            if c["system"] not in READERS:
                raise Unreachable(f'unknown system "{c["system"]}", choose from {", ".join(READERS)}')
            try:
                found = READERS[c["system"]](c["board"])
            except (KeyError, TypeError, ValueError, AttributeError) as e:
                raise Unreachable(f"unexpected reply ({type(e).__name__})") from None
            places = config.get("only_locations")
            live = [{"company": name, **j} for j in found if usable(j) and place_matches(j["location"], places, j["remote"])]
            print(f"{name}: {len(live)} jobs")
        except Unreachable as e:
            live = last_known(name, previous)
            problems.append({"company": name, "reason": str(e), "kept": len(live)})
            print(f"{name}: couldn't be read ({e}). Kept {len(live)} jobs from last time")
            flag("warning", f"{name} couldn't be read: {e}. Showing {len(live)} of its jobs from last time.")
        jobs += live
    unique = list({j["url"]: j for j in jobs}.values())
    unique.sort(key=lambda j: j.get("posted") or "", reverse=True)
    return {"title": config["title"], "tagline": config.get("tagline", ""), "colour": config.get("colour", ""),
            "updated": NOW.isoformat(), "problems": problems, "jobs": unique}


def main():
    try:
        config = read_config(CONFIG.read_text(encoding="utf-8"))
    except BadConfig as e:
        print(f"{e}\nThe site is left as it was.")
        flag("error", str(e), e.line)
        return 1
    result = build(config, load_previous())
    if not result["jobs"] and result["problems"]:
        print("Nothing could be read, so the site is left as it was.")
        flag("error", "None of your companies could be read, so the site is left as it was. Check the names in config.json.")
        return 1
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1))
    print(f"Done: {len(result['jobs'])} jobs written to {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
