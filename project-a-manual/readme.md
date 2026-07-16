# Project Structure

```
project-a-manual/
├── README.md                 # project overview (root entry point)
├── docs/
│   ├── requirements.md       # what the app must do
│   ├── architecture.md       # how you’ll build it (optional but useful)
│   ├── api.md                # endpoint contracts (before/alongside Swagger)
│   ├── setup.md              # how someone else runs it
│   └── worklog.md            # decisions, blockers, progress
├── backend/                  # FastAPI + SQLite
│   ├── app/                  # (or src/) main app package
│   ├── requirements.txt      # or pyproject.toml
│   └── .env.example          # API key placeholder, no real secrets
├── frontend/                 # Next.js + React
│   └── ...                   # standard Next.js layout
└── tests/                    # backend tests (or tests under backend/)
    └── ...
```
