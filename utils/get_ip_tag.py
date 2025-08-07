import re
import os
import uuid
import subprocess
from utils.shell import run_command  # type: ignore
from utils.current_time import current_time  # type: ignore

def update_cut_cdn():
    try:
        print(f"[{current_time()}]  Updating cut-cdn...")
        subprocess.run(["go", "install", "github.com/ImAyrix/cut-cdn@latest"], check=True)
        print(f"[{current_time()}]  cut-cdn updated successfully.")
    except Exception as e:
        print(f"[{current_time()}]  Failed to update cut-cdn: {e}")

def is_private_ip(ip):
    if not ip:
        return False

    private_ipv4_pattern = re.compile(
        r"""
        \b
        (?:
            10\.(?:[0-9]{1,3}\.){2}[0-9]{1,3}              |   
            172\.(?:1[6-9]|2[0-9]|3[01])\.(?:[0-9]{1,3}\.){1}[0-9]{1,3}   |   
            192\.168\.(?:[0-9]{1,3}\.){1}[0-9]{1,3}          
        )\b
        """,
        re.VERBOSE,
    )

    return bool(private_ipv4_pattern.match(ip))

def get_ip_tag(ips):
    if not ips:
        print(f"[{current_time()}]  No IPs provided")
        return "error"

    update_cut_cdn()

    temp_dir = os.path.join(os.path.dirname(__file__), "..", "temp")
    os.makedirs(temp_dir, exist_ok=True)

    temp_file = os.path.join(temp_dir, f"ips_{uuid.uuid4().hex}.txt")

    try:
        with open(temp_file, "w") as f:
            for ip in ips:
                f.write(f"{ip}\n")

        command = f"cut-cdn -i {temp_file} --silent"
        print(f"[{current_time()}]  Executing: {command}")

        results = run_command(command)
        print(f"[{current_time()}]  cut-cdn results: {results}, type: {type(results)}")

        if not results:
            print(f"[{current_time()}]  No results from cut-cdn, assuming CDN")
            return "cdn"

        if isinstance(results, (list, str)):
            if len(results) != len(ips):
                print(f"[{current_time()}]  Mismatch in IP count, assuming CDN")
                return "cdn"
        else:
            print(f"[{current_time()}]  Invalid results type, returning error")
            return "error"

        for ip in ips:
            if not is_private_ip(ip):
                print(f"[{current_time()}] Found public IP: {ip}")
                return "public"

        print(f"[{current_time()}] All IPs are private")
        return "private"

    except Exception as e:
        print(f"[{current_time()}] Error in get_ip_tag: {str(e)}")
        return "error"

    finally:
        if os.path.exists(temp_file):
            os.remove(temp_file)
            print(f"[{current_time()}]  Cleaned up temp file: {temp_file}")
