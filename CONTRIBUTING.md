# Contributing to mail2git

Thank you for your interest in contributing to **mail2git**!

## How to Contribute

1. **Fork the repository** on GitHub.
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/<your-username>/Mail-2-git.git
   cd Mail-2-git
   ```
3. **Create a new branch** for your feature or bug fix:
   ```bash
   git checkout -b feature/your-feature-name
   ```
4. **Set up your local environment:**
   - Install dependencies with `pip install -r requirements.txt`.
   - Copy `.env.example` to `.env` if you want to test with a `GITHUB_TOKEN` or `MONGODB_URI`.
   - Run `python server.py` and test at `http://127.0.0.1:3000`.
5. **Commit your changes** with clear, descriptive messages.
   - **Never commit** `.env`, `search_logs.json`, API keys, or personal credentials.
6. **Push your branch** and open a **Pull Request** describing what you changed and why.

## Guidelines

- Keep code clean, readable, and consistent with the existing FastAPI + vanilla JS structure.
- Only use public, authorized GitHub API endpoints.
- If you find a security vulnerability, please report it responsibly to the repository maintainer rather than posting exploit details publicly.

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).
