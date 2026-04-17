import streamlit as st
import httpx
import time
import os
from pathlib import Path
from dotenv import load_dotenv
from pyvis.network import Network

# Load .env from root
load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")

st.set_page_config(page_title="SAS → Python Migrator", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #0e1117; color: #fafafa; }
</style>
""", unsafe_allow_html=True)

st.title("🛠️ SAS to Python Migration Tool")
st.caption("Backend: FastAPI | LLM: Groq (llama-3.3-70b-versatile)")

BACKEND_URL = "http://localhost:8000"

# Get API key from .env or session
default_key = os.getenv("GROQ_API_KEY", "")

with st.sidebar:
    st.header("Configuration")
    
    groq_key = st.text_input(
        "Groq API Key (optional)", 
        type="password", 
        value=default_key,
        help="If left empty, the key from .env will be used"
    )
    
    st.header("Project Input")
    input_mode = st.radio("Input Type", ["Local Folder Path", "Upload ZIP"])

    if input_mode == "Local Folder Path":
        project_path = st.text_input(
            "SAS Project Folder Path",
            placeholder=r"D:\SAS_Projects\MyProject",
            help="Use forward slashes / or double backslashes \\ on Windows"
        )
    else:
        uploaded_file = st.file_uploader("Upload SAS Project as ZIP", type=["zip"])

col1, col2 = st.columns([3, 2])

with col1:
    if st.button("🚀 Start Conversion", type="primary", use_container_width=True):
        api_key_to_use = groq_key.strip() if groq_key.strip() else default_key
        
        if not api_key_to_use:
            st.error("❌ No Groq API Key found. Please provide one or set GROQ_API_KEY in .env")
            st.stop()

        if input_mode == "Local Folder Path" and not project_path.strip():
            st.error("❌ Please provide a valid project folder path")
            st.stop()

        with st.spinner("Queuing job..."):
            try:
                response = httpx.post(
                    f"{BACKEND_URL}/api/start-conversion",
                    data={"project_path": project_path.strip()} if input_mode == "Local Folder Path" else {},
                    timeout=20
                )

                if response.status_code == 200:
                    data = response.json()
                    job_id = data.get("job_id")
                    if job_id:
                        st.session_state.current_job = job_id
                        st.success(f"✅ Job started! **Job ID:** `{job_id}`")
                        st.info(f"Using Groq key: {'Provided' if groq_key.strip() else 'from .env'}")
                    else:
                        st.error("❌ Backend did not return a job_id")
                else:
                    st.error(f"❌ Backend error: {response.status_code} - {response.text}")
            except Exception as e:
                st.error(f"❌ Request failed: {e}")

# ==================== LIVE MONITORING ====================
if "current_job" in st.session_state:
    job_id = st.session_state.current_job
    st.subheader(f"📡 Monitoring Job: `{job_id}`")
    
    status_placeholder = st.empty()
    log_expander = st.expander("Live Logs", expanded=True)

    while True:
        try:
            resp = httpx.get(f"{BACKEND_URL}/job/{job_id}", timeout=10)
            if resp.status_code == 200:
                status = resp.json()
                
                status_placeholder.info(f"""
                **Status:** `{status.get('status', 'unknown').upper()}`  
                **Progress:** `{status.get('progress', 0):.1f}%`  
                **Message:** {status.get('message', 'No message')}
                """)

                if status.get('logs'):
                    log_expander.code("\n".join(status['logs'][-20:]), language="text")

                # Clean success / error handling
                if status.get('status') in ["completed", "failed", "killed"]:
                    if status.get('status') == "completed":
                        st.success("🎉 Translation completed successfully!")
                        if "scan_result" in status:
                            scan = status["scan_result"]
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Files Scanned", scan.get("total_files", 0))
                                st.metric("Macros Detected", scan.get("total_macros", 0))
                            with col2:
                                st.metric("Groq Calls", status.get("groq_calls", 0))
                                st.metric("Output Files", status.get("translated_count", 0))
                            with col3:
                                st.metric("Input Tokens", status.get("input_tokens", 0))
                                st.metric("Output Tokens", status.get("output_tokens", 0))
                        # Simple graph visualization (text for now)
                        if "groq_usage" in status:
                            usage = status["groq_usage"]
                            st.info(f"""
                            **API Usage:**
                            - Calls: {usage.get('groq_calls', 0)}
                            - Input tokens: {usage.get('input_tokens', 0)}
                            - Output tokens: {usage.get('output_tokens', 0)}
                            """)
                        # Download ZIP Button
                        if "output_path" in status:
                            st.info(f"Output saved to: `{status['output_path']}`")
                        if "zip_base64" in status and status["zip_base64"]:
                            import base64
                            zip_bytes = base64.b64decode(status["zip_base64"])
                            st.download_button(
                                label="📥 Download Complete Translated Project as ZIP",
                                data=zip_bytes,
                                file_name=f"translated_project_{job_id[:8]}.zip",
                                mime="application/zip",
                                use_container_width=False
                            )
                        # Interactive Dependency Graph
                        if "graph_data" in status and status["graph_data"].get("nodes"):
                            st.subheader("📊 Dependency Graph")
                            graph_data = status["graph_data"]
                            # Simple HTML-based Pyvis graph
                            try:
                                net = Network(height="600px", width="100%", directed=True, bgcolor="#0e1117", font_color="white")
                                for node in graph_data["nodes"]:
                                    net.add_node(node["id"],label=node["label"],title=node.get("title", node["id"]),color=node.get("color", "#4CAF50"))
                                for edge in graph_data["edges"]:
                                    net.add_edge(edge["from"], edge["to"], label=edge.get("label", ""))
                                net.save_graph("temp_graph.html")
                                with open("temp_graph.html", "r", encoding="utf-8") as f:
                                    st.iframe(f.read(), height=600)
                            except Exception as e:
                                st.warning(f"Could not render interactive graph: {e}")
                                st.write(f"**Nodes:** {len(graph_data.get('nodes', []))} | **Edges:** {len(graph_data.get('edges', []))}")

                        st.balloons()
                    else:
                        st.error(f"Job {status.get('status')}")
                    break
        except Exception as e:
            status_placeholder.warning(f"⚠️ Could not fetch status: {str(e)[:80]}")

        time.sleep(2)