"""Anmeldung und Token-Pflege für Instagram und TikTok.

Tokens liegen in secrets/ (gitignored) und werden nie ausgegeben.

  python scripts/social_auth.py instagram   Token aus dem Meta-App-Dashboard einfügen
                                            (verdeckte Eingabe), Konto-ID wird abgefragt
  python scripts/social_auth.py tiktok      Anmeldung im Browser (Login Kit, PKCE),
                                            braucht TIKTOK_CLIENT_KEY und TIKTOK_CLIENT_SECRET
  python scripts/social_auth.py status      zeigt, welche Kanäle verbunden sind

Kanal 2 (Fettnapf): --channel fettnapf anhängen. Die Tokens liegen dann getrennt in
secrets/instagram_token_fettnapf.json und secrets/tiktok_token_fettnapf.json.

Instagram-Tokens gelten 60 Tage und werden ab 7 Tagen Alter bei jedem Lauf verlängert.
TikTok-Zugriffstokens gelten 24 Stunden und werden über das Refresh-Token (365 Tage) erneuert.
"""
import base64
import getpass
import hashlib
import http.server
import json
import os
import pathlib
import secrets as pysecrets
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser

ROOT = pathlib.Path(__file__).resolve().parent.parent
SECRETS = ROOT / "secrets"
CHANNELS = ("maschinenmorgen", "fettnapf")
CHANNEL = "maschinenmorgen"
TT_REDIRECT = os.environ.get("TIKTOK_REDIRECT_URI", "http://localhost:8765/callback/")
TT_SCOPES = "user.info.basic,video.upload,video.publish"


def _is_main():
    return CHANNEL == "maschinenmorgen"


def set_channel(name):
    """Legt fest, für welchen Kanal Tokens gelesen und gespeichert werden."""
    global CHANNEL
    if name not in CHANNELS:
        raise SystemExit(f"Unbekannter Kanal '{name}'. Möglich: {', '.join(CHANNELS)}")
    CHANNEL = name


def token_file(platform):
    suffix = "" if _is_main() else f"_{CHANNEL}"
    return SECRETS / f"{platform}_token{suffix}.json"


def _env():
    sys.path.insert(0, str(ROOT / "scripts"))
    from publish import load_env
    load_env()


def _save(path, data):
    SECRETS.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _req(method, url, params=None, headers=None):
    data = urllib.parse.urlencode(params or {}).encode() if method == "POST" else None
    if method == "GET" and params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}") from None


# ---------------------------------------------------------------- Instagram

IG_HOSTS = ("graph.instagram.com", "graph.facebook.com")


def instagram_token():
    """(token, ig_user_id, host) oder None.

    host ist graph.instagram.com (Instagram-Login-Token, 60 Tage, wird ab 7 Tagen Alter
    verlängert) oder graph.facebook.com (Unified Login / Systemnutzer-Token, läuft nicht ab).
    """
    ig_file = token_file("instagram")
    if ig_file.exists():
        data = json.loads(ig_file.read_text(encoding="utf-8"))
    elif _is_main() and os.environ.get("INSTAGRAM_ACCESS_TOKEN"):  # .env gilt nur für Kanal 1
        data = {"access_token": os.environ["INSTAGRAM_ACCESS_TOKEN"],
                "user_id": os.environ.get("INSTAGRAM_USER_ID"), "refreshed_at": 0}
    else:
        return None
    if not (data.get("user_id") and data.get("host")):
        data.update(_ig_lookup(data["access_token"], data.get("user_id")))
        _save(ig_file, data)
    if data["host"] == "graph.instagram.com" and time.time() - data.get("refreshed_at", 0) > 7 * 86400:
        try:
            r = _req("GET", "https://graph.instagram.com/refresh_access_token",
                     {"grant_type": "ig_refresh_token", "access_token": data["access_token"]})
            data.update(access_token=r["access_token"], refreshed_at=time.time(),
                        expires_at=time.time() + r.get("expires_in", 0))
            _save(ig_file, data)
        except RuntimeError as e:
            print(f"  Hinweis: Instagram-Token nicht verlängert ({e})")
    return data["access_token"], data["user_id"], data["host"]


def _ig_lookup(token, user_id=None):
    """Findet heraus, für welchen Host das Token gilt, und die Instagram-Konto-ID."""
    try:
        me = _req("GET", "https://graph.instagram.com/me",
                  {"fields": "user_id,username", "access_token": token})
        return {"host": "graph.instagram.com", "user_id": user_id or me["user_id"],
                "username": me.get("username")}
    except RuntimeError:
        pass
    if user_id:
        me = _req("GET", f"https://graph.facebook.com/{user_id}",
                  {"fields": "id,username", "access_token": token})
        return {"host": "graph.facebook.com", "user_id": me["id"], "username": me.get("username")}
    pages = _req("GET", "https://graph.facebook.com/me/accounts",
                 {"fields": "instagram_business_account{id,username}", "access_token": token})
    for page in pages.get("data", []):
        ig = page.get("instagram_business_account")
        if ig:
            return {"host": "graph.facebook.com", "user_id": ig["id"], "username": ig.get("username")}
    raise SystemExit("Instagram-Konto-ID nicht gefunden. Bitte INSTAGRAM_USER_ID in der .env setzen "
                     "(steht im Meta-App-Dashboard beim Token) und erneut starten.")


def _ask_gui():
    """Kleines Fenster mit verdeckter Eingabe; Einfügen mit Strg+V oder Rechtsklick."""
    import tkinter as tk
    result = {}
    root = tk.Tk()
    root.title(f"Instagram verbinden ({CHANNEL})")
    root.attributes("-topmost", True)
    tk.Label(root, text="Instagram-Token (Strg+V oder Rechtsklick > Einfügen):").pack(padx=12, pady=(12, 2), anchor="w")
    tok = tk.Entry(root, show="•", width=60)
    tok.pack(padx=12)
    tk.Label(root, text="Instagram-Konto-ID:").pack(padx=12, pady=(10, 2), anchor="w")
    uid = tk.Entry(root, width=60)
    if _is_main():
        uid.insert(0, os.environ.get("INSTAGRAM_USER_ID", "17841412848217860"))
    uid.pack(padx=12)
    menu = tk.Menu(root, tearoff=0)
    menu.add_command(label="Einfügen", command=lambda: tok.event_generate("<<Paste>>"))
    tok.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))

    def ok():
        result.update(token=tok.get().strip(), user_id=uid.get().strip())
        root.destroy()
    tk.Button(root, text="Speichern", command=ok).pack(pady=12)
    tok.focus_set()
    root.mainloop()
    return result.get("token", ""), result.get("user_id", "")


def _refuse_other_channel(user_id):
    """Verhindert, dass ein Kanal versehentlich mit dem Konto des anderen verbunden wird."""
    for name in CHANNELS:
        other = SECRETS / f"instagram_token{'' if name == 'maschinenmorgen' else '_' + name}.json"
        if name != CHANNEL and other.exists():
            if str(json.loads(other.read_text(encoding="utf-8")).get("user_id")) == str(user_id):
                raise SystemExit(f"Dieses Instagram-Konto gehört schon zu {name}. Nichts gespeichert.")


def setup_instagram():
    if "--console" in sys.argv:
        token = getpass.getpass("Instagram-Token aus dem Meta-App-Dashboard (Eingabe bleibt unsichtbar): ").strip()
        user_id = (os.environ.get("INSTAGRAM_USER_ID") if _is_main() else None) or input(
            "Instagram-Konto-ID (Zahl neben dem Konto im Meta-Dashboard, leer = automatisch suchen): ").strip()
    else:
        token, user_id = _ask_gui()
    if not token:
        raise SystemExit("Kein Token eingegeben, abgebrochen.")
    data = {"access_token": token, "refreshed_at": 0}
    data.update(_ig_lookup(token, user_id or None))
    _refuse_other_channel(data["user_id"])
    _save(token_file("instagram"), data)
    print(f"Instagram verbunden: @{data.get('username')} über {data['host']}")
    instagram_token()


# ---------------------------------------------------------------- TikTok

def _tt_post(params):
    return _req("POST", "https://open.tiktokapis.com/v2/oauth/token/", params,
                {"Content-Type": "application/x-www-form-urlencoded"})


def tiktok_token():
    tt_file = token_file("tiktok")
    if not tt_file.exists():
        return None
    data = json.loads(tt_file.read_text(encoding="utf-8"))
    if time.time() > data.get("expires_at", 0) - 300:
        r = _tt_post({"client_key": os.environ["TIKTOK_CLIENT_KEY"],
                      "client_secret": os.environ["TIKTOK_CLIENT_SECRET"],
                      "grant_type": "refresh_token", "refresh_token": data["refresh_token"]})
        if "access_token" not in r:
            raise RuntimeError(f"TikTok-Token nicht erneuert: {r.get('error_description') or r}")
        data.update(access_token=r["access_token"], refresh_token=r["refresh_token"],
                    expires_at=time.time() + r["expires_in"])
        _save(tt_file, data)
    return data["access_token"]


def setup_tiktok():
    key, secret = os.environ.get("TIKTOK_CLIENT_KEY"), os.environ.get("TIKTOK_CLIENT_SECRET")
    if not (key and secret):
        raise SystemExit("TIKTOK_CLIENT_KEY und TIKTOK_CLIENT_SECRET fehlen in der .env.")
    verifier = pysecrets.token_urlsafe(64)[:64]
    challenge = hashlib.sha256(verifier.encode()).hexdigest()   # TikTok Desktop: SHA256 hex
    state = pysecrets.token_urlsafe(16)
    url = "https://www.tiktok.com/v2/auth/authorize/?" + urllib.parse.urlencode({
        "client_key": key, "scope": TT_SCOPES, "response_type": "code", "redirect_uri": TT_REDIRECT,
        "state": state, "code_challenge": challenge, "code_challenge_method": "S256"})
    result = {}
    parsed = urllib.parse.urlparse(TT_REDIRECT)

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            result.update({k: v[0] for k, v in q.items()})
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("TikTok verbunden. Das Fenster kann zu.".encode())

        def log_message(self, *a):
            pass

    server = http.server.HTTPServer((parsed.hostname, parsed.port or 80), Handler)
    threading.Thread(target=server.handle_request, daemon=True).start()
    print("Im Browser bei TikTok anmelden und zustimmen. Falls kein Fenster aufgeht:\n" + url)
    webbrowser.open(url)
    for _ in range(600):
        if result:
            break
        time.sleep(0.5)
    server.server_close()
    if result.get("state") != state or "code" not in result:
        raise SystemExit(f"TikTok-Anmeldung abgebrochen: {result.get('error_description') or result.get('error') or 'Zeitüberschreitung'}")
    r = _tt_post({"client_key": key, "client_secret": secret, "code": result["code"],
                  "grant_type": "authorization_code", "redirect_uri": TT_REDIRECT, "code_verifier": verifier})
    if "access_token" not in r:
        raise SystemExit(f"TikTok-Token nicht erhalten: {r.get('error_description') or r}")
    _save(token_file("tiktok"), {"access_token": r["access_token"], "refresh_token": r["refresh_token"],
                    "expires_at": time.time() + r["expires_in"], "open_id": r.get("open_id"),
                    "scope": r.get("scope")})
    print(f"TikTok verbunden (Rechte: {r.get('scope')}).")


def status():
    ig = token_file("instagram").exists() or (_is_main() and bool(os.environ.get("INSTAGRAM_ACCESS_TOKEN")))
    print(f"Kanal:     {CHANNEL}")
    print(f"Instagram: {'verbunden' if ig else 'nicht verbunden'}")
    print(f"TikTok:    {'verbunden' if token_file("tiktok").exists() else 'nicht verbunden'}"
          + (" (Direktpost an)" if os.environ.get("TIKTOK_DIRECT_POST") == "1" else " (Entwürfe ins Postfach)"))


if __name__ == "__main__":
    _env()
    if "--channel" in sys.argv:
        i = sys.argv.index("--channel")
        if i + 1 >= len(sys.argv):
            raise SystemExit("--channel braucht einen Namen, z. B. --channel fettnapf")
        set_channel(sys.argv[i + 1])
        del sys.argv[i:i + 2]
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    {"instagram": setup_instagram, "tiktok": setup_tiktok, "status": status}.get(
        cmd, lambda: sys.exit(__doc__))()
