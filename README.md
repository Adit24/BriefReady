# BriefReady

### Turn vague client requests into clear, actionable project briefs.

BriefReady is an AI-powered project brief generator designed to help freelancers, independent developers, and small teams transform incomplete or unclear client requests into structured, actionable project briefs.

It analyzes client requirements, identifies missing information, prioritizes clarification questions, and generates an editable draft brief — helping teams establish clarity before starting a project.

---

## 🚀 Live Demo

- **Frontend:** https://brief-ready-steel.vercel.app/
- **Backend API:** https://briefready-backend-zvsa.onrender.com/
- **API Health Check:** https://briefready-backend-zvsa.onrender.com/health

## The Problem

Freelancers and small teams often receive project requests through messages, emails, or informal conversations. These requests may lack important details such as scope, budget, timelines, and deliverables.

Misunderstandings at this stage can lead to scope creep, unnecessary revisions, delayed deliveries, and poor client communication.

## Our Solution

BriefReady uses AI to analyze unstructured client requests and organize the information into a structured format.

Instead of manually interpreting vague messages, users receive a clear breakdown of what is known, what needs clarification, and what is missing.

## Key Features

- **Requirement Intelligence:** Classifies extracted requirements into Confirmed, Unclear, and Missing categories.
- **Evidence-Based Analysis:** Uses evidence quotes from the original request to support extracted requirements.
- **Smart Clarification Prioritization:** Generates client questions categorized by High, Medium, and Low priority.
- **Deliverables Checklist:** Identifies expected deliverables and distinguishes confirmed items from those requiring confirmation.
- **Editable Draft Brief:** Generates a structured project brief that users can review, edit, and copy.
- **Brief Quality Assurance:** Validates the generated analysis for consistency issues, including invalid evidence quotes and duplicate items.
- **Original Request Preservation:** Keeps the original client request available alongside the generated brief.
- **AI Provider Fallback:** Uses Gemini as the primary AI provider and Groq as a fallback.

## How It Works

1. Paste an unstructured client request.
2. BriefReady sends the request to the backend for AI-powered analysis.
3. The system extracts and categorizes project requirements.
4. Missing details and unclear requirements are identified.
5. Relevant clarification questions are generated and prioritized.
6. A deliverables checklist and editable draft brief are produced.
7. The quality validation results are displayed for review.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, CSS |
| Backend | Python, FastAPI |
| Primary AI | Google Gemini API |
| Fallback AI | Groq API |
| Data Validation | Pydantic |
| API Communication | REST |

## Project Structure

```text
BriefReady/
│
├── backend/
│   ├── analyzer.py
│   ├── main.py
│   ├── schemas.py
│   ├── validator.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10 or later
- Node.js and npm
- Gemini API key
- Groq API key

### 1. Clone the Repository

```bash
git clone https://github.com/Adit24/BriefReady.git
cd BriefReady
```

### 2. Set Up the Backend

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file inside the backend directory:

```env
GEMINI_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
FRONTEND_URLS=http://localhost:5173
```

Start the backend:

```bash
python -m uvicorn main:app --reload
```

The backend will run at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 3. Set Up the Frontend

Open another terminal:

```bash
cd frontend
npm install
```

Create a `.env` file inside the frontend directory:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Start the development server:

```bash
npm run dev
```

Open the local application at:

`http://localhost:5173`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome message |
| GET | `/health` | Backend health check |
| POST | `/analyze` | Analyzes a client request and generates a structured brief |

## Future Improvements

- Advanced requirement extraction and deeper project-scope analysis.
- More contextual and adaptive clarification question generation.
- Enhanced brief quality scoring and validation.
- Project history and saved briefs.
- Exporting briefs into professional document formats.
- Client collaboration and feedback workflows.

## Project Information

**Project:** BriefReady  
**Team:** Kernel Panic  
**Repository:** [Adit24/BriefReady](https://github.com/Adit24/BriefReady)

---

*BriefReady — Clarity before commitment.*