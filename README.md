<div align="center">
  <img src="https://img.shields.io/badge/Status-Active-success?style=for-the-badge" alt="Status" />
  <img src="https://img.shields.io/badge/Version-1.0.0-blue?style=for-the-badge" alt="Version" />
  <img src="https://img.shields.io/badge/License-MIT-blueviolet?style=for-the-badge" alt="License" />
</div>

<br>

<div align="center">
  <img src="./frontend/public/ai-pathfinder-logo.png" alt="AI Path Finder Logo" width="120" onerror="this.src='https://github.com/edent/SuperTinyIcons/raw/master/images/svg/robot.svg'"/>
  <h1 align="center">🧠 AI Path Finder</h1>
  <p align="center">
    <strong>An advanced, AI-powered adaptive learning and career upskilling platform.</strong>
    <br />
    <br />
    <a href="#sparkles-features">Features</a> &middot;
    <a href="#rocket-tech-stack">Tech Stack</a> &middot;
    <a href="#hammer_and_wrench-quickstart">Quickstart</a> &middot;
    <a href="#brain-adaptive-learning">Architecture</a>
  </p>
</div>

<hr>

## :sparkles: Features

*   🤖 **AI Roadmap Generation:** Instantly generate a custom, phase-by-phase learning roadmap tailored to your specific career goal and experience level.
*   📈 **Adaptive Learning Engine:** Tests calibrate to your skill level. Failing a test provides extra practice material and identifies weak patterns, automatically adjusting future test difficulty.
*   🧪 **AI-Powered Assessments:** Dynamically generated tests to prove competency before unlocking the next learning phase.
*   🧑‍🏫 **Real-time AI Mentor:** Conversational AI mentor aware of your current learning phase, ready to clarify concepts and debug code.
*   📊 **Insights Dashboard:** Visualize your progress, test scores, strengths, and weaknesses across your entire learning journey.
*   💳 **SaaS Billing:** Multi-tier subscription model with Stripe integration.
*   🔒 **Secure Authentication:** JWT-based HTTP-only cookie authentication for maximum security.

## :rocket: Tech Stack

### Frontend
![Next.js](https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=next.js&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-007ACC?style=for-the-badge&logo=typescript&logoColor=white)

### Backend
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)

### Infrastructure & AI
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google_Gemini-8E75B2?style=for-the-badge&logo=google&logoColor=white)

<br>

<details>
<summary><b>Click here to view folder structure</b></summary>

```text
AI-Path-Finder/
├── backend/                  # FastAPI Application
│   ├── main.py               # Application entry point
│   ├── config.py             # Configuration & Environment Variables
│   ├── database.py           # DB Connection (Asyncpg)
│   ├── models/               # SQLModel Definitions
│   ├── routers/              # API Endpoints (Auth, Adaptive, AI, Payments)
│   ├── services/             # Core logic (AI Engine, Rate Limiter, Cache)
│   └── requirements.txt      # Python dependencies
├── frontend/                 # Next.js Application
│   ├── src/
│   │   ├── app/              # Next.js 14 App Router pages
│   │   ├── components/       # Reusable React components
│   │   ├── lib/              # Utils and API config
│   │   └── services/         # API Service wrappers
│   ├── tailwind.config.ts    # Tailwind styling config
│   └── package.json          # Node dependencies
├── docker-compose.yml        # Docker orchestration
└── README.md                 # You are here
```
</details>

<hr>

## :hammer_and_wrench: Quickstart

### 1. Prerequisites
Make sure you have **Docker** and **Docker Compose** installed on your machine.

### 2. Environment Setup
Create a `.env` file in the `backend/` directory:
```bash
cp backend/.env.example backend/.env
```

Ensure your `backend/.env` contains the required keys:
```env
# Database
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_secure_password
POSTGRES_DB=pathfinder
DATABASE_URL=postgresql+asyncpg://postgres:your_secure_password@pathfinder_db:5432/pathfinder

# Application Secrets
JWT_SECRET_KEY=generate_a_secure_random_32_char_string
ENVIRONMENT=development
DEBUG=true

# External APIs
GEMINI_API_KEY=your_google_gemini_api_key
OPENAI_API_KEY=your_openai_api_key # Optional fallback
STRIPE_SECRET_KEY=your_stripe_secret_key
```

### 3. Build & Run (Docker)
Launch the entire stack (Database, Redis, Backend, Frontend) with a single command:
```bash
docker compose --env-file backend/.env up --build -d
```

### 4. Access the Platform
*   **Web App:** [http://localhost:3000](http://localhost:3000)
*   **Backend API Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)


<hr>

## 🧠 Adaptive Learning Architecture

AI Path Finder uses a unique flow to ensure mastery of topics rather than just passive reading:

1.  **Generation Phase:** User submits a goal (e.g., "Full Stack Web Developer"). Gemini generates a strict JSON roadmap broken down into progressive phases.
2.  **Learning Phase:** User studies the topics listed in the phase. The AI Mentor is available for conversational tutoring natively bound to the phase context.
3.  **Testing Phase:** User triggers a test. The backend dynamically generates questions based on the phase topics and the user's historical *Adaptive Profile*.
4.  **Grading Phase:** Answers are sent to the AI engine for grading. 
    *   **Pass**: Next phase unlocks.
    *   **Fail**: Topics are added to the user's "weak areas", difficulty adjustments are calculated, and custom extra practice material is generated.

## 🛡️ Authentication & Security
- The platform uses `HttpOnly` cookies to store JWT access and refresh tokens, preventing XSS attacks from stealing credentials.
- All endpoints are protected via dependency injection (`get_current_active_user`).
- Rate limiting is strictly enforced on AI endpoints to protect API quotas.

<hr>

<div align="center">
  <p>Built with ❤️ for learners everywhere.</p>
</div>
