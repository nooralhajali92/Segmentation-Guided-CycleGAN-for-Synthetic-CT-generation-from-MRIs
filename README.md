# Syntho-Scan

A lightweight web app plus FastAPI inference service for the SynthRAD 2023 medical image translation workflow.

## Purpose
- Keep the website UI and API in a clean, GitHub-friendly repository layout.
- Use the public SynthRAD 2023 dataset source as the training and inference data reference.
- Serve the frontend through Express and the model inference through FastAPI.

## Dataset source
The project is intended to work with the public SynthRAD 2023 challenge data:
https://synthrad2023.grand-challenge.org/

## Repository layout
- `app.js` — Express web application and frontend proxy.
- `app.py` — FastAPI image inference service.
- `public/` — static website pages.
- `models.py` and `train.py` — model architecture and training code.

## Local setup

### 1. Python environment
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Node environment
```bash
npm install
```

### 3. Start the API
```bash
uvicorn app:app --reload --port 8001
```

### 4. Start the web app
```bash
node app.js
```

Then open the UI at:
- http://localhost:3000/

## Notes
- The current backend expects trained generator checkpoints such as `no_seg_best_netG_A2B.pth` and `no_seg_best_netG_B2A.pth` to exist in the repo root.
- Generated uploads and temporary images should remain untracked in Git.

## GitHub publishing
Once you have a repository remote ready, run:
```bash
git init
git add .
git commit -m "Initial cleanup and project structure"
git branch -M main
git remote add origin <your-github-repo-url>
git push -u origin main
```

## Acknowledgments
This project builds on the CycleGAN-style training and inference workflow used for the medical image translation task, with the SynthRAD dataset as the intended data source.
