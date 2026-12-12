<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/riso-hero-dark.svg" />
    <img src="./assets/riso-hero-light.svg" alt="Raj Jasani — First-year CSE AI & ML student building full-stack and AI systems" width="100%" />
  </picture>
</p>

<h1 align="center">Raj Jasani</h1>

<p align="center">
  First-year CSE (AI &amp; ML) student at Mirai School of Technology, building full-stack web apps and backend services toward SDE roles.
</p>

<p align="center">
  <a href="https://www.linkedin.com/in/raj-jasani-22546a406"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/links/riso-linkedin-dark.svg" /><img src="./assets/links/riso-linkedin-light.svg" alt="LinkedIn" height="32" /></picture></a>
  &nbsp;
  <a href="mailto:raj.jasani2008@gmail.com"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/links/riso-email-dark.svg" /><img src="./assets/links/riso-email-light.svg" alt="Email Raj Jasani" height="32" /></picture></a>
  &nbsp;
  <a href="https://github.com/RajJasani"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/links/riso-github-dark.svg" /><img src="./assets/links/riso-github-light.svg" alt="GitHub @RajJasani" height="32" /></picture></a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/riso-divider-dark.svg" />
    <img src="./assets/riso-divider-light.svg" alt="Section divider" width="100%" />
  </picture>
</p>

## 📐 At a glance

| Field | Details |
| :--- | :--- |
| **Location** | India |
| **Studying** | 1st-year B.Tech CSE (AI &amp; ML) — Mirai School of Technology |
| **Building** | `ZeroPlate_ai`, `RepoQuest`, and `Jasani.dev` |
| **Learning** | Data structures in C++/Python, PostgreSQL indexing, API design |
| **Open to** | SDE Internships (Backend &amp; Full-Stack) |

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/riso-divider-dark.svg" />
    <img src="./assets/riso-divider-light.svg" alt="Section divider" width="100%" />
  </picture>
</p>

## 🗂️ Featured Projects

<table>
  <tr>
    <td>
      <h3>ZeroPlate_ai</h3>
      <p>Forecasts institutional kitchen meal demand and routes verified surplus food to nearby NGOs before spoilage.</p>
      <p>
        <img src="https://img.shields.io/badge/Next.js-3B5BFF?style=flat-square&logo=nextdotjs&logoColor=F4EEE1" alt="Next.js" />
        <img src="https://img.shields.io/badge/TypeScript-3B5BFF?style=flat-square&logo=typescript&logoColor=F4EEE1" alt="TypeScript" />
        <img src="https://img.shields.io/badge/FastAPI-10B981?style=flat-square&logo=fastapi&logoColor=18181B" alt="FastAPI" />
        <img src="https://img.shields.io/badge/Python-10B981?style=flat-square&logo=python&logoColor=18181B" alt="Python" />
        <img src="https://img.shields.io/badge/MongoDB-18181B?style=flat-square&logo=mongodb&logoColor=F4EEE1" alt="MongoDB" />
      </p>
      <p>
        <a href="https://github.com/RajJasani/ZeroPlate_ai"><img src="https://img.shields.io/badge/Repo-ZeroPlate__ai-FF5A36?style=for-the-badge&logo=github&logoColor=F4EEE1" alt="ZeroPlate_ai Repository" /></a>
      </p>
    </td>
  </tr>
</table>

<details>
<summary>Deep dive — ZeroPlate_ai (Problem, architecture, and takeaways)</summary>

- **Problem:** Institutional kitchens overcook because prep numbers are static, while nearby shelters lack real-time visibility into safe surplus food before pickup windows expire.
- **My approach:** Split the system into a Next.js App Router core for role-based portals (kitchen, NGO, fleet, admin) and a separate Python FastAPI service (`forecast_service`) so time-series prep forecasting stays isolated from web request handling.
- **What I built:** End-to-end Next.js TypeScript frontend and MongoDB data workflows paired with a FastAPI demand-forecasting API (`forecast_service/main.py`) using `pandas` and `numpy`, plus Leaflet maps and Recharts analytics.
- **Challenges:** Keeping FEFO (First-Expired, First-Out) inventory state and safety checks consistent across multiple user roles without race conditions during claim windows.
- **What I learned:** Separating compute-heavy Python forecasting from the TypeScript web layer keeps schemas explicit (`Pydantic` models) and deployments simpler to debug.
- **Preview:** Screenshot slot prepared at `./assets/screenshots/zeroplate.png`.

</details>

<br />

<table>
  <tr>
    <td>
      <h3>Jasani.dev</h3>
      <p>Risograph-inspired personal site built as an interactive engineering training log with scroll-driven motion.</p>
      <p>
        <img src="https://img.shields.io/badge/React-3B5BFF?style=flat-square&logo=react&logoColor=F4EEE1" alt="React" />
        <img src="https://img.shields.io/badge/TypeScript-3B5BFF?style=flat-square&logo=typescript&logoColor=F4EEE1" alt="TypeScript" />
        <img src="https://img.shields.io/badge/Vite-F59E0B?style=flat-square&logo=vite&logoColor=18181B" alt="Vite" />
        <img src="https://img.shields.io/badge/Tailwind_CSS-10B981?style=flat-square&logo=tailwindcss&logoColor=18181B" alt="Tailwind CSS" />
        <img src="https://img.shields.io/badge/GSAP-18181B?style=flat-square&logo=greensock&logoColor=F4EEE1" alt="GSAP" />
      </p>
      <p>
        <a href="https://github.com/RajJasani/Jasani.dev"><img src="https://img.shields.io/badge/Repo-Jasani.dev-FF5A36?style=for-the-badge&logo=github&logoColor=F4EEE1" alt="Jasani.dev Repository" /></a>
        &nbsp;
        <a href="https://jasani-dev.vercel.app"><img src="https://img.shields.io/badge/Live_Preview-Vercel-3B5BFF?style=for-the-badge&logo=vercel&logoColor=F4EEE1" alt="Jasani.dev Live Preview" /></a>
      </p>
    </td>
  </tr>
</table>

<details>
<summary>Deep dive — Jasani.dev (Problem, approach, and takeaways)</summary>

- **Problem:** Most student portfolio templates look identical; I wanted a site structured around print-workshop craft where layout, typography, and motion feel deliberate.
- **My approach:** Built an early prototype around tactile print tokens (warm paper canvas, carbon ink, registration marks) and chunked GSAP scroll animations synced to Lenis smooth scrolling.
- **What I built:** React + TypeScript frontend bundled with Vite (Rollup vendor splitting), Tailwind CSS utility tokens, and scroll-triggered section choreography deployed on Vercel.
- **Challenges:** Keeping 60 fps scroll motion smooth on smaller screens while preventing GSAP triggers from locking layout shifts, plus iterating on content before calling it a finished professional portfolio.
- **What I learned:** Treating animations inside `gsap.context()` with `matchMedia` keeps cleanup predictable and stops resize bugs early.
- **Preview:** Screenshot slot prepared at `./assets/screenshots/jasani-dev.png`.

</details>

<br />

<table>
  <tr>
    <td>
      <h3>RepoQuest</h3>
      <p>Developer workflow tool that triages open-source issues, maps unfamiliar codebases, and guides first-time contributors.</p>
      <p>
        <img src="https://img.shields.io/badge/Python-10B981?style=flat-square&logo=python&logoColor=18181B" alt="Python" />
        <img src="https://img.shields.io/badge/Next.js-3B5BFF?style=flat-square&logo=nextdotjs&logoColor=F4EEE1" alt="Next.js" />
        <img src="https://img.shields.io/badge/TypeScript-3B5BFF?style=flat-square&logo=typescript&logoColor=F4EEE1" alt="TypeScript" />
        <img src="https://img.shields.io/badge/PostgreSQL_+_pgvector-F59E0B?style=flat-square&logo=postgresql&logoColor=18181B" alt="PostgreSQL and pgvector" />
        <img src="https://img.shields.io/badge/Docker-18181B?style=flat-square&logo=docker&logoColor=F4EEE1" alt="Docker" />
      </p>
      <p>
        <a href="https://github.com/RajJasani/RepoQuest"><img src="https://img.shields.io/badge/Repo-RepoQuest-FF5A36?style=for-the-badge&logo=github&logoColor=F4EEE1" alt="RepoQuest Repository" /></a>
      </p>
    </td>
  </tr>
</table>

<details>
<summary>Deep dive — RepoQuest (Problem, architecture, and takeaways)</summary>

- **Problem:** New contributors spend hours hunting through issues and folder trees just to understand where a bug lives and how modules connect.
- **My approach:** Organized as a two-app monorepo (`apps/api` in Python and `apps/web` in Next.js) backed by PostgreSQL with `pgvector` via Docker Compose for local reproducibility.
- **What I built:** Python backend API with Alembic migrations and pytest suites, a Next.js + TanStack Query + React Flow UI for exploring repository graphs, and containerized Postgres/API setup.
- **Challenges:** Coordinating schema migrations, vector storage healthchecks, and workspace volume mounts across containers so fresh setups boot cleanly.
- **What I learned:** Writing architecture decision records (`docs/DECISIONS.md`) and health-checked Docker Compose services saves hours when debugging multi-service state.
- **Preview:** Screenshot slot prepared at `./assets/screenshots/repoquest.png`.

</details>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/riso-divider-dark.svg" />
    <img src="./assets/riso-divider-light.svg" alt="Section divider" width="100%" />
  </picture>
</p>

## ⚙️ Tech Stack

Everything below is backed by code I have written and can walk through in an interview.

<details>
<summary>Languages — Python, TypeScript, JavaScript, C++, HTML5, CSS3</summary>

<p>
  <img src="https://img.shields.io/badge/Python-10B981?style=for-the-badge&logo=python&logoColor=18181B" alt="Python" />
  <img src="https://img.shields.io/badge/TypeScript-3B5BFF?style=for-the-badge&logo=typescript&logoColor=F4EEE1" alt="TypeScript" />
  <img src="https://img.shields.io/badge/JavaScript-F59E0B?style=for-the-badge&logo=javascript&logoColor=18181B" alt="JavaScript" />
  <img src="https://img.shields.io/badge/C++-18181B?style=for-the-badge&logo=cplusplus&logoColor=F4EEE1" alt="C++" />
  <img src="https://img.shields.io/badge/HTML5-FF5A36?style=for-the-badge&logo=html5&logoColor=F4EEE1" alt="HTML5" />
  <img src="https://img.shields.io/badge/CSS3-3B5BFF?style=for-the-badge&logo=css3&logoColor=F4EEE1" alt="CSS3" />
</p>

</details>

<details>
<summary>Frontend — React, Next.js, Tailwind CSS, Vite</summary>

<p>
  <img src="https://img.shields.io/badge/React-3B5BFF?style=for-the-badge&logo=react&logoColor=F4EEE1" alt="React" />
  <img src="https://img.shields.io/badge/Next.js-18181B?style=for-the-badge&logo=nextdotjs&logoColor=F4EEE1" alt="Next.js" />
  <img src="https://img.shields.io/badge/Tailwind_CSS-10B981?style=for-the-badge&logo=tailwindcss&logoColor=18181B" alt="Tailwind CSS" />
  <img src="https://img.shields.io/badge/Vite-F59E0B?style=for-the-badge&logo=vite&logoColor=18181B" alt="Vite" />
</p>

</details>

<details>
<summary>Backend &amp; Data — FastAPI, Node.js, PostgreSQL, pgvector, MongoDB</summary>

<p>
  <img src="https://img.shields.io/badge/FastAPI-10B981?style=for-the-badge&logo=fastapi&logoColor=18181B" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Node.js-18181B?style=for-the-badge&logo=nodedotjs&logoColor=F4EEE1" alt="Node.js" />
  <img src="https://img.shields.io/badge/PostgreSQL-3B5BFF?style=for-the-badge&logo=postgresql&logoColor=F4EEE1" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/MongoDB-10B981?style=for-the-badge&logo=mongodb&logoColor=18181B" alt="MongoDB" />
</p>

</details>

<details>
<summary>Tools — Git, GitHub Actions, Docker, Linux</summary>

<p>
  <img src="https://img.shields.io/badge/Git-FF5A36?style=for-the-badge&logo=git&logoColor=F4EEE1" alt="Git" />
  <img src="https://img.shields.io/badge/GitHub_Actions-3B5BFF?style=for-the-badge&logo=githubactions&logoColor=F4EEE1" alt="GitHub Actions" />
  <img src="https://img.shields.io/badge/Docker-18181B?style=for-the-badge&logo=docker&logoColor=F4EEE1" alt="Docker" />
  <img src="https://img.shields.io/badge/Linux-F59E0B?style=for-the-badge&logo=linux&logoColor=18181B" alt="Linux" />
</p>

</details>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/riso-divider-dark.svg" />
    <img src="./assets/riso-divider-light.svg" alt="Section divider" width="100%" />
  </picture>
</p>

## 🏁 Hackathons and Builds

<details>
<summary>Event log — Hacktoberfest &amp; Yugaantar (Scaler School of Technology)</summary>

| When | Event | What I shipped |
| :--- | :--- | :--- |
| **Oct 2026** | **Hacktoberfest** | Shipped weekly open-source builds including [`ghostshell-ai`](https://github.com/RajJasani/ghostshell-ai) and [`sloth-tidy-ai`](https://github.com/RajJasani/sloth-tidy-ai). |
| **2026** | **Yugaantar — Scaler School of Technology** | Participated in the hackathon sprint, shipping under tight build and demo deadlines. |

</details>

## 🧭 Currently Learning / Next Goals

<details>
<summary>What I am studying in my first year</summary>

- <kbd>In Progress</kbd> **Data Structures &amp; Algorithms** — solving core array, graph, and tree problems in C++ and Python for SDE interviews.
- <kbd>In Progress</kbd> **Backend &amp; Database Internals** — schema migrations, SQL indexing, and clean API boundaries in FastAPI + PostgreSQL.
- <kbd>Next Up</kbd> **Applied ML Foundations** — pairing math fundamentals from my CSE (AI &amp; ML) coursework with lightweight production inference.
- <kbd>Next Up</kbd> **Dedicated Portfolio Site** — turning `Jasani.dev` into a complete, interview-ready portfolio with live project writeups.

</details>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/riso-divider-dark.svg" />
    <img src="./assets/riso-divider-light.svg" alt="Section divider" width="100%" />
  </picture>
</p>

## 📊 Activity &amp; 2026 Recap

Stats, monthly recap numbers, and the contribution snake below are generated inside this repository by GitHub Actions — no external stats cards that rate-limit or drop offline.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/riso-recap-dark.svg" />
    <img src="./assets/riso-recap-light.svg" alt="2026 Year in Review for RajJasani: 389 contributions across 37 active days, peak month September (155), peak single day 64 commits, 18 public repos" width="100%" />
  </picture>
</p>

<details>
<summary>2026 Recap — numbers, monthly output &amp; sprint highlights</summary>

| Metric | 2026 Total |
| :--- | :--- |
| **Total Contributions** | `389` across `37` active days (`10.5` avg per active day) |
| **Best Month** | **September 2026** — `155` contributions |
| **Peak Single Day** | **November 1, 2026** — `64` contributions |
| **Top Coding Sprints** | `110` commits in `4` days (`Sep 23–26`) · `98` commits in `3` days (`Oct 30–Nov 1`) |
| **Busiest Weekday** | **Saturday** (`125`), followed by **Thursday** (`90`) and **Sunday** (`73`) |
| **Monthly Breakdown** | `Jul: 1` · `Sep: 155` · `Oct: 79` · `Nov: 121` · `Dec: 33` |
| **Public Repositories** | `18` repositories (`72.5%` TypeScript · `21.4%` Python · `2.8%` JavaScript · `2.1%` HTML) |

</details>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/github-contribution-grid-snake-dark.svg" />
    <img src="./assets/github-contribution-grid-snake.svg" alt="Contribution grid snake animation for RajJasani" width="100%" />
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/riso-divider-dark.svg" />
    <img src="./assets/riso-divider-light.svg" alt="Section divider" width="100%" />
  </picture>
</p>

## ✉️ Contact

If you are hiring for an SDE intern role or building something interesting in full-stack or applied AI, reach me directly:

- **Email:** [raj.jasani2008@gmail.com](mailto:raj.jasani2008@gmail.com)
- **LinkedIn:** [linkedin.com/in/raj-jasani-22546a406](https://www.linkedin.com/in/raj-jasani-22546a406)
- **GitHub:** [github.com/RajJasani](https://github.com/RajJasani)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/riso-footer-dark.svg" />
    <img src="./assets/riso-footer-light.svg" alt="First year in, shipping daily. Raj Jasani." width="100%" />
  </picture>
</p>
