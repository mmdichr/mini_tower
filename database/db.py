from mongoengine import connect, Document, StringField, DateTimeField, ListField, DictField
from datetime import datetime, timedelta
from utils.notifier import send_telegram_message # type: ignore
from utils.current_time import current_time # type: ignore
from bs4 import BeautifulSoup
import requests
class Subdomain(Document):
    program_name = StringField(required=True)
    subdomain = StringField(required=True, unique=True)
    scope = StringField()
    providers = ListField(StringField())
    created_date = DateTimeField(default=datetime.now)
    last_update = DateTimeField(default=datetime.now)

class Program(Document):
    name = StringField(required=True, unique=True)
    url = StringField()
    scope = ListField(StringField())
    created_date = DateTimeField(default=datetime.now)
    last_update = DateTimeField(default=datetime.now)

class LiveSubdomains(Document):
    program_name = StringField(required=True)
    subdomain = StringField(required=True)
    scope = StringField(required=True)
    ips = ListField(StringField())
    tag = StringField()
    created_date = DateTimeField(default=datetime.now)
    last_update = DateTimeField(default=datetime.now)

    meta = {"indexes": [{"fields": ["program_name", "subdomain"], "unique": True}]}

    def json(self):
        return {
            "program_name": self.program_name,
            "subdomain": self.subdomain,
            "scope": self.scope,
            "ips": self.ips or [],
            "tag": self.tag,
            "created_date": (
                self.created_date.isoformat() if self.created_date else None
            ),
            "last_update": (self.last_update.isoformat() if self.last_update else None),
        }

class Http(Document):
    program_name = StringField(required=True)
    subdomain = StringField(required=True)
    scope = StringField(required=True)
    ips = ListField(StringField())
    tech = ListField(StringField())
    title = StringField()
    status_code = StringField()
    headers = DictField()
    url = StringField()
    final_url = StringField()
    favicon = StringField()
    created_date = DateTimeField(default=datetime.now())
    last_update = DateTimeField(default=datetime.now())

    meta = {
        "indexes": [
            {
                "fields": ["program_name", "subdomain"],
                "unique": True,
            }
        ]
    }

    def json(self):
        return {
            "program_name": self.program_name,
            "subdomain": self.subdomain,
            "scope": self.scope,
            "ips": self.ips or [],
            "tech": self.tech or [],
            "title": self.title,
            "status_code": self.status_code or [],
            "headers": self.headers or {},
            "url": self.url,
            "final_url": self.final_url,
            "favicon": self.favicon,
            "created_date": (
                self.created_date.isoformat() if self.created_date else None
            ),
            "last_update": (self.last_update.isoformat() if self.last_update else None),
        }

def connect_db():
    connect("minitower", host="localhost", port=27017)

def upsert_subdomain(program_name, subdomain, provider):
    obj = Subdomain.objects(subdomain=subdomain).first()
    if obj:
        if provider not in obj.providers:
            obj.providers.append(provider)
            obj.last_update = datetime.now()
            obj.save()
            print(f"[{current_time()}] Updated subdomain: {subdomain}")
    else:
        Subdomain(
            program_name=program_name,
            subdomain=subdomain,
            scope=".".join(subdomain.split(".")[-2:]),
            providers=[provider]
        ).save()
        print(f"[{current_time()}] Inserted new subdomain: {subdomain}")
        send_telegram_message(f"📡 ─ MINITOWER 𝙎𝙘𝙖𝙣 𝙍𝙚𝙥𝙤𝙧𝙩 ────────────\n+ New 🕵️ SUBDOMAIN Discovered!\n🔎 Subdomain : {subdomain}\n📡 Source    : {provider}\n💾 Status    : Logged into minitower\n🔻 ─ 𝙀𝙣𝙙 𝙊𝙛 𝙁𝙡𝙖𝙜 ────────────────────")

def upsert_program(data):
    obj = Program.objects(name=data["program_name"]).first()
    if obj:
        obj.scope = data.get("scopes", [])
        obj.url = data.get("url")
        obj.last_update = datetime.now()
        obj.save()
        print(f"[{current_time()}] Updated program: {data['program_name']}")
    else:
        Program(
            name=data["program_name"],
            url=data.get("url"),
            scope=data.get("scopes", [])
        ).save()
        print(f"[{current_time()}] Inserted new program: {data['program_name']}")

def get_program_by_scope(scope):
    return Program.objects(scope=scope)

def get_all_programs():
    return Program.objects()

def get_subdomains(**kwargs):
    return Subdomain.objects(**kwargs)

def upsert_lives(domain, subdomain, ips, tag):
    subdomain = subdomain.lower()
    program = Program.objects(scope=domain).first()
    if not program:
        print(f"[{current_time()}] No program found for domain: {domain}")
        return False
    
    existing = LiveSubdomains.objects(subdomain=subdomain).first()
    if existing:
        existing.ips.sort()
        ips.sort()
        if ips != existing.ips:
            existing.ips = ips
            print(f"[{current_time()}] Updated live subdomain: {subdomain}")
        existing.last_update = datetime.now()
        existing.save()
    else:
        new_live_subdomain = LiveSubdomains(
            program_name=program.name,
            subdomain=subdomain,
            scope=domain,
            ips=ips,
            tag=tag,
            created_date=datetime.now(),
            last_update=datetime.now(),
        )
        new_live_subdomain.save()
        send_telegram_message(f"📡 ─ MINITOWER 𝙎𝙘𝙖𝙣 𝙍𝙚𝙥𝙤𝙧𝙩 ────────────\n+ 🔥 LIVE Subdomain Added\n🔎 Subdomain : {subdomain}\n📦 Program   : {program.name}\n💾 Status    : Logged into minitower\n🔻 ─ 𝙀𝙣𝙙 𝙊𝙛 𝙁𝙡𝙖𝙜 ────────────────────")


        print(f"[{current_time()}] Inserted new live subdomain: {subdomain}")
    
    return True

def get_lives(**kwargs):
    return LiveSubdomains.objects(**kwargs)

def get_single_http_service(subdomain):
    return Http.objects(subdomain=subdomain).first()

def get_http_services(
    program=None,
    scope=None,
    provider=None,
    title=None,
    status=None,
    tech=None,
    fresh=False,
    latest=False,
    count=False,
    limit=None,
    page=None,
):
    filters = {}
    if program:
        filters["program_name"] = program
    if scope:
        filters["scope"] = scope
    if fresh:
        twenty_four_hours_ago = datetime.now() - timedelta(hours=24)
        filters["created_date__gte"] = twenty_four_hours_ago
    if provider:
        subdomains = Subdomain.objects(providers=[provider])
        sub_urls = [sub.subdomain for sub in subdomains]
        filters["subdomain__in"] = sub_urls
    if title:
        filters["title__icontains"] = title
    if status:
        filters["status_code"] = status
    if tech:
        filters["tech__icontains"] = tech
    if latest:
        twelve_hours_ago = datetime.now() - timedelta(hours=12)
        filters["last_update__gte"] = twelve_hours_ago

    http = Http.objects(**filters)
    if count:
        return http.count()

    if limit is not None and page is not None:
        offset = (page - 1) * limit
        http = http.skip(offset).limit(limit)

    return http

def get_techs():
    return Http.objects.distinct("tech")

def upsert_http(subdomain, scope, ips, tech, title, status_code, headers, url, final_url, favicon):
    program = Program.objects(scope=scope).first()
    if not program:
        print(f"[{current_time()}] No program found for scope: {scope}")
        return False

    existing = Http.objects(subdomain=subdomain).first()
    if existing:
        if existing.title != title:
            send_telegram_message(f"📡 ─ MINITOWER 𝙎𝙘𝙖𝙣 𝙍𝙚𝙥𝙤𝙧𝙩 ────────────\n~ 🛠️ TITLE Changed\n🔎 Subdomain : {subdomain}\n⬅️ Old       : {existing.title}\n➡️ New       : {title}\n💾 Synced    : minitower Updated\n🔻 ─ 𝙀𝙣𝙙 𝙊𝙛 𝙁𝙡𝙖𝙜 ────────────────────")
            print(f"[{current_time()}] Updated title for subdomain: {subdomain}")
            existing.title = title

        if existing.status_code != status_code:
            send_telegram_message(f"📡 ─ MINITOWER 𝙎𝙘𝙖𝙣 𝙍𝙚𝙥𝙤𝙧𝙩 ────────────\n~ ⚡ STATUS Code Changed\n🔎 Subdomain : {subdomain}\n⬅️ Old       : {existing.status_code}\n➡️ New       : {status_code}\n💾 Synced    : minitower Updated\n🔻 ─ 𝙀𝙣𝙙 𝙊𝙛 𝙁𝙡𝙖𝙜 ────────────────────")
            print(f"[{current_time()}] Updated status code for subdomain: {subdomain}")
            existing.status_code = status_code

        if existing.favicon != favicon:
            send_telegram_message(f"📡 ─ MINITOWER 𝙎𝙘𝙖𝙣 𝙍𝙚𝙥𝙤𝙧𝙩 ────────────\n~ 🎨 FAVICON Changed\n🔎 Subdomain : {subdomain}\n⬅️ Old       : {existing.favicon}\n➡️ New       : {favicon}\n💾 Synced    : minitower Updated\n🔻 ─ 𝙀𝙣𝙙 𝙊𝙛 𝙁𝙡𝙖𝙜 ────────────────────")
            print(f"[{current_time()}] Updated favicon for subdomain: {subdomain}")
            existing.favicon = favicon

        existing.ips = ips
        existing.tech = tech
        existing.headers = headers
        existing.url = url
        existing.final_url = final_url
        existing.last_update = datetime.now()
        existing.save()
    else:
        new_http = Http(
            program_name=program.name,
            subdomain=subdomain,
            scope=scope,
            ips=ips,
            tech=tech,
            title=title,
            status_code=status_code,
            headers=headers,
            url=url,
            final_url=final_url,
            favicon=favicon,
            created_date=datetime.now(),
            last_update=datetime.now()
        )
        new_http.save()
        send_telegram_message(f"📡 ─ MINITOWER 𝙎𝙘𝙖𝙣 𝙍𝙚𝙥𝙤𝙧𝙩 ────────────\n+ 🌐 HTTP Subdomain Added\n🔎 Subdomain : {subdomain}\n📦 Program   : {program.name}\n💾 Status    : Logged into minitower\n🔻 ─ 𝙀𝙣𝙙 𝙊𝙛 𝙁𝙡𝙖𝙜 ────────────────────")


        print(f"[{current_time()}] Inserted new http service: {subdomain}")

    return True



