# Online Health System

CEN317 Engineering Design project — Çukurova University, Department of Computer Engineering.

## Team
- Frontend: Nida Selen Timur
- Backend & Database: Yusuf Cemal Yanık
- Backend Logic & AI Integration: Rohat Yakışık

## Setup
1. Copy `.env.example` to `ai_core/.env` and add your `GEMINI_API_KEY`.
2. Create virtual environment and install dependencies:

    python -m venv venv
    venv\Scripts\activate
    pip install -r ai_core/requirements.txt

3. Initialize database and test AI module:

    python backend/database.py
    python ai_core/ai_service.py
