#!/usr/bin/env python3
import sys
import os
import json
import uuid

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.db import connect_db, get_all_programs, upsert_lives, get_subdomains # type: ignore
from utils.shell import run_command # type: ignore
from utils.current_time import current_time # type: ignore
from utils.get_ip_tag import get_ip_tag # type: ignore

# tools/watch_ns.py

def run_dnsx(subdomains, domain):
    if not subdomains:
        print(f"[{current_time()}]  No subdomains to process for {domain}")
        return []

    temp_dir = os.path.join(os.path.dirname(__file__), "..", "temp")
    os.makedirs(temp_dir, exist_ok=True)

    temp_file = os.path.join(temp_dir, f"subdomains_{uuid.uuid4().hex}.txt")
    
    try:
        with open(temp_file, "w") as f:
            for sub in subdomains:
                f.write(f"{sub}\n")
                
        command = (
            f"dnsx -l {temp_file} -silent -a -cname -j "
            f"-rl 30 -t 10 "
            f"-r 8.8.4.4,129.250.35.251,208.67.222.222"
        )
        
        print(f"[{current_time()}] Executing: {command}")
        
        results = run_command(command)
        if not results:
            print(f"[{current_time()}] No results from dnsx for {domain}")
            return []
        
        parsed_results = []
        for result in results:
            try:
                parsed_results.append(json.loads(result))
            except json.JSONDecodeError:
                print(f"[{current_time()}] Invalid JSON from dnsx: {result}")
        
        return parsed_results
    
    finally:
        if os.path.exists(temp_file):
            os.remove(temp_file)
            print(f"[{current_time()}] Cleaned up temp file: {temp_file}")


def run_all_tools(domain, program):
    print(f"[{current_time()}] Running dnsx for domain: {domain} (Program: {program.name})")
    
    obj_subs = get_subdomains(scope=domain)
    if not obj_subs:
        print(f"[{current_time()}] No subdomains found for {domain}")
        return
    
    results = run_dnsx([obj_sub.subdomain for obj_sub in obj_subs], domain)
    for result in results:
        tag = get_ip_tag(result.get("a", []))
        upsert_lives(
            domain=domain,
            subdomain=result.get("host"),
            ips=result.get("a", []),
            tag=tag
        )
        print(f"[{current_time()}] Processed live subdomain: {result.get('host')}")
    
    print(f"[{current_time()}] dnsx done for {domain}")

if __name__ == "__main__":
    connect_db()    
    programs = get_all_programs()
    
    if not programs:
        print(f"[{current_time()}] No programs found in database. Check your DB!")
        sys.exit(1)
    
    for program in programs:
        print(f"[{current_time()}] Starting enumeration for program: {program.name}")
        scopes = program.scope
        
        for scope in scopes:
            run_all_tools(scope, program)
    
    print(f"[{current_time()}] All programs and scopes processed!")
