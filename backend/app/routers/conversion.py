from fastapi import APIRouter, Form, File, UploadFile, BackgroundTasks
import uuid
import json
from datetime import datetime
from pathlib import Path
from ..models import JobStatus
from ..core.scanner import scanner
from ..core.translator import translator
import zipfile
import io
import base64
from pathlib import Path

router = APIRouter(prefix="/api", tags=["conversion"])

# In-memory job store
jobs = {}

def create_zip_from_folder(folder_path: Path) -> str:
    """Create ZIP and return base64 string (safe for JSON)"""
    if not folder_path.exists():
        return ""
    
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for file_path in folder_path.rglob("*"):
            if file_path.is_file():
                arcname = file_path.relative_to(folder_path)
                zip_file.write(file_path, arcname)
    
    zip_buffer.seek(0)
    return base64.b64encode(zip_buffer.getvalue()).decode('utf-8')

def process_job(job_id: str, project_path: str):
    """Clean Phase 2 with ZIP download support"""
    try:
        def update(progress: float, message: str):
            if job_id not in jobs:
                jobs[job_id] = {"logs": []}
            data = jobs[job_id]
            timestamp = datetime.now().strftime('%H:%M:%S')
            data.setdefault("logs", []).append(f"[{timestamp}] {message}")
            data.update({
                "status": "running",
                "progress": progress,
                "message": message
            })

        update(10.0, "Starting translation...")

        scan_result = scanner.scan_folder(project_path)
        if "error" in scan_result:
            update(100.0, f"Scan failed: {scan_result['error']}")
            jobs[job_id]["status"] = "failed"
            return

        update(40.0, f"Found {scan_result.get('total_files', 0)} SAS files")

        # Create output directory
        output_dir = Path("../outputs") / job_id
        output_dir.mkdir(parents=True, exist_ok=True)

        # Create basic package files
        (output_dir / "__init__.py").touch()
        (output_dir / "requirements.txt").write_text("pandas\nnumpy\n", encoding="utf-8")

        translated_count = 0

        for file_info in scan_result.get("files", []):
            filename = file_info.get("filename")
            full_path = file_info.get("full_path")

            if not full_path:
                continue

            update(60.0, f"Translating {filename}...")

            try:
                content = Path(full_path).read_text(encoding="utf-8", errors="ignore")
                result = translator.translate_file(content, filename)
                
                py_filename = filename.replace(".sas", ".py")
                py_file = output_dir / py_filename
                py_file.write_text(result["code"], encoding="utf-8")

                translated_count += 1
                update(75.0, f"✓ Saved {py_filename}")

            except Exception as e:
                update(75.0, f"✗ Failed {filename}: {str(e)}")

        # Create ZIP for download (base64 encoded)
        zip_base64 = create_zip_from_folder(output_dir)

        update(100.0, f"Translation completed - {translated_count} files converted")

        jobs[job_id] = {
            "status": "completed",
            "progress": 100.0,
            "message": f"Successfully translated {translated_count} files",
            "logs": jobs[job_id]["logs"] + [f"[{datetime.now().strftime('%H:%M:%S')}] Output folder: {output_dir}"],
            "scan_result": scan_result,
            "output_path": str(output_dir),
            "translated_count": translated_count,
            "groq_calls": translator.groq_call_count,
            "input_tokens": translator.total_input_tokens,
            "output_tokens": translator.total_output_tokens,
            "graph_data": scanner.get_graph_data(),
            "zip_base64": zip_base64   # Safe for JSON
        }

    except Exception as e:
        if job_id in jobs:
            jobs[job_id] = {
                "status": "failed",
                "message": str(e),
                "logs": jobs[job_id].get("logs", []) + [f"Error: {str(e)}"]
            }

@router.post("/start-conversion")
async def start_conversion(project_path: str = Form(None)):
    job_id = str(uuid.uuid4())
    
    initial = {
        "job_id": job_id,
        "status": "running",
        "progress": 5.0,
        "message": "Job started",
        "logs": [f"[{datetime.now().strftime('%H:%M:%S')}] Job created"]
    }
    jobs[job_id] = initial

    # Run scan in background (using simple thread for now)
    import threading
    thread = threading.Thread(target=process_job, args=(job_id, project_path))
    thread.daemon = True
    thread.start()

    return {"job_id": job_id}