from celery import shared_task
import redis
import json
from datetime import datetime
from ..llm.client import groq_client  # Ready for future use

redis_client = redis.Redis.from_url("redis://redis:6379/0", decode_responses=True)

@shared_task
def run_conversion(job_id: str, project_path: str = None):
    def update_progress(progress: float, message: str):
        data = json.loads(redis_client.get(f"job:{job_id}") or "{}")
        timestamp = datetime.utcnow().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        logs = data.get("logs", [])
        logs.append(log_entry)
        
        data.update({
            "progress": progress,
            "message": message,
            "logs": logs,
            "status": "running"
        })
        redis_client.set(f"job:{job_id}", json.dumps(data))

    try:
        update_progress(5.0, "Job started - Initializing...")
        # Phase 1+ code will go here
        update_progress(100.0, "Skeleton conversion completed successfully")
        
        final_data = json.loads(redis_client.get(f"job:{job_id}") or "{}")
        final_data.update({
            "status": "completed",
            "progress": 100.0,
            "completed_at": datetime.utcnow().isoformat()
        })
        redis_client.set(f"job:{job_id}", json.dumps(final_data))
        
    except Exception as e:
        error_data = json.loads(redis_client.get(f"job:{job_id}") or "{}")
        error_data.update({
            "status": "failed",
            "message": str(e),
            "completed_at": datetime.utcnow().isoformat()
        })
        redis_client.set(f"job:{job_id}", json.dumps(error_data))
        raise