# MedVision AI

MedVision AI is an AI-powered radiology intelligence platform designed to assist radiologists and healthcare professionals in analyzing chest X-ray images, generating structured clinical reports, and monitoring disease progression.

## Development setup

This repository includes the Milestone 1 development foundation and Task 2.1 patient management. The patient registry supports authenticated create, read, update, search, filter, and administrator-only delete operations. Imaging inference, report generation, and triage routes remain later tasks.

## Requirements

- Windows 10/11 (64-bit)
- Python 3.11 or newer; Python 3.12 is recommended for the included PyTorch stack
- Node.js 24 LTS with npm
- Internet access for package installation and the first model-weight download
- Optional Google Gemini API key for later generative-AI integration

Install Python from [python.org](https://www.python.org/downloads/windows/) and Node.js 24 LTS from [nodejs.org](https://nodejs.org/en/download). In PowerShell, verify with `py --version`, `node --version`, and `npm --version`. The setup script uses the Windows system certificate store for Node-based package downloads and keeps TLS verification enabled.

## Setup

From this project directory, run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\setup.ps1
```

To fetch and cache the DenseNet-121 weights during setup, run `.\setup.ps1 -DownloadModelWeights` instead. TorchXRayVision stores the model cache under `.cache/torchxrayvision` by default; set `MEDVISION_MODEL_CACHE` in `.env` to choose another local directory.

Copy `.env.example` to `.env` before adding local settings. Registration creates a healthcare-professional account. To enable administrator-only patient deletion, set both `MEDVISION_BOOTSTRAP_ADMIN_EMAIL` and `MEDVISION_BOOTSTRAP_ADMIN_PASSWORD` in `.env` before the first API start; the password must be at least 8 characters. Set a long random `JWT_SECRET_KEY` in `.env` if you want login sessions to survive API restarts. Leave the Google API key blank unless you have a key for a later Gemini integration. Do not commit `.env`, patient information, images, databases, or model cache files.

## Run locally

```powershell
.\start.ps1
```

- Frontend: <http://127.0.0.1:5173>
- API health: <http://127.0.0.1:8000/health>
- API documentation: <http://127.0.0.1:8000/docs>
- Patient registry: <http://127.0.0.1:5173/patients>

For separate terminals, start the backend from `backend` with `.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000`, and start the frontend from `frontend` with `npm run dev` or `pnpm run dev`.

### Task 2.1 API

- `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/me`, and `PUT /api/auth/profile` manage local clinician sessions.
- `GET /api/patients` supports `search`, `gender`, `blood_group`, `skip`, and `limit`; `POST /api/patients` creates a record.
- `GET` and `PUT /api/patients/{id}` retrieve and update a record. `DELETE /api/patients/{id}` is restricted to the admin role.
- The frontend proxies `/api` to FastAPI and sends the bearer token from its local session context.

This is a local development implementation. Use synthetic data; it is not validated or configured for production clinical use.

## Architecture summary

The React/TypeScript client communicates with a FastAPI service. The backend is intended to coordinate validation, authentication, persistence, image preprocessing and model inference. TorchXRayVision DenseNet-121 uses the `densenet121-res224-all` weights for eight configured thoracic findings. SQLite is the local database; PostgreSQL and cloud storage are deployment options. Gemini is an optional external service and needs credentials. All model and generated outputs are decision support only and require qualified clinician review.

See [the Task 1.1 and 1.2 report](docs/MedVisionAI_Task_1_1_and_1_2_Report.docx) for the complete requirements and architecture.
