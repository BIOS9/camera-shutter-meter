"""Minimal DigiKey Product Information v4 client (stdlib only).

Credentials are read from digikey_client_id.txt and digikey_client_secret.txt
in ~/.config/camera-shutter-meter, outside the repository. They and the access token are never
printed, logged, cached or put on a command line.
"""
import json, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEYS = Path.home() / ".config" / "camera-shutter-meter"
API = "https://api.digikey.com"


class DigiKeyError(Exception):
    pass


class DigiKey:
    def __init__(self, site="US", currency="USD"):
        self._locale = (site, currency)
        self._id = (KEYS / "digikey_client_id.txt").read_text().strip()
        self._secret = (KEYS / "digikey_client_secret.txt").read_text().strip()
        self._token = None
        self.remaining = None

    def __repr__(self):
        return "<DigiKey>"

    def _scrub(self, text):
        for s in (self._secret, self._id, self._token):
            if s:
                text = text.replace(s, "[redacted]")
        return text

    def _send(self, req):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                self.remaining = r.headers.get("X-RateLimit-Remaining", self.remaining)
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = self._scrub(e.read().decode(errors="replace"))[:400]
            raise DigiKeyError(f"HTTP {e.code} from {urllib.parse.urlsplit(req.full_url).path}: {body}") from None
        except urllib.error.URLError as e:
            raise DigiKeyError(self._scrub(str(e.reason))) from None

    def _login(self):
        data = urllib.parse.urlencode({"client_id": self._id, "client_secret": self._secret,
                                       "grant_type": "client_credentials"}).encode()
        self._token = self._send(urllib.request.Request(API + "/v1/oauth2/token", data))["access_token"]

    def call(self, path, body=None):
        if not self._token:
            self._login()
        return self._send(urllib.request.Request(
            API + path, None if body is None else json.dumps(body).encode(),
            {"Authorization": f"Bearer {self._token}", "X-DIGIKEY-Client-Id": self._id,
             "X-DIGIKEY-Locale-Site": self._locale[0],
             "X-DIGIKEY-Locale-Currency": self._locale[1],
             "X-DIGIKEY-Locale-Language": "en", "Content-Type": "application/json",
             "Accept": "application/json"}))

    def search(self, keywords, limit=50, offset=0, **filters):
        body = {"Keywords": keywords, "Limit": limit, "Offset": offset}
        if filters:
            body["FilterOptionsRequest"] = filters
        return self.call("/products/v4/search/keyword", body)
