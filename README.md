<div align="center">

<!-- Animated header -->
<img src="https://readme-typing-svg.demolab.com?font=Inter&weight=700&size=32&duration=3000&pause=1000&color=6366F1&center=true&vCenter=true&width=700&lines=Redrob+Candidate+Discovery;AI-Powered+Talent+Intelligence;Multi-Signal+Ranking+Engine" alt="Typing SVG" />

<br/>

<p>
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Gradio-4.44+-F97316?style=for-the-badge&logo=gradio&logoColor=white"/>
  <img src="https://img.shields.io/badge/Docker-Containerized-2496ED?style=for-the-badge&logo=docker&logoColor=white"/>
  <img src="https://img.shields.io/badge/IBM%20Cloud-Deployed-052FAD?style=for-the-badge&logo=ibm&logoColor=white"/>
</p>

<p>
  <img src="https://img.shields.io/badge/Challenge-India.Runs%20Data%20%26%20AI-6366F1?flat-square&logo=sparkles"/>
  <img src="https://img.shields.io/badge/License-MIT-10b981?flat-square"/>
  <img src="https://img.shields.io/badge/Status-Live-10b981?flat-square&logo=statuspage"/>
</p>

<br/>

> **Intelligent multi-signal candidate ranking engine** — combining skills taxonomy, career trajectory analysis, behavioral signals, and anti-keyword-stuffing logic into a single score that surfaces the right talent, fast.

<br/>

</div>

---

## ✨ What It Does

```
┌─────────────────────────────────────────────────────────┐
│            CANDIDATE POOL (100K+ profiles)              │
└──────────────────────────┬──────────────────────────────┘
                           │
          ┌────────────────▼───────────────┐
          │       5-Component Scorer       │
          │  ┌─────────────────────────┐   │
          │  │ 🟢 Core AI Skills  35%  │   │
          │  │ 🔵 Career Fit      30%  │   │
          │  │ 🟣 Experience      15%  │   │
          │  │ 🟠 Behavioral      15%  │   │
          │  │ ⚪ Education        5%  │   │
          │  └─────────────────────────┘   │
          └────────────────┬───────────────┘
                           │
          ┌────────────────▼───────────────┐
          │     Ranked Results (Top N)     │
          │   Score · Tier · Reasoning     │
          └────────────────────────────────┘
```

---

## 🚀 Features

| Feature | Description |
|---|---|
| **Multi-Signal Scoring** | 5-component weighted engine covering skills, career trajectory, experience, education, and behavioral signals |
| **Anti-Keyword-Stuffing** | Detects and penalizes inflated skill claims (e.g. AI skills on a Marketing profile) |
| **Behavioral Multiplier** | Applies a `0.3×–1.3×` multiplier based on last-active date, recruiter response rate, interview completion, and GitHub activity |
| **Tier Classification** | Auto-assigns `S / A / B / C` tiers for quick visual filtering |
| **Interactive UI** | Dark-mode Gradio dashboard with score bars, skill tags, and reasoning text |
| **CSV Export** | One-click download of ranked results with scores and reasoning |
| **Containerized** | Docker-ready with health checks; deployed to IBM Cloud Code Engine |

---

## 🏗️ Architecture

```
deploy/
├── app.py                  # Gradio UI + rendering engine
├── rank.py                 # Scoring engine (imported by app.py)
├── sample_candidates.json  # Bundled candidate dataset
├── requirements.txt        # Python dependencies
├── Dockerfile              # Container definition
└── .dockerignore           # Docker build exclusions
```

---

## ⚙️ Scoring Breakdown

The final candidate score is computed as:

```
final_score = (
    skills_score     × 0.35 +
    career_score     × 0.30 +
    experience_score × 0.15 +
    education_score  × 0.05
) × behavioral_multiplier
```

### Tier Thresholds

| Tier | Score Range | Indicator |
|------|-------------|-----------|
| **S** — Strong Match | ≥ 0.60 | 🟢 Green bar |
| **A** — Good Match | 0.40 – 0.59 | 🔵 Indigo bar |
| **B** — Moderate Match | 0.20 – 0.39 | 🟠 Amber bar |
| **C** — Weak Match | < 0.20 | ⚪ Grey bar |

---

## 🐳 Quick Start

### Prerequisites

- Python 3.11+
- Docker (for containerized deployment)

### Run Locally

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd deploy

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the app
python app.py
# → Open http://localhost:7860
```

### Run with Docker

```bash
# Build image
docker build -t redrob-discovery .

# Run container
docker run -p 7860:7860 redrob-discovery
# → Open http://localhost:7860
```

---

## ☁️ Deployment — IBM Cloud Code Engine

```bash
# Push image to IBM Container Registry
ibmcloud cr push <region>.icr.io/<namespace>/redrob-discovery:latest

# Deploy to Code Engine
ibmcloud ce application create \
  --name redrob-discovery \
  --image <region>.icr.io/<namespace>/redrob-discovery:latest \
  --port 7860 \
  --min-scale 1
```

> The `PORT` environment variable is automatically injected by Code Engine at runtime.

---

## 🎯 Target Job Description

The demo is pre-loaded with a real ranking scenario:

```
Role:     Senior AI Engineer — Founding Team
Company:  Redrob AI
Location: Pune / Noida, India
YOE:      5–9 years
Type:     Full-time

Must-have:
  ✅ Production embeddings / retrieval systems
  ✅ Vector DB ops (FAISS · Pinecone · Milvus · Qdrant)
  ✅ Strong Python
  ✅ Eval framework design (NDCG / MRR / MAP)
  ✅ NLP / IR background

Anti-traps:
  ❌ Keyword-stuffed profiles
  ❌ Pure services-only background
  ❌ Inactive 6+ months
```

---

## 📦 Dependencies

```
gradio>=4.44.0
```

> All heavy ML logic lives in `rank.py` with zero external ML framework requirements — keeping the image lean.

---

## 🤝 Built For

<div align="center">

**Redrob India.Runs Data & AI Challenge**

*5-component scoring engine · 100K candidate dataset · Anti-keyword-stuffing logic · Deployed on IBM Cloud*

</div>

---

<div align="center">

<sub>Made with ❤️ for intelligent talent discovery</sub>

</div>
