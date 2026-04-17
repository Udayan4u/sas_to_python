from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="SAS to Python Migrator Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import router
from .routers.conversion import router as conversion_router
app.include_router(conversion_router)

# Expose jobs for status endpoint (temporary)
from .routers.conversion import jobs as job_store

@app.get("/health")
def health():
    return {
        "status": "healthy", 
        "model": "llama-3.3-70b-versatile",
        "redis": "disabled (in-memory mode)"
    }

@app.get("/job/{job_id}")
def get_job_status(job_id: str):
    return job_store.get(job_id, {"status": "not_found", "message": "Job not found"})

print("✅ Backend loaded successfully (in-memory job store)")