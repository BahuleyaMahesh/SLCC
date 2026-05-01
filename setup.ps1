Write-Host "========================================================" -ForegroundColor Cyan
Write-Host " Starting AI-Driven Biosafety System Setup & Execution" -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan

# Check if .env exists
if (-Not (Test-Path ".env")) {
    Write-Host "Creating .env from .env.example..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "PLEASE EDIT .env AND ADD YOUR GROQ API KEY BEFORE CONTINUING!" -ForegroundColor Red
    Pause
}

# 1. Setup Backend
Write-Host "`n[1/4] Setting up Python Backend..." -ForegroundColor Green
cd backend
if (-Not (Test-Path "venv")) {
    Write-Host "Creating Virtual Environment..."
    python -m venv venv
}
.\venv\Scripts\activate
Write-Host "Installing Python Dependencies..."
pip install -r requirements.txt
cd ..

# 2. Setup Frontend
Write-Host "`n[2/4] Setting up React Frontend..." -ForegroundColor Green
cd frontend
Write-Host "Installing NPM Packages..."
npm install
cd ..

# 3. Start Backend
Write-Host "`n[3/4] Starting FastAPI Backend (Background)..." -ForegroundColor Green
Start-Process -NoNewWindow -FilePath "powershell" -ArgumentList "-NoProfile -Command `"cd backend; .\venv\Scripts\activate; uvicorn main:app --reload --host 0.0.0.0 --port 8000`""
Start-Sleep -Seconds 3

# 4. Start Frontend
Write-Host "`n[4/4] Starting React Frontend..." -ForegroundColor Green
cd frontend
npm run dev
cd ..

Write-Host "`nAll services started!" -ForegroundColor Cyan
Write-Host "Backend API: http://localhost:8000"
Write-Host "Frontend Dashboard: http://localhost:5173"
