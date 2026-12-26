"""Minimal Mouser Search API client (stdlib only).

The key is read from mouser_api_key.txt in ~/.config/camera-shutter-meter, outside the repository.
Mouser wants it in the URL, so URLs are never printed or put in errors.
Limits: 30 calls a minute, 1000 a day, 50 results a call.
"""
import json, urllib.error, urllib.request
from pathlib import Path

KEYS = Path.home() / ".config" / "camera-shutter-meter"


class MouserError(Exception):
    pass


class Mouser:
    def __init__(self):
        self._key = (KEYS / "mouser_api_key.txt").read_text().strip()

    def __repr__(self):
        return "<Mouser>"

    def _call(self, path, body):
        req = urllib.request.Request(f"https://api.mouser.com/api/v1/{path}?apiKey={self._key}",
                                     json.dumps(body).encode(), {"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                out = json.load(r)
        except urllib.error.HTTPError as e:
            text = e.read().decode(errors="replace").replace(self._key, "[redacted]")[:300]
            raise MouserError(f"HTTP {e.code} from {path}: {text}") from None
        except Exception as e:
            raise MouserError(f"{path}: {type(e).__name__}") from None
        if out.get("Errors"):
            raise MouserError(json.dumps(out["Errors"]).replace(self._key, "[redacted]")[:300])
        return out["SearchResults"]["Parts"]

    def part(self, number):
        """Parts whose number starts with the given one."""
        return self._call("search/partnumber", {"SearchByPartRequest": {
            "mouserPartNumber": number, "partSearchOptions": "BeginsWith"}})

    def search(self, keyword, records=50, offset=0):
        return self._call("search/keyword", {"SearchByKeywordRequest": {
            "keyword": keyword, "records": records, "startingRecord": offset, "searchOptions": "InStock"}})
