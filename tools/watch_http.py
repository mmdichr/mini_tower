#!/usr/bin/env python3
import sys
import os
import json
import uuid

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.db import connect_db, get_lives, upsert_http, get_all_programs # type: ignore
from utils.shell import run_command # type: ignore
from utils.current_time import current_time # type: ignore

def run_httpx(subdomains, domain):
    if not subdomains:
        print(f"[{current_time()}] No subdomains to process for {domain}")
        return []

    temp_dir = os.path.join(os.path.dirname(__file__), "..", "temp")
    os.makedirs(temp_dir, exist_ok=True)

    temp_file = os.path.join(temp_dir, f"subdomains_{uuid.uuid4().hex}.txt")
    
    try:
        with open(temp_file, "w") as f:
            for sub in subdomains:
                f.write(f"{sub}\n")
        
        command = (
            f"httpx -l {temp_file} -silent -json -favicon -fhr -tech-detect -irh -include-chain "
            f"-timeout 3 -retries 1 -threads 5 -rate-limit 4 -ports 443 -extract-fqdn "
            f"-H 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:108.0) Gecko/20100101 Firefox/108.0' "
            f"-H 'Referer: https://{domain}'"
        )
        print(f"[{current_time()}] Executing: {command}")
        
        result = run_command(command)
        if not result:
            print(f"[{current_time()}] No results from httpx for {domain}")
            return []
        
        responses = []
        for r in result:
            try:
                responses.append(json.loads(r))
            except json.JSONDecodeError:
                print(f"[{current_time()}] Invalid JSON from httpx: {r}")
        
        return responses
    
    finally:
        if os.path.exists(temp_file):
            os.remove(temp_file)
            print(f"[{current_time()}] Cleaned up temp file: {temp_file}")

def run_all_tools(domain, program):
    print(f"[{current_time()}] Running httpx for domain: {domain} (Program: {program.name})")
    
    obj_lives = get_lives(scope=domain, tag="public")
    if not obj_lives:
        print(f"[{current_time()}] No live subdomains with tag=public found for {domain}")
        return
    
    subdomains = [obj.subdomain for obj in obj_lives]
    results = run_httpx(subdomains, domain)
    for obj in results:
        http = {
            "subdomain": obj.get("input"),
            "scope": domain,
            "ips": obj.get("a", []),
            "tech": obj.get("tech", []),
            "title": obj.get("title", ""),
            "status_code": str(obj.get("status_code", "")),
            "headers": obj.get("header", {}),
            "url": obj.get("url", ""),
            "final_url": obj.get("final_url", ""),
            "favicon": obj.get("favicon", ""),
        }
        upsert_http(**http)
        print(f"[{current_time()}] Processed HTTP service: {http['subdomain']}")
    
    print(f"[{current_time()}] httpx done for {domain}")

if __name__ == "__main__":
    connect_db()
    
    programs = get_all_programs()
    
    if not programs:
        print(f"[{current_time()}] No programs found in database. Check your DB!")
        sys.exit(1)
    
    for program in programs:
        print(f"[{current_time()}] Starting HTTP service discovery for program: {program.name}")
        scopes = program.scope
        
        for scope in scopes:
            run_all_tools(scope, program)
    
    print(f"[{current_time()}] All programs and scopes processed!")
