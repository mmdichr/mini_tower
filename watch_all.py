#!/usr/bin/env python3
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.db import connect_db, upsert_subdomain, get_all_programs # type: ignore
from tools import watch_subfinder, watch_abuseipdb, watch_crtsh, watch_gau, watch_wayback 
from utils.current_time import current_time  # type: ignore
def run_all_tools(domain, program):
    
    subs_sf = watch_subfinder.run_subfinder(domain)
    for sub in subs_sf:
        if domain in sub:
            upsert_subdomain(program.name, sub, "subfinder")
    
    subs_abuse = watch_abuseipdb.run_abuseipdb(domain)
    for sub in subs_abuse:
        if domain in sub:
            upsert_subdomain(program.name, sub.strip(), "abuseipdb")

    subs_crtsh = watch_crtsh.run_crtsh(domain)
    for sub in subs_crtsh:
        if domain in sub:
            upsert_subdomain(program.name, sub.strip(), "crtsh")

    subs_gau = watch_gau.run_gau(domain)
    for sub in subs_gau:
        if domain in sub:
            upsert_subdomain(program.name, sub.strip(), "gau")          
    

    subs_wayback = watch_wayback.run_wayback(domain)
    for sub in subs_wayback:
        if domain in sub:
            upsert_subdomain(program.name, sub.strip(), "wayback")        



if __name__ == "__main__":
    connect_db()
    
    programs = get_all_programs()
    
    if not programs:
        print(" No programs found in database. Check your DB!")
        sys.exit(1)
    for program in programs:
        print(f"[{current_time()}]  Starting enumeration for program: {program.name}")
        scopes = program.scope  
        for scope in scopes:
            run_all_tools(scope, program)
    
    print(f"[{current_time()}]  All programs and scopes processed!")