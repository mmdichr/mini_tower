import sys, os, json
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.db import upsert_program, connect_db # type: ignore

def scan_programs():
    connect_db()
    base_path = "programs"
    for file in os.listdir(base_path):
        if file.endswith(".json"):
            full = os.path.join(base_path, file)
            with open(full, "r") as f:
                try:
                    data = json.load(f)
                    upsert_program(data)
                except Exception as e:
                    print(f"[!] Error in {file}: {e}")

if __name__ == "__main__":
    scan_programs()
