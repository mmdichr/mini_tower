# `mini_tower v1.0.0`

**Subdomain Monitoring & Change Detection Tool for Red Teamers & Bug Bounty Hunters**

---

##  Features

-  **Subdomain enumeration** from:
  - `subfinder`
  - `crt.sh`
  - `gau`
  - `waybackurls`
  - `abuseipdb`
-  Load targets from structured JSON files
-  Smart deduplication and merging
-  **MongoDB-based storage** for:
  - Subdomains
  - DNS records
  - HTTP metadata (status, tech stack, title, redirects)
-  **DNS resolution** via `dnsx`
-  **HTTP probing** via `httpx`, capturing:
  - Status codes
  - Headers
  - Technologies
  - Favicon hash
  - Page titles
  - Final redirects
-  **Telegram bot notifications** on any detectable change
-  Fully cronable – set and forget (recommended: daily run)

---

##  Project Structure

```
.
├── database
│   └── db.py
├── docker-compose.yml
├── installer.sh
├── programs
│   └── hackerone.json
├── README.md
├── run.sh
├── tools
│   ├── watch_abuseipdb.py
│   ├── watch_crtsh.py
│   ├── watch_gau.py
│   ├── watch_http.py
│   ├── watch_ns.py
│   ├── watch_programs.py
│   ├── watch_subfinder.py
│   └── watch_wayback.py
├── utils
│   ├── current_time.py
│   ├── get_ip_tag.py
│   ├── notifier.py
│   └── shell.py
├── watch_all.py
├── watch_http_all.py
└── watch_ns_all.py
```

---

##  Installation

### 1. Install Docker & Docker Compose

**Ubuntu:**
```bash
sudo apt update
sudo apt install -y docker.io docker-compose
sudo systemctl start docker
sudo systemctl enable docker
```

### 2. Launch the Docker Environment

```bash
docker compose -f docker-compose.yml up -d
```

### 3. Install Required Tools

```bash
sudo ./installer.sh
```

This will install all dependencies (e.g. `subfinder`, `httpx`, `dnsx`, etc.)

---

##  Add Target Programs

Create your JSON files under `/programs/`, e.g.:

```json
{
  "program_name": "hackerone",
  "scopes": [
    "hackerone.com",
    "hackerone.xyz",
    "xyzone.com"
  ]
}
```

You can create multiple program files with different domains.

---

##  Configure Telegram Alerts

Edit this file:

```bash
utils/notifier.py
```

Update lines 5–6:

```python
BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
CHAT_IDS = ["123456789", "987654321"]
```

---

##  Adjust Script Path

Edit line 20 in `run.sh` and set the full path of your project:

```bash
cd /root/mini_tower || exit
```

---

##  Usage

Once everything is ready, run:

```bash
./run.sh
```

It will:

- Detect new or dead subdomains
- Report HTTP status changes
- Catch content length or tech stack differences
- Notify you via Telegram instantly

---

##  Cron Job (Optional but Recommended)

To automate it daily at 3 AM:

```bash
crontab -e
```

Add:

```bash
0 3 * * * /root/mini_tower/run.sh
```