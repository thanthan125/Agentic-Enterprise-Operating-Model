## Agentic Enterprise (Insurance) - Grounded + Governed

### Setup
1) Create virtual env (optional)
2) Install:
   pip install -r requirements.txt
3) Create .env from .env.example and add GEMINI_API_KEY

### Run
uvicorn app.main:app --reload

### Endpoints
- POST /ceo/plan              -> creates a governed plan (may require approvals)
- GET  /approvals             -> list pending approvals
- POST /approvals/{id}/approve -> approve item
- POST /approvals/{id}/reject  -> reject item
- GET  /audit                 -> recent audit entries
- GET  /audit/{id}            -> read audit entry
