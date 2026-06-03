import subprocess
import sys
import time
import os

def run():
    print("=" * 60)
    print("          STARTING SERVICENOW UI & FEATURE CLONE")
    print("=" * 60)
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    backend_path = os.path.join(base_dir, "backend", "app.py")
    frontend_path = os.path.join(base_dir, "frontend", "app.py")
    
    # 1. Launch Flask Backend
    print("\n[1/2] Launching Flask Backend REST API (Port 5000)...")
    backend_proc = subprocess.Popen(
        [sys.executable, backend_path],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        shell=False
    )
    
    # Allow time for DB load and Flask startup
    time.sleep(3)
    
    # Check if backend successfully started
    if backend_proc.poll() is not None:
        print("❌ Error: Flask backend failed to start. Diagnostics:")
        out, _ = backend_proc.communicate()
        print(out)
        sys.exit(1)
    
    print("✅ Flask Backend is online and running.")
    
    # 2. Launch Streamlit Frontend
    print("\n[2/2] Launching Streamlit UI Polaris Frontend (Port 8501)...")
    frontend_proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", frontend_path],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        shell=False
    )
    
    time.sleep(2)
    
    if frontend_proc.poll() is not None:
        print("❌ Error: Streamlit frontend failed to start. Diagnostics:")
        out, _ = frontend_proc.communicate()
        print(out)
        backend_proc.terminate()
        sys.exit(1)
        
    print("✅ Streamlit Frontend is online and running.")
    print("\n" + "=" * 60)
    print("🚀 SERVICENOW CLONE READY!")
    print("👉 ACCESS THE APP: http://localhost:8501")
    print("👉 FLASK API ENDPOINT: http://localhost:5000/api/incidents")
    print("=" * 60)
    print("\nMonitoring active logs... Press Ctrl+C to terminate both servers.")
    print("-" * 60)
    
    try:
        while True:
            # Check server states
            if backend_proc.poll() is not None:
                print("\n⚠️ Alert: Flask Backend server terminated.")
                break
            if frontend_proc.poll() is not None:
                print("\n⚠️ Alert: Streamlit Frontend server terminated.")
                break
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n[System] Shutdown signal received.")
    finally:
        print("[System] Terminating support servers...")
        backend_proc.terminate()
        frontend_proc.terminate()
        
        # Wait for complete cleanup
        backend_proc.wait()
        frontend_proc.wait()
        print("👋 Services successfully stopped. Have a nice day!")

if __name__ == "__main__":
    run()
