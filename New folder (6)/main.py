import os
import sys
import subprocess

if __name__ == "__main__":
    # Adds the project root to the python path so absolute imports work
    sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
    
    app_path = os.path.join(os.path.dirname(__file__), "ui", "app.py")
    subprocess.run(["streamlit", "run", app_path])
