#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from database.db import connect_db, get_all_programs # type: ignore
from utils.current_time import current_time # type: ignore
from utils.shell import run_command

def run_ns_all():
    connect_db()
    
    programs = get_all_programs()
    
    if not programs:
        print(f"[{current_time()}] No programs found in database. Check your DB!")
        sys.exit(1)
    
    for program in programs:
        print(f"[{current_time()}] Starting name resolution for program: {program.name}")
        for domain in program.scope:
            print(f"[{current_time()}] Running name resolution for domain: {domain}")
            ns_script = os.path.join(os.path.dirname(__file__), "tools", "watch_ns.py")
            command = f"python3 {ns_script}"
            run_command(command)
    
    print(f"[{current_time()}] All programs and scopes processed!")

if __name__ == "__main__":
    run_ns_all()
