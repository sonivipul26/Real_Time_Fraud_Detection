# 🛡️ Real-Time Financial Fraud Detection System

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.117-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![XGBoost](https://img.shields.io/badge/XGBoost-ML-FF6F00)](https://xgboost.readthedocs.io)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](https://docker.com)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An end-to-end fraud detection system for card payments. A machine learning model scores each transaction in milliseconds. A cost-based decision layer turns the score into **APPROVE**, **REVIEW** or **BLOCK**. SHAP explains every flagged transaction. Results are stored in a database and shown on a React dashboard, which also has a live transaction stream.

---

## 📋 Table of Contents

- [Problem Statement](#-problem-statement)
- [Objective](#-objective)
- [Solution Overview](#-solution-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [How a Decision Is Made](#-how-a-decision-is-made)
- [Model Performance](#-model-performance)
- [The Dashboard](#-the-dashboard)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Quick Start](#-quick-start)
- [How to Start the Project](#-how-to-start-the-project)
- [API Documentation](#-api-documentation)
- [Live Transaction Simulator](#-live-transaction-simulator)
- [Docker Deployment](#-docker-deployment)
- [ML Pipeline](#-ml-pipeline)
- [Testing](#-testing)
- [How a Bank Would Use This](#-how-a-bank-would-use-this)
- [Limitations](#-limitations)
- [Roadmap](#-roadmap)
- [Author](#-author)

---

## ❗ Problem Statement

A bank must decide within milliseconds whether to approve a card payment. Two things make this hard:

1. **Fraud is very rare.** In the dataset used here, 492 of 284,807 transactions (about 0.17%) are fraud. A model that approves everything is 99.8% accurate and catches no fraud, so accuracy is a misleading metric.
2. **The two mistakes cost different amounts.** A missed fraud loses money. A false alarm costs an analyst a few minutes, or annoys a genuine customer if the payment is declined. A single cutoff of 0.5 treats them as equal.

Fraud analysts also need to know *why* a transaction was flagged, not only that it was.

## 🎯 Objective

Build a complete system that:

1. Detects fraudulent card transactions with a machine learning model.
2. Converts the model's score into a business decision (approve, review or block) based on the cost of each kind of mistake.
3. Explains each flagged transaction.
4. Serves predictions through an API and shows results on a dashboard.
5. Demonstrates real-time scoring with a live stream of transactions.

## 💡 Solution Overview

| Step | What was done | Why |
|---|---|---|
| Data | Kaggle credit card dataset: 284,807 transactions, 492 fraud | Standard public benchmark |
| Imbalance | Duplicates removed, stratified split, `scale_pos_weight`, precision / recall / ROC-AUC instead of accuracy | Accuracy hides missed fraud |
| Model | Compared Logistic Regression, Random Forest and XGBoost. XGBoost was selected | Best balance of precision and recall on tabular data |
| Decision layer | Two cutoffs chosen from business cost (see below) | Matches the real cost of each mistake |
| Explainability | SHAP top reasons for each prediction | Analysts and regulators need reasons |
| Serving | FastAPI, PostgreSQL, React dashboard, Docker | Makes it a usable system, not only a notebook |
| Live stream | Simulator replays unseen test transactions | Shows real-time scoring and frauds caught vs missed |

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **ML Fraud Detection** | XGBoost model trained on 284K+ credit card transactions, ROC-AUC about 97% |
| 🎯 **Cost-Based Decisions** | Cutoffs chosen from business cost, not the default 0.5. Every transaction gets APPROVE / REVIEW / BLOCK |
| 🔍 **Per-Transaction Explanations** | Top SHAP reasons for each prediction, shown as bars on the Predict page |
| 📡 **Live Transaction Stream** | Background simulator replays unseen test transactions. Dashboard updates every 2 seconds and shows frauds caught vs missed |
| ⚡ **Real-Time Prediction** | One REST call scales the input, scores it, decides, explains and saves the result |
| 📊 **Interactive Dashboard** | Decision counts, charts, recent transactions and paginated history |
| 🗄️ **Database Storage** | SQLAlchemy with PostgreSQL (SQLite fallback). New columns are added automatically to existing databases |
| 🧪 **Model Explainability Notebooks** | SHAP summary and bar plots for the global view |
| 🐳 **Docker Ready** | Docker Compose runs the database, backend and frontend |
| ✅ **Tested** | 20 tests: ML unit tests and API integration tests |
| 📝 **Logging** | Structured logging to file and console |

---

## 🏗️ Architecture

```
┌──────────────┐     ┌───────────────┐     ┌──────────────────────┐
│    React      │────▶│    FastAPI     │────▶│   ml/predict.py       │
│   Dashboard   │◀────│   REST API     │◀────│  scale → XGBoost →    │
│   (Vite)      │     │   (Uvicorn)    │     │  decision → SHAP      │
└──────────────┘     └───────┬───────┘     └──────────────────────┘
                             │   ▲
          ┌──────────────────┘   │ background thread
          ▼                      │
┌───────────────────┐     ┌──────┴───────────┐
│   SQLAlchemy ORM   │     │ Transaction       │
│  PostgreSQL/SQLite │     │ Simulator         │
└───────────────────┘     └──────────────────┘
```

**Data flow for one transaction**

1. A transaction (30 values: `Time`, `V1`–`V28`, `Amount`) arrives, either from the Predict page, the API, or the simulator.
2. `Time` and `Amount` are scaled with the scaler saved during training.
3. XGBoost returns a fraud probability.
4. The probability is compared with the two cutoffs and becomes APPROVE, REVIEW or BLOCK.
5. SHAP computes the top reasons (always for manual predictions, only for flagged ones in the simulator).
6. The transaction, decision and reasons are saved in the database.
7. The dashboard reads the saved rows.

---

## 🎯 How a Decision Is Made

```
probability  <  0.0067          →  APPROVE   payment goes through
0.0067 ≤ probability < 0.3372   →  REVIEW    a human analyst checks it
probability  ≥  0.3372          →  BLOCK     payment is stopped
```

The cutoffs are chosen by `ml/threshold.py` on the held-out test set:

| Cutoff | Rule | Result on the test set |
|---|---|---|
| **REVIEW 0.0067** | Lowest total business cost (missed fraud costs 500, false alarm costs 5) | recall 85%, precision 35% |
| **BLOCK 0.3372** | First cutoff where at least 90% of flagged transactions are real fraud | recall 80%, precision 90% |
| Default 0.5 | For comparison | recall 79%, precision 93% |

Total cost on the test set falls from **10,030** (default 0.5) to **7,745** (review cutoff), about 23% lower.

Why two cutoffs: reviewing is cheap, so the lower cutoff accepts more false alarms to catch more fraud. Blocking affects genuine customers, so the higher cutoff only acts when the model is confident.

> The costs (500 and 5) and the 90% block precision are assumptions. A bank would set them from its own data. Edit them at the top of `ml/threshold.py` and re-run `python -m ml.threshold`.

`prediction` in the API is `1` only when the decision is BLOCK. The `decision` field carries the full result.

---

## 📈 Model Performance

Trained on the [Kaggle Credit Card Fraud Detection](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) dataset (284,807 transactions, 492 fraud cases). After removing 1,081 duplicate rows, 283,726 remain, split 80/20 with stratification. The test set has 56,746 transactions, 95 of them fraud.

### Selected model: XGBoost at the default 0.5 cutoff

| Metric | Score |
|---|---|
| Accuracy | 99.954% |
| Precision | 92.59% |
| Recall | 78.95% |
| F1 Score | 85.23% |
| ROC-AUC | 97.03% |
| Average precision (PR-AUC) | 82.27% |

| | Predicted Genuine | Predicted Fraud |
|---|---|---|
| **Actual Genuine** | 56,645 (TN) | 6 (FP) |
| **Actual Fraud** | 20 (FN) | 75 (TP) |

### Models compared (notebooks)

| Model | Precision | Recall | F1 | Selected? |
|---|---|---|---|---|
| Logistic Regression | 0.85 | 0.59 | 0.70 | ❌ |
| Logistic Regression (Balanced) | 0.06 | 0.87 | 0.11 | ❌ |
| Random Forest | 0.97 | 0.73 | 0.83 | ❌ |
| **XGBoost** | **0.93** | **0.79** | **0.85** | ✅ |
| XGBoost (Tuned) | n/a | n/a | n/a | ❌ (overfitting) |

### With the decision layer (`python -m ml.threshold`)

| | Review cutoff 0.0067 | Block cutoff 0.3372 | Default 0.5 |
|---|---|---|---|
| Frauds caught (of 95) | 81 | 76 | 75 |
| Frauds missed | 14 | 19 | 20 |
| False alarms | 149 | 8 | 6 |
| Total cost | 7,745 | 9,540 | 10,030 |

The plots `ml/artifacts/threshold_analysis.png` (precision-recall curve and cost curve) and `shap_summary.png` / `shap_bar.png` show the analysis.

---

## 🖥️ The Dashboard

| Page | What it shows |
|---|---|
| **Dashboard** | Live stream controls and counters (processed, frauds caught, frauds missed). Approved / Review / Blocked cards. A plain-language explanation of the cutoffs. Totals, fraud rate and average amounts. A donut chart, a recent-probability bar chart and the 10 latest transactions |
| **Predict** | Form for the 30 features with sample genuine and fraud buttons. Shows the decision, the fraud probability and the "Why this score?" SHAP bars |
| **History** | Paginated table of every scored transaction: decision, probability, source (manual or simulator) and time |

**Reading the numbers**

- *Approved / Sent for Review / Blocked* count the decision for each saved transaction.
- *Fraud Detected* counts blocked transactions only.
- *Frauds caught* in the stream panel means real frauds sent to review or block. *Frauds missed* means real frauds that were approved. This is only possible because the simulator knows each transaction's true label.
- The fraud rate looks high while the stream runs, because the simulator's "fraud share" is set to 10% by default. Real fraud is about 0.2%.

---

## 🛠️ Tech Stack

### Machine Learning
| Technology | Purpose |
|---|---|
| **Python 3.11** | Core language |
| **Pandas / NumPy** | Data processing |
| **Scikit-learn** | Split, scaling, metrics, precision-recall curve |
| **XGBoost** | Fraud model |
| **SHAP** | Per-transaction and global explanations |
| **Joblib** | Saving and loading the model and scaler |
| **Matplotlib** | Plots |
| **Jupyter** | EDA, model comparison, tuning |

### Backend
| Technology | Purpose |
|---|---|
| **FastAPI** | REST API |
| **Uvicorn** | ASGI server |
| **Pydantic** | Request and response validation |
| **SQLAlchemy** | ORM |
| **PostgreSQL** (SQLite fallback) | Transaction storage |
| **python-dotenv** | Reads database settings from `.env` |
| **threading** | Background live simulator |

### Frontend
| Technology | Purpose |
|---|---|
| **React 19** | UI |
| **Vite** | Dev server and build |
| **React Router** | Pages |
| **Axios** | API calls |
| **Recharts** | Charts |
| **React Icons** | Icons |

### Infrastructure and Testing
| Technology | Purpose |
|---|---|
| **Docker / Docker Compose** | Containers and orchestration |
| **Nginx** | Serves the built frontend |
| **Pytest** | Tests |

---

## 📁 Project Structure

```
Fraud_Detection/
│
├── app/                        # FastAPI application
│   ├── main.py                 # App entry point, CORS, startup, error handler
│   ├── routes.py               # API endpoints
│   ├── schemas.py              # Pydantic request / response models
│   ├── services.py             # Business logic (score_and_store, stats, history)
│   ├── simulator.py            # Live transaction simulator (background thread)
│   └── config.py               # API settings
│
├── ml/                         # Machine learning module
│   ├── config.py               # Paths
│   ├── data_loader.py          # Data loading
│   ├── preprocessing.py        # Duplicates, split, scaling
│   ├── inference.py            # Applies the saved scaler to one transaction
│   ├── predict.py              # Probability, decision, SHAP explanation
│   ├── threshold.py            # Cost-based cutoff selection
│   ├── train.py                # Standalone training script
│   ├── models/                 # Saved models (.pkl)
│   └── artifacts/              # scaler, threshold.json, SHAP and threshold plots
│
├── database/                   # Database layer
│   ├── connection.py           # Engine and session (PostgreSQL or SQLite)
│   ├── models.py               # Transaction table
│   ├── crud.py                 # Create / read / statistics queries
│   └── init_db.py              # Table creation and column migration
│
├── frontend/                   # React dashboard (Vite)
│   ├── src/
│   │   ├── pages/              # Dashboard, Predict, History
│   │   ├── components/         # Sidebar, DecisionBadge, Reasons
│   │   ├── api.js              # API client
│   │   └── index.css           # Styles
│   ├── Dockerfile
│   └── nginx.conf
│
├── notebooks/                  # EDA, preprocessing, models, tuning, SHAP
├── tests/                      # test_prediction.py, test_api.py, conftest.py
├── utils/logger.py             # Logging
├── data/                       # raw/ and processed/ datasets
├── docs/                       # Project notes
├── logs/                       # Application log
│
├── run.py                      # Starts the API
├── Dockerfile                  # Backend image
├── docker-compose.yml          # Database + backend + frontend
├── requirements.txt            # Python dependencies
└── .env                        # Database settings (not committed)
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL (optional). SQLite is used if no database settings are given.

### 1. Clone
```bash
git clone https://github.com/sonivipul26/Real_Time_Fraud_Detection.git
cd Real_Time_Fraud_Detection
```

### 2. Python environment
```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

pip install -r requirements.txt
```

### 3. Database settings (optional)
Copy `.env.example` to `.env` and fill it in to use PostgreSQL. Leave it out to use SQLite. Example contents:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=fraud_detection
DB_USER=postgres
DB_PASSWORD=your_password
```

### 4. Get the data and models
The dataset (`data/raw/creditcard.csv`) and the model files (`ml/models/*.pkl`) are not stored in git.
Download the dataset from [Kaggle](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) into `data/raw/`, then run the notebooks in order, or `python -m ml.train`, to create the model and scaler. Then create the cutoffs:
```bash
python -m ml.threshold
```
If `threshold.json` is missing, the API falls back to 0.5 / 0.5 and logs a warning.

### 5. Start the backend
```bash
python run.py
```
API: http://localhost:8000 · Swagger docs: http://localhost:8000/docs

### 6. Start the frontend
```bash
cd frontend
npm install
npm run dev
```
Dashboard: http://localhost:5173

---

## ▶️ How to Start the Project

Use this once setup is done (Python packages installed, `npm install` run, model files and `threshold.json` in place). You need **two terminals**, one for the backend and one for the frontend.

### Option A: run locally

**Terminal 1: backend** (from the project folder)
```bash
venv\Scripts\activate        # Windows, skip if you don't use a venv
python run.py
```
Wait for `Uvicorn running on http://0.0.0.0:8000`. If you use PostgreSQL, make sure it is running first.

**Terminal 2: frontend**
```bash
cd frontend
npm run dev
```
Wait for `Local: http://localhost:5173/`.

**Open the dashboard:** http://localhost:5173

### Option B: run with Docker
```bash
docker-compose up --build
```
Then open http://localhost:3000. Docker needs `ml/models`, `ml/artifacts/threshold.json` and `data/` to exist locally.

### Check that it works
1. Open http://localhost:8000/health. You should see `"status": "healthy"`.
2. Open http://localhost:8000/docs to try the API in the browser.
3. On the dashboard, click **Start Stream**. The Approved, Review and Blocked cards should start changing, and "Frauds caught" and "Frauds missed" should count up.
4. Open the **Predict** page, click **Load Fraud Sample**, then **Analyze Transaction**. You should see a BLOCK decision and the "Why this score?" bars.

### Stop the project
- Local: press `Ctrl + C` in each terminal. Stop the stream first with the **Stop** button if it is running.
- Docker: `docker-compose down`.

### If something does not work

| Problem | Fix |
|---|---|
| Dashboard says "Backend Not Connected" | The backend is not running, or is not on port 8000. Start it with `python run.py` |
| `Failed to load model` or `Failed to load scaler` on startup | `ml/models/xgboost.pkl` or `ml/artifacts/scaler.pkl` is missing. Run the notebooks or `python -m ml.train` |
| Log says `threshold.json not found` | Run `python -m ml.threshold`. Until then, every decision uses a 0.5 cutoff |
| Database connection error | PostgreSQL is not running or `.env` is wrong. Remove the `DB_*` lines from `.env` to use SQLite instead |
| `Address already in use` (port 8000 or 5173) | Another copy is still running. Close it, or stop the old terminal |
| `npm` is not recognised | Install Node.js 18+ and open a new terminal |
| Stream starts but nothing appears | The first start loads the dataset and takes a few seconds. Check that `data/raw/creditcard.csv` exists |

---

## 📡 API Documentation

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | API status |
| `GET` | `/health` | Health check |
| `POST` | `/predict` | Score one transaction: probability, decision and reasons |
| `GET` | `/transactions` | Paginated history (`page`, `page_size`) |
| `GET` | `/transactions/{id}` | One transaction |
| `GET` | `/stats` | Dashboard statistics, including approve / review / block counts |
| `GET` | `/model/info` | Cutoffs, assumptions and their precision / recall / cost |
| `POST` | `/simulator/start` | Start the live stream |
| `POST` | `/simulator/stop` | Stop the stream |
| `GET` | `/simulator/status` | Processed, caught and missed counters |

### Sample request
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "Time": 0.0,
    "V1": -1.3598, "V2": -0.0728, "V3": 2.5364, "V4": 1.3782,
    "V5": -0.3383, "V6": 0.4624, "V7": 0.2396, "V8": 0.0987,
    "V9": 0.3638, "V10": 0.0908, "V11": -0.5516, "V12": -0.6178,
    "V13": -0.9914, "V14": -0.3112, "V15": 1.4682, "V16": -0.4704,
    "V17": 0.208, "V18": 0.0258, "V19": 0.404, "V20": 0.2514,
    "V21": -0.0183, "V22": 0.2778, "V23": -0.1105, "V24": 0.0669,
    "V25": 0.1285, "V26": -0.1891, "V27": 0.1336, "V28": -0.0211,
    "Amount": 149.62
  }'
```

### Sample response (genuine)
```json
{
  "prediction": 0,
  "fraud_probability": 0.000234,
  "label": "Genuine",
  "decision": "APPROVE",
  "reasons": []
}
```

For a suspicious transaction, `decision` is `REVIEW` or `BLOCK` and `reasons` lists the top SHAP features:
```json
{
  "prediction": 1,
  "fraud_probability": 0.999482,
  "label": "Fraud",
  "decision": "BLOCK",
  "reasons": [
    { "feature": "V14", "value": -4.2893, "impact": 5.7514, "direction": "increases fraud risk" },
    { "feature": "V10", "value": -2.7723, "impact": 2.2014, "direction": "increases fraud risk" }
  ]
}
```
`impact` is the SHAP value. A positive number pushes the score towards fraud, a negative one pushes it away.

---

## 📡 Live Transaction Simulator

No real bank data is available, so the simulator replays real transactions the model never trained on.

1. Start it from the Dashboard ("Start Stream") or with `POST /simulator/start` (`rate_per_second`, `fraud_ratio`).
2. A background thread wakes up every `1 / rate` seconds.
3. It picks a random test transaction, a fraud row with probability `fraud_ratio`, otherwise a genuine row.
4. It scores the transaction with the same code the API uses (`score_and_store`), then saves it with `source = "simulator"` and its true label.
5. The dashboard polls `/stats` and `/simulator/status` every 2 seconds.

Because the true label is known, the status shows **caught** (fraud sent to review or block) and **missed** (fraud approved).

In a real deployment, the payment system would call `/predict` (or publish to a message queue) instead of the simulator. The scoring code stays the same.

---

## 🐳 Docker Deployment

```bash
docker-compose up --build
```

| Service | URL | Description |
|---|---|---|
| Backend | http://localhost:8000 | FastAPI |
| Frontend | http://localhost:3000 | React dashboard (Nginx) |
| Database | localhost:5432 | PostgreSQL 15 |

The backend mounts `ml/models`, `ml/artifacts` and `data` from your machine, so the model files, `threshold.json` and the dataset must exist locally before you start it.

> The database password comes from `DB_PASSWORD` in your `.env` file (see `.env.example`). If it is not set, Compose uses the placeholder `changeme`. Set your own value before deploying.

```bash
docker-compose down
```

---

## 🔬 ML Pipeline

### Notebooks (in order)

1. **Data Understanding:** shape, types, missing values, duplicates
2. **EDA:** correlations, distributions, class comparison
3. **Data Preprocessing:** duplicate removal, stratified split, scaling
4. **Baseline Model:** Logistic Regression, with and without class balancing
5. **Random Forest**
6. **XGBoost:** selected model
7. **Hyperparameter Tuning:** GridSearchCV
8. **SHAP Explainability:** global feature importance

### Scripts

```bash
python -m ml.train        # train XGBoost, save model, scaler and processed data
python -m ml.threshold    # choose review / block cutoffs, save threshold.json and a plot
```

> `ml/train.py` uses its own XGBoost settings, which can differ from the notebook model. After retraining, run `python -m ml.threshold` again, because the cutoffs depend on the model.

### Key design choices

- **Stratified split** keeps the same fraud ratio in train and test.
- **Scaler fitted on training data only**, then saved and reused for every prediction. This avoids data leakage and keeps training and serving consistent.
- **`scale_pos_weight`** makes the model pay more attention to the rare fraud class.
- **Metrics:** precision, recall, F1, ROC-AUC and PR-AUC. Accuracy alone is misleading here.
- **Cutoffs from cost**, not from a default.

---

## ✅ Testing

```bash
python -m pytest tests/ -v
```

- `tests/test_prediction.py`: input validation, prediction output, probability range and scaler behaviour.
- `tests/test_api.py`: every endpoint, pagination, 404 handling and documentation routes.
- `tests/conftest.py`: forces the tests onto a local SQLite file, so they never touch the PostgreSQL database in `.env`. The tests drop their tables after each test.

---

## 🏦 How a Bank Would Use This

1. A customer pays by card.
2. The bank's payment system sends the transaction to `/predict` and must get an answer in well under 100 ms.
3. The bank acts on the decision:

| Decision | Bank action | Customer sees |
|---|---|---|
| APPROVE | Payment goes through (about 99.7% of cases) | Nothing |
| REVIEW | Payment is flagged or held, an analyst is alerted and may contact the customer | "Was this you?" message |
| BLOCK | Payment is declined and the card may be frozen | Payment declined |

4. The result and the SHAP reasons are saved. Analysts use the dashboard to follow decisions and check cases quickly.

Benefits: fraud is stopped before the money leaves, analysts only see a small review slice, few genuine customers are blocked, each flag has reasons, and the cutoffs follow the bank's own costs.

---

## ⚠️ Limitations

- **The stream is simulated.** The data is a public 2013 dataset replayed by a background thread, not live payments.
- **Anonymised features.** `V1`–`V28` are PCA components, so the SHAP reasons name features but cannot be explained in business terms.
- **Assumed costs.** The 500 / 5 costs and the 90% block precision are placeholders.
- **Review precision is low (35%).** Most reviewed transactions are genuine. This is the intended trade for catching more fraud.
- **Not production-hardened.** There is no authentication, model monitoring, drift detection or automatic retraining. A real bank would also train on its own data.
- **Single process.** The simulator runs inside the API process.

---

## 🗺️ Roadmap

| Phase | Item | Status |
|---|---|---|
| v1 | ML pipeline: XGBoost training and evaluation | ✅ Complete |
| v2 | FastAPI REST API | ✅ Complete |
| v3 | React dashboard | ✅ Complete |
| v4 | Docker deployment | ✅ Complete |
| v5 | Cost-based decisions, SHAP reasons, live simulator | ✅ Complete |
| v6 | Analyst review queue (label cases, feed retraining) | 🔜 Planned |
| v7 | Latency metric and drift monitoring | 🔜 Planned |
| v8 | Apache Kafka for real streaming | 🔜 Planned |
| v9 | Apache Spark / big-data processing | 🔜 Planned |
| v10 | Cloud deployment (AWS) | 🔜 Planned |

---

## 👤 Author

**Vipul Soni**

- GitHub: [@sonivipul26](https://github.com/sonivipul26)

---

## 📄 License

This project is licensed under the MIT License.

---

<p align="center">
  Built as a Final Year Project
</p>
