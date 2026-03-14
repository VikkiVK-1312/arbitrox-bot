# Arbitrox-like MVP v3 — Android / Online ready

Ova verzija je prilagođena da je možeš lakše dignuti **online** i koristiti preko **Android mobitela**.

## Što je dodano
- `render.yaml` za deploy backenda i frontenda na **Renderu**
- `.replit` + `replit.nix` + start skripta za **Replit**
- `FRONTEND_ORIGIN` varijabla za sigurniji CORS
- ažurirane upute za mobitel / browser deploy

## Najlakši način na Androidu

### Opcija A — Render + GitHub
To je najbolja opcija ako želiš stabilniji link.

#### 1. Stavi projekt na GitHub
- napravi novi repo na GitHubu
- uploadaj sadržaj ovog foldera

#### 2. Spoji repo na Render
- otvori Render u browseru
- odaberi **New Blueprint Instance**
- spoji GitHub repo
- Render će pročitati `render.yaml`

#### 3. Podesi varijable
Kad Render napravi servise:

Za **backend** postavi:
- `FRONTEND_ORIGIN=https://TVOJ-FRONTEND.onrender.com`

Za **frontend** postavi:
- `NEXT_PUBLIC_API_URL=https://TVOJ-BACKEND.onrender.com`

#### 4. Redeploy
Napravi redeploy oba servisa nakon što dodaš URL-ove.

#### 5. Otvori frontend link na mobitelu
Kad deploy završi, frontend otvoriš kao običnu web stranicu.

---

### Opcija B — Replit
Ako ti je lakše samo uploadati zip i kliknuti Run:

#### 1. Uploadaj projekt na Replit
- otvori Replit
- napravi novi repl
- uploadaj i raspakiraj projekt

#### 2. Pokreni repl
Projekt ima već pripremljeno:
- `.replit`
- `replit.nix`
- `scripts/replit-start.sh`

Samo klikni **Run**.

#### 3. Otvori web preview
Frontend ide na port **3000**, backend na **8000**.

Ako želiš promijeniti API URL u Replitu, dodaj env var:
- `NEXT_PUBLIC_API_URL`

---

## Lokalni start na računalu

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

---

## Render struktura
Projekt je složen kao 2 servisa:
- `arbitrox-mvp-api` → FastAPI backend
- `arbitrox-mvp-web` → Next.js frontend

---

## Bitne napomene
- ovo je i dalje **paper trading only**
- `binance_paper` je simulator, nije live Binance
- SQLite je dobra za MVP i demo, ali za ozbiljniji online rad prebaci na Postgres
- prije stvarnog korištenja treba dodati bolji auth hardening, enkripciju ključeva i background workere

---

## Preporučeni sljedeći korak
Za pravu online verziju nakon ovog MVP-a:
- backend na **Postgres**
- frontend na **Vercel** ili Render
- backend scheduler / worker
- Binance Testnet integracija
- bolji mobile UI
