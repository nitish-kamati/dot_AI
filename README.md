# Dot-AI Interview Coach

[![GitHub Release](https://img.shields.io/github/v/release/username/repo-name?style=flat-square)](#)
[![Python Version](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue?style=flat-square)](#)
[![PyQt Version](https://img.shields.io/badge/pyqt-6.7.0-indigo?style=flat-square)](#)
[![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)](#)

<!-- PROJECT BANNER PLACEHOLDER -->
![Project Banner Placeholder](https://via.placeholder.com/1000x300.png?text=Dot-AI+Interview+Coach+Banner)

A premium local-first, AI-powered Windows desktop application designed to streamline mock interview preparation. The system parses resumes to extract strengths and skills gaps, conducts structured voice/text mock sessions, evaluates answers across 5 dimensions, and compiles Matplotlib progress trend charts and professional ReportLab PDF report cards.

---

## 🎨 System Architecture

The application implements a decoupled Clean Layered Architecture:

```
┌─────────────────────────────────────────────────────────┐
│              Presentation Layer (PyQt6 Views)           │
│   Renders custom styling widgets (Dashboard, Screen)    │
└────────────────────────────┬────────────────────────────┘
                             │ (Emits GUI events / slots)
┌────────────────────────────▼────────────────────────────┐
│         Controller Layer (Background QThreads)          │
│   Spawns workers (Transcription, Gen, Evaluation)       │
└────────────────────────────┬────────────────────────────┘
                             │ (Coordinates core logic)
┌────────────────────────────▼────────────────────────────┐
│             Service Layer (Business Domains)            │
│   Coordinates LLM calls, audio files, parses resumes    │
└────────────────────────────┬────────────────────────────┘
                             │ (Abstracts queries / saves)
┌────────────────────────────▼────────────────────────────┐
│             Repository Layer (SQLAlchemy ORM)           │
│   CRUD operations mapping Python classes to SQL tables   │
└────────────────────────────┬────────────────────────────┘
                             │ (Executes transactions)
┌────────────────────────────▼────────────────────────────┐
│            Database Layer (Local SQLite DB)             │
│   Stores users, settings, feedback, sessions in WAL     │
└─────────────────────────────────────────────────────────┘
```

---

## 📂 Project Structure

```
Dot-AI/
├── config/             # YAML configurations and Logger initializers
├── database/           # SQLite connection setup and inline migrations
├── src/                # Root package for source code files
│   ├── ai/             # Gemini API wrappers and prompt text bindings
│   ├── gui/            # Presentation widgets, QSS resources, and views
│   │   ├── controllers/# Qt signal controllers driving thread classes
│   │   ├── views/      # Individual stacked page view widgets
│   │   └── widgets/    # Matplotlib figures and audio progress bars
│   ├── models/         # SQLAlchemy declarative model schemas
│   ├── prompts/        # Context-aware strict prompt instructions
│   ├── repositories/   # Joined repository query data maps
│   ├── services/       # Core business logic handlers (auth, resume, analytics)
│   ├── speech/         # Audio WAV mic recorder and local Whisper STT Strategy
│   └── utils/          # Encryption tools, dotenv loading, and files parsers
├── storage/            # Data sandbox directory (logs, PDF reports, DOCX resumes)
└── tests/              # Pytest automated testing suites
```

---

## 🚀 Features

- **Resume Parsing & Skill Mapping**: Extracts strengths, skills, and gaps from PDF/DOCX resumes using LLM reasoning.
- **Tailored Mock Configurations**: Supports custom configurations for role, type, difficulty, and question count.
- **Asynchronous Voice Support**: Captures audio using PyAudio and performs Speech-to-Text via Whisper on the CPU in a background QThread.
- **Comprehensive Rubric Evaluations**: Grades answers across Technical Accuracy, Communication, Completeness, Relevance, and Confidence.
- **Performance Analytics Dashboard**: Plots progress trend lines and recent session comparisons using Matplotlib.
- **Professional Local PDF Export**: Automatically compiles report cards using ReportLab templates.
- **Dynamic Database Schema Migrations**: Runs non-destructive startup migrations in SQLite.

---

## ⚙️ Installation & Configuration

### Prerequisites
- Python 3.11 or 3.12 (standard Windows installer)
- PyAudio binary dependencies

### Installation Steps
1. **Clone the repository**:
   ```bash
   git clone https://github.com/username/repo-name.git
   cd repo-name
   ```
2. **Create and activate a virtual environment**:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
3. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

### Configuration
1. Create a `.env` file at the repository root:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Open `.env` and configure your Google Gemini API key:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

---

## 🏃 Usage Instructions

### Booting the Application
Launch the PyQt6 event loop:
```powershell
python src/main.py
```

### Preloaded Demonstration Account
For quick evaluation, use the seeded demo account:
- **Email**: `demo@dotai.com`
- **Password**: `Password123`

Logging in opens the candidate dashboard showing completed session statistics, Matplotlib scoring trends, resume parses, and PDF download options.

### Running Test Suites
Run the pytest suite to verify unit and integration tests:
```powershell
python -m pytest
```

---

## 📸 Interface Screenshots Placeholders

- **Splash Screen Loader**: `[Splash Screen Progress Placeholder]`
- **Dashboard Lobby**: `[Dashboard Stats & Reports Table Placeholder]`
- **Mock Interview (Voice Mode)**: `[Audio Recording Controls Interface Placeholder]`
- **Analytics View**: `[Embedded Matplotlib Trend Charts Placeholder]`

---

## 🔮 Future Enhancements
- Support for local LLM inference (e.g. Ollama) for offline operation.
- Real-time conversational loops instead of segment recording.
- Multi-profile support for organization settings.

---

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
