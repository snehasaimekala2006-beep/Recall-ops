# RecallOps AI — AI-Powered Incident Response & Learning Agent

Built for **HackwithHyderabad 4.0** (*"AI Agents That Learn Using Hindsight"*).

RecallOps AI is a persistent-memory SRE incident response agent that remembers historical incidents, understands new failures, recalls proven & failed troubleshooting steps from **Hindsight**, recommends evidence-grounded remediation with **Groq** (`openai/gpt-oss-120b` / `qwen/qwen3-32b`), and continuously improves from verified recovery feedback and postmortems.

---

## Core Architecture

- **Hindsight Memory Engine (`backend/services/hindsight_service.py`)**:
  - Uses the official `hindsight-client` Python SDK (`acreate_bank`, `aretain`, `arecall`, `areflect`, `alist_memories`, `banks.get_agent_stats`, `monitoring.get_version`).
  - Supports isolated `bank_id` namespaces per organization/project (e.g., `recallops-prod-core`, `recallops-payments-eu`, `recallops-learning-lab`).
  - Retains reported incidents, troubleshooting attempts (`worked` / `failed`), verified recovery feedback, and postmortem knowledge.
- **Incident DNA Engine (`backend/services/incident_dna.py`)**:
  - Parses raw `.log` / `.txt` / `.json` logs and stack traces, detects failure patterns (`db_connection_timeout`, `connection_pool_exhausted`, `oom_memory_pressure`, `deployment_regression`, etc.), generates deterministic `DNA-XXXX-XXXX` fingerprints, and computes weighted similarity scores against historical incidents.
- **Groq SRE Copilot (`backend/services/groq_service.py`)**:
  - Uses `AsyncGroq` with `openai/gpt-oss-120b` (primary) and `qwen/qwen3-32b` (selectable / fallback).
  - Uses structured tool calling (`submit_incident_triage`) with automatic recovery from `BadRequestError` (`tool_use_failed`), JSON parse errors, rate limits, and model fallback.
  - Strictly separates **Confirmed Findings (Direct Evidence)** from **AI Hypotheses**.
- **Failure Pattern Radar & Blast Radius Explorer (`backend/services/pattern_radar.py`, `backend/services/topology.py`)**:
  - Surfaces recurring DNA clusters, repeated unsuccessful fixes, deployment-correlated incidents, and interactive upstream/downstream service blast radius graphs.
- **Band AI Desktop Integration (`backend/services/band_client.py`, `band_mcp_config.json`)**:
  - Optional live Band Room notifications for escalated incidents, plus `band-mcp` configuration for collaborating inside Band Desktop.

---

## Quick Start (Windows / PowerShell)

1. **Configure Environment Variables**:
   Copy `.env.example` to `.env` and set your keys:
   - `HINDSIGHT_API_KEY` from [https://ui.hindsight.vectorize.io](https://ui.hindsight.vectorize.io) (use hackathon promo code **`MEMHACK1218`** for $50 Hindsight Cloud credits) — or set `HINDSIGHT_BASE_URL=http://localhost:8888` if running open-source Hindsight locally.
   - `GROQ_API_KEY` from [https://console.groq.com/keys](https://console.groq.com/keys).
   - *(Optional)* `BAND_API_KEY` and `BAND_ROOM_ID` from Band Desktop.
   *(You can also configure all keys directly inside the app under **Postmortems, Banks & Settings**.)*

2. **Launch FastAPI Backend + Streamlit Dashboard**:
   ```powershell
   .\run_app.ps1
   ```
   - Backend API & Swagger docs: `http://127.0.0.1:8000/docs`
   - Streamlit Dashboard: `http://127.0.0.1:8501`

3. **Run Tests**:
   ```powershell
   .\.venv\Scripts\python.exe -m pytest -v
   ```

---

## Demonstrating the Learning Curve (Memory Learning Lab)

Open **Memory Learning Lab** in the sidebar and run the 3-step progressive scenario into bank `recallops-learning-lab`:
1. **Interaction 1**: *"Production API returning database connection timeout errors"* -> Stateless & Hindsight start with 0 prior memories; retain the verified pgbouncer/idle-transaction fix and the failed pod-restart attempt.
2. **Interaction 2**: Similar DB timeout incident -> **WITH HINDSIGHT** recalls Interaction 1, cites what worked (`pgbouncer` + killing idle transactions) and warns against scaling/restarting pods blindly.
3. **Interaction 3**: Post-deployment DB timeout (`deploy-v2.14.3`) -> **WITH HINDSIGHT** recalls Interactions 1 & 2, correlates `deploy-v2.14.3` migration lock evidence, and recommends immediate rollback + lock termination while **WITHOUT MEMORY** still gives generic advice.
