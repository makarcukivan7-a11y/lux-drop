import hashlib, hmac, json, os, sqlite3, time
from urllib.parse import parse_qsl
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN", "")
DB = os.getenv("DATABASE_PATH", "lux_drop.sqlite3")
WEB = Path(__file__).parent / "web"

app = FastAPI(title="LUX DROP")
app.mount("/static", StaticFiles(directory=WEB), name="static")

CASES = [
    {"id": i, "name": name, "price": price, "reward": reward}
    for i, (name, price, reward) in enumerate([
        ("First Light", 25, "Bronze Badge"), ("Copper", 50, "Copper Frame"),
        ("Silver Line", 75, "Silver Badge"), ("Golden Hour", 100, "Gold Frame"),
        ("Platinum", 150, "Platinum Badge"), ("Blue Ice", 200, "Ice Avatar"),
        ("Ruby", 250, "Ruby Frame"), ("Emerald", 300, "Emerald Badge"),
        ("Sapphire", 400, "Sapphire Frame"), ("Royal", 500, "Royal Title"),
        ("Neon", 600, "Neon Avatar"), ("Violet", 700, "Violet Frame"),
        ("Cyber", 800, "Cyber Badge"), ("Aurora", 900, "Aurora Avatar"),
        ("Galaxy", 1000, "Galaxy Frame"), ("Obsidian", 1200, "Obsidian Badge"),
        ("Emperor", 1400, "Emperor Title"), ("Comet", 1600, "Comet Frame"),
        ("Cosmic", 1800, "Cosmic Avatar"), ("Diamond", 2000, "Diamond Badge"),
        ("Phantom", 2200, "Phantom Frame"), ("Royal Night", 2500, "Royal Night Title"),
        ("Starlight", 2800, "Starlight Avatar"), ("Eclipse", 3000, "Eclipse Frame"),
        ("Mirage", 3300, "Mirage Badge"), ("Prestige", 3600, "Prestige Title"),
        ("Infinity", 4000, "Infinity Frame"), ("Eternal", 4300, "Eternal Avatar"),
        ("Legend", 4700, "Legend Badge"), ("Lux", 5000, "Lux Title")
    ], start=1)
]

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS users(
            user_id TEXT PRIMARY KEY, username TEXT, points INTEGER NOT NULL DEFAULT 0,
            last_daily INTEGER NOT NULL DEFAULT 0, inventory TEXT NOT NULL DEFAULT '[]'
        )""")

def verify_init_data(init_data: str):
    if not TOKEN:
        return None
    try:
        vals = dict(parse_qsl(init_data, keep_blank_values=True))
        their_hash = vals.pop("hash")
        check = "\n".join(f"{k}={v}" for k, v in sorted(vals.items()))
        secret = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
        our_hash = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(our_hash, their_hash):
            return None
        auth_date = int(vals.get("auth_date", "0"))
        if time.time() - auth_date > 86400:
            return None
        return json.loads(vals.get("user", "{}"))
    except Exception:
        return None

def identify(request: Request):
    init_data = request.headers.get("X-Telegram-Init-Data", "")
    user = verify_init_data(init_data) if init_data else None
    if user:
        return str(user.get("id")), user.get("username", "")
    # Local browser demo account only; API cannot grant Telegram identity.
    return "local-demo", "demo"

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def home():
    return FileResponse(WEB / "index.html")

@app.get("/api/state")
def state(request: Request):
    uid, username = identify(request)
    with db() as con:
        con.execute("INSERT OR IGNORE INTO users(user_id, username) VALUES(?,?)", (uid, username))
        row = con.execute("SELECT * FROM users WHERE user_id=?", (uid,)).fetchone()
    return {"user": {"id": uid, "username": row["username"], "points": row["points"],
                     "last_daily": row["last_daily"], "inventory": json.loads(row["inventory"])},
            "cases": CASES}

@app.post("/api/daily")
def daily(request: Request):
    uid, username = identify(request)
    now = int(time.time())
    with db() as con:
        con.execute("INSERT OR IGNORE INTO users(user_id, username) VALUES(?,?)", (uid, username))
        row = con.execute("SELECT last_daily, points FROM users WHERE user_id=?", (uid,)).fetchone()
        if now - row["last_daily"] < 86400:
            raise HTTPException(400, "Ежедневная награда уже получена. Попробуй позже.")
        con.execute("UPDATE users SET points=points+1, last_daily=? WHERE user_id=?", (now, uid))
    return {"ok": True, "reward": 1, "message": "+1 виртуальная монета"}

@app.post("/api/collect/{case_id}")
def collect(case_id: int, request: Request):
    uid, username = identify(request)
    item = next((c for c in CASES if c["id"] == case_id), None)
    if not item:
        raise HTTPException(404, "Кейс не найден")
    with db() as con:
        con.execute("INSERT OR IGNORE INTO users(user_id, username) VALUES(?,?)", (uid, username))
        row = con.execute("SELECT inventory FROM users WHERE user_id=?", (uid,)).fetchone()
        inv = json.loads(row["inventory"])
        inv.append({"name": item["reward"], "case": item["name"], "fixed": True})
        con.execute("UPDATE users SET inventory=? WHERE user_id=?", (json.dumps(inv), uid))
    return {"ok": True, "item": item["reward"]}

@app.get("/health")
def health():
    return {"ok": True, "service": "LUX DROP"}
