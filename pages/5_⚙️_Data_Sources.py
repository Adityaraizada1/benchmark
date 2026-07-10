import sys
import os

# Set up paths relative to this wrapper file
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, root_dir)
sys.path.insert(0, os.path.join(root_dir, "dashboard"))

target_page = os.path.join(root_dir, "dashboard", "pages", "5_⚙️_Data_Sources.py")
with open(target_page, "r", encoding="utf-8") as f:
    exec(compile(f.read(), "5_⚙️_Data_Sources.py", "exec"), globals())
