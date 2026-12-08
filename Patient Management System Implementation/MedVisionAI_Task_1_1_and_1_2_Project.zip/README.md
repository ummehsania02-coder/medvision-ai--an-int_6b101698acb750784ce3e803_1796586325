# MedVision AI

MedVision AI is an AI-powered radiology intelligence platform designed to assist radiologists and healthcare professionals in analyzing chest X-ray images, generating structured clinical reports, and monitoring disease progression.

## Development setup

This repository is the Milestone 1 foundation for MedVision AI. It includes a small FastAPI health service, a React/Vite landing page, local environment configuration, and the requirements and architecture report. It is not a complete diagnostic application: patient management, image inference endpoints, report generation, and clinical workflows belong to later tasks.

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

Copy `.env.example` to `.env` before adding local settings. Leave `GOOGLE_API_KEY` empty unless you have a key for a later Gemini integration. Do not commit `.env`, patient information, images, databases, or model cache files.

## Run locally

```powershell
.\start.ps1
```

- Frontend: <http://127.0.0.1:5173>
- API health: <http://127.0.0.1:8000/health>
- API documentation: <http://127.0.0.1:8000/docs>

For separate terminals, start the backend from `backend` with `..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000`, and start the frontend from `frontend` with `npm run dev`.

## Architecture summary

The React/TypeScript client communicates with a FastAPI service. The backend is intended to coordinate validation, authentication, persistence, image preprocessing and model inference. TorchXRayVision DenseNet-121 uses the `densenet121-res224-all` weights for eight configured thoracic findings. SQLite is the local database; PostgreSQL and cloud storage are deployment options. Gemini is an optional external service and needs credentials. All model and generated outputs are decision support only and require qualified clinician review.

See [the Task 1.1 and 1.2 report](docs/MedVisionAI_Task_1_1_and_1_2_Report.docx) for the complete requirements and architecture.
