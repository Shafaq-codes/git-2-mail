document.addEventListener("DOMContentLoaded", () => {
  const switchBtn = document.getElementById("switch-site-btn");
  if (switchBtn) {
    const isLocal = ["localhost", "127.0.0.1"].includes(window.location.hostname);
    switchBtn.href = isLocal ? "http://127.0.0.1:3000" : "https://mail2git.vercel.app";
  }

  const searchForm = document.getElementById("search-form");
  const usernameInput = document.getElementById("username-input");
  const searchBtn = document.getElementById("search-btn");
  const btnText = searchBtn.querySelector(".btn-text");
  const btnIcon = searchBtn.querySelector(".btn-icon");
  const btnSpinner = document.getElementById("btn-spinner");

  const resultsSection = document.getElementById("results-section");
  const notFoundSection = document.getElementById("not-found-section");
  const notFoundTitle = document.getElementById("not-found-title");
  const notFoundDesc = document.getElementById("not-found-desc");

  searchForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const username = usernameInput.value.trim();
    if (!username) return;

    setLoading(true);
    resultsSection.classList.add("hidden");
    notFoundSection.classList.add("hidden");

    try {
      const response = await fetch(`/api/lookup?username=${encodeURIComponent(username)}`);
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || "Lookup request failed");
      }

      const data = await response.json();

      if (!data.user_exists) {
        notFoundTitle.textContent = "GitHub User Not Found";
        notFoundDesc.textContent = `No GitHub account exists with the username "@${data.query_username}".`;
        notFoundSection.classList.remove("hidden");
        requestAnimationFrame(() => {
          notFoundSection.scrollIntoView({ behavior: "smooth", block: "start" });
        });
      } else {
        renderResults(data);
      }
    } catch (err) {
      console.error(err);
      showToast(`Error: ${err.message}`);
    } finally {
      setLoading(false);
    }
  });

  function setLoading(loading) {
    searchBtn.disabled = loading;
    if (loading) {
      btnText.textContent = "Tracing...";
      btnIcon.classList.add("hidden");
      btnSpinner.classList.remove("hidden");
    } else {
      btnText.textContent = "Find Email";
      btnIcon.classList.remove("hidden");
      btnSpinner.classList.add("hidden");
    }
  }

  function renderResults(data) {
    const emailsListEl = document.getElementById("emails-list");
    const emailsBadge = document.getElementById("emails-count-badge");
    const emails = data.emails || [];

    emailsBadge.textContent = `${emails.length} Found`;
    if (emails.length > 0) {
      emailsListEl.innerHTML = emails.map((item) => `
        <div class="email-item">
          <div class="email-item-main">
            <span class="email-address">${item.email}</span>
            <span class="email-source-badge">${item.source}${item.repo ? ` · ${item.repo}` : ""}</span>
          </div>
          <button type="button" class="email-copy-btn" data-email="${item.email}" title="Copy Email">
            Copy
          </button>
        </div>
      `).join("");

      emailsListEl.querySelectorAll(".email-copy-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          navigator.clipboard.writeText(btn.dataset.email).then(() => {
            showToast(`Copied ${btn.dataset.email}`);
          });
        });
      });
    } else {
      emailsListEl.innerHTML = `
        <div class="email-empty-msg">
          No public email exposed in profile, push events, or recent commits (uses private/noreply email).
        </div>
      `;
    }

    const p = data.profile;
    if (p) {
      document.getElementById("profile-avatar").src = p.avatar_url || "https://github.com/ghost.png";
      document.getElementById("profile-name").textContent = p.name || p.login;
      document.getElementById("profile-handle").textContent = `@${p.login}`;
      document.getElementById("profile-link-btn").href = p.html_url;
      document.getElementById("profile-bio").textContent = p.bio || "No bio provided.";

      const copyBtn = document.getElementById("copy-handle-btn");
      copyBtn.onclick = () => {
        navigator.clipboard.writeText(p.login).then(() => {
          showToast(`Copied @${p.login}`);
        });
      };

      const metaLoc = document.getElementById("meta-location");
      if (p.location) {
        metaLoc.querySelector(".meta-text").textContent = p.location;
        metaLoc.classList.remove("hidden");
      } else {
        metaLoc.classList.add("hidden");
      }

      const metaComp = document.getElementById("meta-company");
      if (p.company) {
        metaComp.querySelector(".meta-text").textContent = p.company;
        metaComp.classList.remove("hidden");
      } else {
        metaComp.classList.add("hidden");
      }

      const metaCreated = document.getElementById("meta-created");
      if (p.created_at) {
        const dt = new Date(p.created_at);
        metaCreated.querySelector(".meta-text").textContent = `Joined ${dt.toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric" })}`;
        metaCreated.classList.remove("hidden");
      } else {
        metaCreated.classList.add("hidden");
      }

      document.getElementById("stat-repos").textContent = p.public_repos ?? 0;
      document.getElementById("stat-followers").textContent = p.followers ?? 0;
      document.getElementById("stat-following").textContent = p.following ?? 0;
      document.getElementById("stat-gists").textContent = p.public_gists ?? 0;
    }

    const reposSection = document.getElementById("repos-section");
    const reposGrid = document.getElementById("repos-grid");
    const reposBadge = document.getElementById("repos-count-badge");
    const repos = data.top_repos || [];

    if (repos.length > 0) {
      reposSection.classList.remove("hidden");
      reposBadge.textContent = `${repos.length} Repositories`;
      reposGrid.innerHTML = repos.map((r) => `
        <div class="repo-card">
          <div class="repo-top">
            <a href="${r.html_url}" target="_blank" rel="noopener noreferrer" class="repo-name">
              ${r.name}
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="12" height="12"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"></path><polyline points="15 3 21 3 21 9"></polyline><line x1="10" y1="14" x2="21" y2="3"></line></svg>
            </a>
          </div>
          <p class="repo-desc">${r.description || "No description provided."}</p>
          <div class="repo-meta">
            ${r.language ? `<span class="repo-lang"><span class="lang-dot"></span>${r.language}</span>` : "<span></span>"}
          </div>
        </div>
      `).join("");
    } else {
      reposSection.classList.add("hidden");
    }

    resultsSection.classList.remove("hidden");
    requestAnimationFrame(() => {
      resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  function showToast(message) {
    const toast = document.getElementById("toast");
    if (toast) {
      toast.textContent = message;
      toast.classList.remove("hidden");
      setTimeout(() => {
        toast.classList.add("hidden");
      }, 3200);
    }
  }
});
