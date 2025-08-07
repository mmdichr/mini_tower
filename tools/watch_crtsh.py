#!/usr/bin/env python3
import sys
import os
import re
import time
import psycopg2

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.db import connect_db, upsert_subdomain, get_all_programs # type: ignore
from utils.current_time import current_time   # type: ignore

def run_crtsh(domain, retries=3, delay=2):
    db_params = {
        "dbname": "certwatch",
        "user": "guest",
        "password": "",  
        "host": "crt.sh",
        "port": 5432,
    }

    query = """
    SELECT ci.NAME_VALUE
    FROM certificate_and_identities ci
    WHERE plainto_tsquery('certwatch', %s) @@ identities(ci.CERTIFICATE)
    """

    for attempt in range(retries):
        connection = None
        cursor = None
        try:
            print(f"Executing crt.sh query for {domain} (Attempt {attempt + 1})")
            connection = psycopg2.connect(**db_params)
            connection.autocommit = True

            cursor = connection.cursor()
            cursor.execute(query, (domain,))
            results = cursor.fetchall()

            processed_results = set()
            for row in results:
                name_value = row[0].strip()
                if (
                    re.search(r"\.\s*" + re.escape(domain), name_value, re.IGNORECASE)
                    and "*" not in name_value
                ):
                    processed_results.add(name_value.lower())

            return list(processed_results) if processed_results else []

        except psycopg2.Error as e:
            print(f"[{current_time()}]  Database error on attempt {attempt + 1}: {e}")
            time.sleep(delay)  
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    print(f"[{current_time()}] All retry attempts failed for {domain}")
    return []

def run_all_tools(domain, program):
    print(f"[{current_time()}]  Running crt.sh for domain: {domain} (Program: {program.name})")
    
    subs = run_crtsh(domain)
    for sub in subs:
        if re.search(r"\.\s*" + re.escape(domain), sub, re.IGNORECASE):
            upsert_subdomain(program.name, sub.strip(), "crtsh")
            print(f"[{current_time()}] Found subdomain: {sub.strip()} (via crtsh)")
    
    print(f"[{current_time()}] crt.sh done for {domain}")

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
    
    print(f"[{current_time()}] All programs and scopes processed!")