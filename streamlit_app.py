"""
Streamlit Community Cloud Deployment Entrypoint.
Redirects to dashboard/app.py.
"""

import sys
import os

# Insert workspace root and dashboard into Python path
root_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, root_dir)
sys.path.insert(0, os.path.join(root_dir, "dashboard"))

# Read and execute the main app code in the current global context
app_path = os.path.join(root_dir, "dashboard", "app.py")
with open(app_path, "r", encoding="utf-8") as f:
    code = compile(f.read(), "app.py", "exec")
    exec(code, globals())
