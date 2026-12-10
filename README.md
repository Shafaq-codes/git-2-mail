# git2mail — Automated GitHub Email Finder 🐙

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Deployed on Vercel](https://img.shields.io/badge/Deployed%20on-Vercel-000000?logo=vercel&logoColor=white)](https://git2mail.vercel.app)

**git2mail** is an open-source OSINT tool that discovers and verifies public email addresses from a target GitHub username or profile URL using GitHub profile metadata, public push events, and Git commit signatures.

- **Live Demo:** [https://git2mail.vercel.app](https://git2mail.vercel.app)

---

## ✨ Features

- **Multi-Source Email Discovery:** Checks public GitHub profile email, recent public `PushEvent` commits, and non-fork repository commit author/committer metadata.
- **Noreply Filtering:** Automatically filters out `*@users.noreply.github.com` addresses to surface real public emails.
- **Profile & Repo Enrichment:** Displays avatar, bio, stats, and top public repositories with one-click email/username copy.
- **Shared Analytics Support:** Optional MongoDB Atlas (`MONGODB_URI`) integration with local JSON fallback (`search_logs.json`).

---

## 🛠️ Tech Stack

- **Backend:** Python, FastAPI, Uvicorn, HTTPX
- **Frontend:** Vanilla HTML5, CSS3, JavaScript
- **Database (Optional):** MongoDB Atlas (`pymongo`, `dnspython`)
- **Deployment:** Vercel (`@vercel/python` & `@vercel/static`)

---

## 🚀 Local Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment variables (optional):**
   Copy `.env.example` to `.env` and fill in `GITHUB_TOKEN` and/or `MONGODB_URI`.

3. **Run the server:**
   ```bash
   python server.py
   ```

4. Open **`http://127.0.0.1:3001`** in your browser.

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
