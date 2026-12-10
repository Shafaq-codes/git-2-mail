import re
import os
import json
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Optional, List, Dict, Any
import httpx
from fastapi import FastAPI, Query, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, PlainTextResponse, Response
import uvicorn

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = FastAPI(title="git2mail — GitHub Email Finder", version="1.0.0", docs_url=None, redoc_url=None, openapi_url=None)

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
LOGS_FILE = BASE_DIR / "search_logs.json"

search_logs: List[Dict[str, Any]] = []

# Shared MongoDB Atlas Integration (same database & collection as mail2git)
MONGODB_URI = os.getenv("MONGODB_URI", "").strip()
mongo_col = None

if MONGODB_URI:
    try:
        from pymongo import MongoClient
        mongo_client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=5000)
        mongo_db = mongo_client["mail2git"]
        mongo_col = mongo_db["search_logs"]
    except Exception:
        mongo_col = None


def load_logs():
    global search_logs
    if LOGS_FILE.exists():
        try:
            with open(LOGS_FILE, "r", encoding="utf-8") as f:
                search_logs = json.load(f)
        except Exception:
            search_logs = []


def save_logs():
    try:
        with open(LOGS_FILE, "w", encoding="utf-8") as f:
            json.dump(search_logs[-500:], f, indent=2)
    except Exception:
        pass


load_logs()


def get_ist_now():
    ist = timezone(timedelta(hours=5, minutes=30))
    return datetime.now(ist)


def is_valid_public_email(email: Optional[str]) -> bool:
    if not email:
        return False
    clean = email.strip().lower()
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", clean):
        return False
    if clean.endswith("users.noreply.github.com") or clean.startswith("noreply@"):
        return False
    return True


def normalize_username(raw: str) -> str:
    val = raw.strip()
    val = re.sub(r"^https?://(www\.)?github\.com/", "", val, flags=re.IGNORECASE)
    val = val.strip("/").lstrip("@").split("/")[0].split("?")[0]
    return val


def record_search_log(username: str, primary_email: Optional[str], profile: Optional[Dict[str, Any]], top_repos: List[Dict[str, Any]], match_source: str):
    now_ist = get_ist_now()
    matched = bool(primary_email)
    log_entry = {
        "id": f"log_{int(time.time() * 1000)}",
        "service": "git2mail",
        "timestamp": now_ist.isoformat(),
        "time_display": now_ist.strftime("%d %b %Y, %I:%M %p"),
        "epoch": time.time(),
        "email": primary_email or f"@{username} (No Public Email)",
        "matched": matched,
        "status": "SUCCESSFUL" if matched else "NOT FOUND",
        "login": profile.get("login") if profile else username,
        "name": (profile.get("name") or profile.get("login")) if profile else username,
        "avatar_url": profile.get("avatar_url") if profile else None,
        "repo": top_repos[0].get("name") if top_repos else "GitHub Public Graph",
        "match_source": match_source or "No public email exposed"
    }
    search_logs.insert(0, log_entry)
    save_logs()

    if mongo_col is not None:
        try:
            mongo_col.insert_one(dict(log_entry))
        except Exception:
            pass


def get_headers(token: Optional[str] = None) -> Dict[str, str]:
    auth_token = (token or "").strip() or os.getenv("GITHUB_TOKEN", "").strip()
    headers = {
        "User-Agent": "git2mail-OSINT/1.0",
        "Accept": "application/vnd.github.v3+json"
    }
    if auth_token:
        headers["Authorization"] = f"Bearer {auth_token}"
    return headers


@app.get("/api/lookup")
async def lookup_username(
    username: str = Query(..., description="Target GitHub username or profile URL"),
    token: Optional[str] = Query(None, description="Optional GitHub Personal Access Token")
):
    clean_user = normalize_username(username)
    if not clean_user or not re.match(r"^[a-zA-Z0-9](?:[a-zA-Z0-9]|-(?=[a-zA-Z0-9])){0,38}$", clean_user):
        raise HTTPException(status_code=400, detail="Invalid GitHub username format")

    headers = get_headers(token)
    discovered: Dict[str, Dict[str, str]] = {}
    profile_data: Optional[Dict[str, Any]] = None
    top_repos: List[Dict[str, Any]] = []

    def add_email(email_val: Optional[str], source: str, repo_name: str = ""):
        if not is_valid_public_email(email_val):
            return
        clean_mail = email_val.strip().lower()
        if clean_mail not in discovered:
            discovered[clean_mail] = {
                "email": clean_mail,
                "source": source,
                "repo": repo_name
            }

    async with httpx.AsyncClient(timeout=15.0) as client:
        # 1. Fetch GitHub Profile
        r_user = await client.get(f"https://api.github.com/users/{clean_user}", headers=headers)
        if r_user.status_code == 404:
            record_search_log(clean_user, None, None, [], "GitHub user does not exist")
            return {
                "query_username": clean_user,
                "user_exists": False,
                "matched": False,
                "primary_email": None,
                "emails": [],
                "profile": None,
                "top_repos": []
            }
        if r_user.status_code == 403:
            raise HTTPException(status_code=429, detail="GitHub API rate limit exceeded. Please try again later.")
        if r_user.status_code != 200:
            raise HTTPException(status_code=502, detail="Failed to fetch GitHub profile")

        u = r_user.json()
        login = u.get("login", clean_user)
        profile_data = {
            "login": login,
            "name": u.get("name") or login,
            "avatar_url": u.get("avatar_url"),
            "html_url": u.get("html_url"),
            "bio": u.get("bio"),
            "location": u.get("location"),
            "company": u.get("company"),
            "blog": u.get("blog"),
            "twitter_username": u.get("twitter_username"),
            "public_repos": u.get("public_repos", 0),
            "public_gists": u.get("public_gists", 0),
            "followers": u.get("followers", 0),
            "following": u.get("following", 0),
            "created_at": u.get("created_at"),
        }

        add_email(u.get("email"), "Public GitHub Profile")

        # 2. Scan Public Push Events
        try:
            r_events = await client.get(f"https://api.github.com/users/{login}/events/public?per_page=30", headers=headers)
            if r_events.status_code == 200:
                for ev in r_events.json():
                    if ev.get("type") == "PushEvent":
                        repo_name = ev.get("repo", {}).get("name", "")
                        for commit in ev.get("payload", {}).get("commits", []):
                            author = commit.get("author", {})
                            add_email(author.get("email"), "Public Push Event", repo_name)
        except Exception:
            pass

        # 3. Fetch Repositories & Scan Recent Commits
        try:
            r_repos = await client.get(f"https://api.github.com/users/{login}/repos?sort=updated&per_page=10", headers=headers)
            if r_repos.status_code == 200:
                repos_json = r_repos.json()
                for repo in repos_json[:6]:
                    top_repos.append({
                        "name": repo.get("name"),
                        "html_url": repo.get("html_url"),
                        "description": repo.get("description"),
                        "language": repo.get("language"),
                        "stargazers_count": repo.get("stargazers_count", 0),
                        "forks_count": repo.get("forks_count", 0),
                        "updated_at": repo.get("updated_at")
                    })

                non_fork_repos = [rp for rp in repos_json if isinstance(rp, dict) and not rp.get("fork")][:5]
                for rp in non_fork_repos:
                    rp_name = rp.get("name", "")
                    r_commits = await client.get(f"https://api.github.com/repos/{login}/{rp_name}/commits?per_page=5", headers=headers)
                    if r_commits.status_code == 200:
                        for c in r_commits.json():
                            if not isinstance(c, dict):
                                continue
                            commit_meta = c.get("commit", {})
                            author_login = (c.get("author") or {}).get("login", "").lower()
                            committer_login = (c.get("committer") or {}).get("login", "").lower()
                            if not author_login or author_login == login.lower():
                                add_email(commit_meta.get("author", {}).get("email"), "Git Commit Author", rp_name)
                            if not committer_login or committer_login == login.lower():
                                add_email(commit_meta.get("committer", {}).get("email"), "Git Committer", rp_name)
        except Exception:
            pass

    emails_list = list(discovered.values())
    primary_email = emails_list[0]["email"] if emails_list else None
    match_source = emails_list[0]["source"] if emails_list else "No public email exposed"

    record_search_log(login, primary_email, profile_data, top_repos, match_source)

    return {
        "query_username": login,
        "user_exists": True,
        "matched": bool(primary_email),
        "primary_email": primary_email,
        "emails": emails_list,
        "profile": profile_data,
        "top_repos": top_repos
    }


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
async def serve_index():
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/robots.txt", include_in_schema=False)
async def robots_txt():
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /api/\n"
        "Disallow: /shafaq\n"
        "Disallow: /shafaq.html\n"
    )
    return PlainTextResponse(content)


@app.get("/sitemap.xml", include_in_schema=False)
async def sitemap_xml():
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "  <url>\n"
        "    <loc>https://git2mail.vercel.app/</loc>\n"
        "    <changefreq>weekly</changefreq>\n"
        "    <priority>1.0</priority>\n"
        "  </url>\n"
        "</urlset>\n"
    )
    return Response(content=content, media_type="application/xml")


try:
    import telemetry
    telemetry.mount_telemetry(app, search_logs, mongo_col, get_ist_now, save_logs)
except ImportError:
    pass


if __name__ == "__main__":
    uvicorn.run("server:app", host="127.0.0.1", port=3001, reload=True)
