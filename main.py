import os
import subprocess
import sys

def main():
    print("Starting AI Data & Document Insights Dashboard...")
    python_exe = sys.executable
    # Locate streamlit executable inside the same folder as python.exe (e.g. .venv/Scripts)
    streamlit_exe = os.path.join(os.path.dirname(python_exe), "streamlit")
    
    # Try with .exe extension for Windows
    if os.path.exists(streamlit_exe + ".exe"):
        streamlit_exe = streamlit_exe + ".exe"
        
    if os.path.exists(streamlit_exe):
        cmd = [streamlit_exe, "run", "app.py"]
    else:
        cmd = [sys.executable, "-m", "streamlit", "run", "app.py"]
        
    print(f"Executing: {' '.join(cmd)}")
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\nDashboard stopped by user.")
    except Exception as e:
        print(f"Error starting Streamlit: {e}")
        print("Please try running manually: streamlit run app.py")

if __name__ == "__main__":
    main()

