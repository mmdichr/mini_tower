from utils.shell import run_command # type: ignore

def run_subfinder(domain):
    command = f"subfinder -d {domain} -silent"
    print(f"Executing: {command}")
    result = run_command(command)
    return result
