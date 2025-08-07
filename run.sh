#!/bin/bash


#!/bin/bash

cat << 'EOF'
███╗   ███╗███╗███╗   ██╗██╗████████╗ ██████╗ ██╗    ██╗███████╗██████╗ 
████╗ ████║███║████╗  ██║██║╚══██╔══╝██╔═══██╗██║    ██║██╔════╝██╔══██╗
██╔████╔██║███║██╔██╗ ██║██║   ██║   ██║   ██║██║ █╗ ██║█████╗  ██████╔╝
██║╚██╔╝██║███║██║╚██╗██║██║   ██║   ██║   ██║██║███╗██║██╔══╝  ██╔══██╗
██║ ╚═╝ ██║███║██║ ╚████║██║   ██║   ╚██████╔╝╚███╔███╔╝███████╗██║  ██║
╚═╝     ╚═╝╚══╝╚═╝  ╚═══╝╚═╝   ╚═╝    ╚═════╝  ╚══╝╚══╝ ╚══════╝╚═╝  ╚═╝
                           code by - mmdichr
EOF



start_time=$(date +%s)

cd /root/mini_tower || exit

run_script() {
    script=$1
    echo "[+] Running: $script"
    python3 "$script"
    status=$?
    if [ $status -ne 0 ]; then
        echo "[-] Error while executing $script (exit code $status)"
        exit $status
    fi
    echo "[✓] Successfully executed: $script"
}

run_script tools/watch_programs.py
run_script watch_all.py
run_script watch_ns_all.py
run_script watch_http_all.py

