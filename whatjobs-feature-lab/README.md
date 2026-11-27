# WhatJobs AI Feature Lab

A production-style Flask prototype demonstrating AI-powered features that could be integrated into the WhatJobs platform.

The application currently uses realistic local sample data for jobs, companies, salaries, and market information. Gemini powers career recommendations, interview preparation, and contextual career conversations.

> This is a development prototype. It is not currently connected to the production WhatJobs database, internal APIs, or MCP servers.

## Features

### 1. Local Job Market Explorer

Explore the employment market for a selected role and location.

It displays:

- Total matching jobs
- Average salary
- Minimum and maximum salary
- Market demand
- Top hiring companies
- Related roles
- Current job listings
- Apply on WhatJobs buttons

### 2. Company Job Hubs

View a company profile and its available opportunities.

It includes:

- Verified company information
- Industry and headquarters
- Company description
- Current job listings
- Available roles and locations
- Salary ranges
- Apply on WhatJobs buttons

### 3. AI Career Matcher

Receive personalized career recommendations based on experience, skills, location, and resume content.

It provides:

- Between 1 and 5 suitable career recommendations
- Career match scores
- Suitability explanations
- Transferable skills
- Missing skills
- Salary information
- Relevant job listings

Supported resume formats:

- PDF
- DOCX
- TXT

Resume files are processed in memory and are not permanently stored by the prototype.

### 4. Interview Questions and Live Practice

Prepare for interviews using role-specific Gemini guidance.

It supports:

- Profile-based interview questions
- Answer guidance
- Sample answers
- Skills assessed
- Mock interview conversations
- Answer review
- Follow-up questions
- Job-search and salary questions
- Context-aware live Gemini chat

## Technology Stack

### Backend

- Python 3.11+
- Flask
- Pydantic
- Jinja2
- Google GenAI SDK

### AI

- Gemini 2.5 Flash-Lite
- Structured JSON responses
- Prompt-based career matching
- Contextual interview coaching

### Frontend

- HTML5
- Custom CSS
- Vanilla JavaScript
- Fetch API
- Responsive WhatJobs-style interface

### Data

- Local JSON fixtures
- Sample jobs
- Sample companies
- Salary records
- Market statistics
- Interview content

### Resume Processing

- `pypdf` for PDF extraction
- `python-docx` for DOCX extraction
- Native TXT processing

### Testing and Quality

- Pytest
- Ruff
- JavaScript syntax validation
- Pydantic request and response validation

## Project Structure

```text
whatjobs-ai-feature-lab/
├── data/
│   └── fixtures/
│       ├── companies.json
│       ├── interview_questions.json
│       ├── jobs.json
│       ├── market_statistics.json
│       └── salaries.json
│
├── src/
│   └── whatjobs_features/
│       ├── features/
│       │   ├── career_matcher.py
│       │   ├── company_hubs.py
│       │   ├── interview_practice.py
│       │   └── local_markets.py
│       │
│       ├── integrations/
│       │   ├── gemini.py
│       │   └── resume_parser.py
│       │
│       ├── static/
│       ├── templates/
│       ├── api.py
│       ├── config.py
│       ├── errors.py
│       ├── repositories.py
│       ├── schemas.py
│       └── web.py
│
├── tests/
├── .env.example
├── pyproject.toml
├── run_latest.ps1
├── wsgi.py
└── README.md
