# One-line backend start (from root):
cd backend; .\venv\Scripts\Activate.ps1; uvicorn app.main:app --reload

# One-line frontend start (from root):
cd frontend; npm run dev

# Check Docker containers:
docker ps

# View logs:
docker-compose logs -f