# 🛸 ASTRA Mini

**AI-Generated Assignment Detection via Stylometry & Suspicion Scoring**

ASTRA Mini is a lightweight full-stack application that analyses student assignment text to determine the likelihood of it being AI-generated. It extracts stylometric features — burstiness, repetition density, and lexical diversity — and combines them into a single suspicion score with a risk classification.

---

## 🏗️ Architecture

```
astra-mini/
├── backend/          # FastAPI + NLTK + NumPy
│   ├── app/
│   │   ├── main.py          # API endpoints
│   │   ├── stylometry.py    # Feature extraction
│   │   ├── scoring.py       # Suspicion scoring
│   │   └── utils.py         # Helpers & sample text
│   └── requirements.txt
│
├── frontend/         # React (Vite) + TailwindCSS + Axios
│   ├── src/
│   │   ├── components/
│   │   │   ├── InputForm.jsx
│   │   │   └── ResultCard.jsx
│   │   ├── pages/
│   │   │   └── Dashboard.jsx
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── index.html
│   └── vite.config.js
│
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+**
- **Node.js 18+** & npm

---

### 1. Run the Backend

```bash
cd backend

# Create a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn app.main:app --reload --port 8000
```

The API will be available at **http://localhost:8000**.

---

### 2. Run the Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
```

The UI will be available at **http://localhost:5173**.

---

## 📡 API Reference

### `POST /analyze`

Analyse a block of text and return stylometric scores.

**Request**

```json
{
  "text": "Artificial intelligence has fundamentally transformed the landscape of modern technology..."
}
```

**Response**

```json
{
  "ai_likelihood": 0.8724,
  "burstiness": 0.1632,
  "repetition_density": 0.2147,
  "lexical_diversity": 0.6539,
  "suspicion_score": 0.7147,
  "risk_level": "High"
}
```

### `GET /sample-text`

Returns a pre-loaded AI-like sample text for quick testing.

### `GET /health`

Simple health check → `{ "status": "ok" }`

---

## 🔬 How It Works

| Feature              | Formula                                                  |
| -------------------- | -------------------------------------------------------- |
| Burstiness           | `std(sentence_lengths) / mean(sentence_lengths)`         |
| Repetition Density   | `repeated_word_count / total_word_count`                 |
| Lexical Diversity    | `unique_words / total_words`                             |
| AI Likelihood        | `clamp((1 - burstiness) + (repetition_density * 0.04))` |
| Suspicion Score      | `0.7 * ai_likelihood + 0.3 * (1 - lexical_diversity)`   |

### Risk Levels

| Score Range | Level    |
| ----------- | -------- |
| 0.00 – 0.35 | 🟢 Low   |
| 0.35 – 0.65 | 🟡 Medium |
| 0.65 – 1.00 | 🔴 High   |

---

## 🛠️ Tech Stack

| Layer    | Technology                   |
| -------- | ---------------------------- |
| Frontend | React, Vite, TailwindCSS, Axios |
| Backend  | FastAPI, NLTK, NumPy         |

---

## 📝 License

This project is for educational purposes.
