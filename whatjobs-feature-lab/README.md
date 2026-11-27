# WhatJobs Feature Lab

A production-shaped local Flask application demonstrating four job-seeker features:

1. Local Job Market Explorer
2. Company Job Hubs
3. AI Career Matcher
4. Interview Questions and Practice

Jobs, companies, salaries and market figures are clearly labelled sample data. AI features call
Gemini for real and validate every response against a Pydantic JSON schema.

## Run locally in PyCharm

1. Open this directory as a PyCharm project.
2. Create a Python 3.11+ virtual environment.
3. Open the PyCharm terminal and run:

```powershell
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

4. Put your Gemini API key in `.env`:

```dotenv
GEMINI_API_KEY=your-key-here
GEMINI_MODEL=gemini-2.5-flash-lite
```

If that legacy model is unavailable for your API project, change only `GEMINI_MODEL` to a model
available to the project.

5. Start the application:

```powershell
python wsgi.py
```

6. Open <http://127.0.0.1:5000>.

## Tests

```powershell
python -m pytest
```

The normal test suite never calls Gemini. It uses a deterministic fake client so it is fast and
does not spend API quota. The application itself uses the real Gemini integration when an API key
is configured.

## API endpoints

| Method | Endpoint | Source |
|---|---|---|
| GET | `/api/v1/health` | Application |
| GET | `/api/v1/markets/<role>/<location>` | Local sample data |
| GET | `/api/v1/companies/<slug>` | Local sample data |
| POST | `/api/v1/career-matches` | Gemini + local sample data |
| POST | `/api/v1/interview-practice` | Gemini + local sample data |

## Future portal integration

Replace `JsonRepository` with adapters for the WhatJobs database or APIs. Feature services and UI
routes can remain stable because factual data access is isolated from business and AI logic.
