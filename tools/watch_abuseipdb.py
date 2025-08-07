#!/usr/bin/env python3
import sys
import os
import re
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.db import connect_db, upsert_subdomain, get_all_programs # type: ignore
from utils.shell import run_command # type: ignore
from utils.current_time import current_time  # type: ignore

def run_abuseipdb(domain):
    command = (
        f'curl -s "https://www.abuseipdb.com/whois/{domain}" '
        '-H "user-agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 '
        '(KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36" '
        '-b "abuseipdb_session=YOUR-SESSION" | '
        'grep -E "<li>\\w.*</li>" | '
        'sed -E "s/<\\/?li>//g" | '
        f'sed "s|$|.{domain}|"'
    )
    print(f"Executing: {command}")
    result = run_command(command)
    return result if result else []

def run_all_tools(domain, program):
    print(f"[{current_time()}]  Running AbuseIPDB for domain: {domain} (Program: {program.name})")
    
    subs = run_abuseipdb(domain)
    for sub in subs:
        if re.search(r"\.\s*" + re.escape(domain), sub, re.IGNORECASE):
            upsert_subdomain(program.name, sub.strip(), "abuseipdb")
            print(f"[{current_time()}]  Found subdomain: {sub.strip()} (via abuseipdb)")
    
    print(f"[{current_time()}]  AbuseIPDB done for {domain}")

if __name__ == "__main__":
    connect_db()
    
    programs = get_all_programs()
    
    if not programs:
        print(" No programs found in database. Check your DB!")
        sys.exit(1)
    
    for program in programs:
        print(f"[{current_time()}] Starting enumeration for program: {program.name}")
        scopes = program.scope
        
        for scope in scopes:
            run_all_tools(scope, program)
    
    print(f"[{current_time()}]  All programs and scopes processed!")