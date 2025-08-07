import subprocess
from utils.current_time import current_time # type: ignore

def run_command_in_zsh(command, read_line=True):
    try:
        result = subprocess.run(["zsh", "-c", command], capture_output=True, text=True)
        if result.returncode != 0:
            print(f"[{current_time()}]  Error occurred: {result.stderr}")
            return False
        if read_line:
            return result.stdout.splitlines()
        return result.stdout
    except subprocess.CalledProcessError as exc:
        print(f"[{current_time()}]  Status: FAIL, Code: {exc.returncode}, Output: {exc.output}")
        return False

def run_command(command):
    try:
        result = subprocess.run(["zsh", "-c", command], capture_output=True, text=True)
        if result.returncode != 0:
            print(f"[{current_time()}] Error executing command: {command}")
            print(f"[{current_time()}] Error: {result.stderr}")
            return []
        return result.stdout.splitlines()
    except subprocess.CalledProcessError as exc:
        print(f"[{current_time()}] Error: {exc}")
        return []
