#!/usr/bin/env python3
"""Parametric search over the JLCPCB/LCSC catalogue (offline, stdlib only).

  tools/parts.py adc 'bits>=12' 'ch>=11' 'rate>=1M' 'vmin<=3.3' --sort price
  tools/parts.py opamp 'gbw>=10M' 'ib<=10p' 'ch=4' 'pkg~SO' 'stock>=50'
  tools/parts.py photodiode 'peak<=950' --missing area
  tools/parts.py opamp --fields        list field names and how often they are known

Filters: FIELD OP VALUE, with OP one of >= <= > < = != ~ !~ (~ is a regex).
Numbers take SI prefixes: 10p 5n 0.3u 1m 2k 10M. A part whose value is
unknown fails the filter, and the number dropped that way is reported; name
the field in --missing to keep such parts, shown as '?'.

The catalogue comes from https://github.com/yaqwsx/jlcparts (see --fetch).
Its parameters are typed in by the distributor: check the datasheet before use.
"""
import argparse, json, re, sqlite3, subprocess, sys, urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parent.parent / ".cache"
DB = CACHE / "jlcparts" / "cache.sqlite3"
URL = "https://yaqwsx.github.io/jlcparts/data/cache."
SI = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "µ": 1e-6, "μ": 1e-6, "m": 1e-3,
      "k": 1e3, "K": 1e3, "M": 1e6, "G": 1e9, "": 1.0}
NUM = re.compile(r"([-+]?\d+(?:\.\d+)?)\s*([pnuµμmkKMG]?)")

# kind -> (attributes that must be present, {field: (attribute regex, how to read it)})
# how: num, lo/hi (ends of a range), nm (number already in nm), text
COMMON_V = r"^(Voltage - Supply|Single supply|Supply Voltage.*|Operating Voltage)$"
KINDS = {
    "adc": (["Sampling Rate", "Resolution"], {
        "bits": (r"^Resolution", "num"), "rate": (r"^Sampling Rate", "num"),
        "ch": (r"^number of (input )?channels", "num"),
        "vmin": (COMMON_V, "lo"), "vmax": (COMMON_V, "hi"),
        "snr": (r"^Signal-to-Noise", "num"), "iface": (r"^Interface", "text"),
        "arch": (r"architecture", "text"), "feat": (r"^Features", "text")}),
    "opamp": (["Gain Bandwidth"], {
        "gbw": (r"^Gain Bandwidth", "num"), "ib": (r"Input Bias Current", "num"),
        "ch": (r"^Number of (Channels|Circuits)", "num"),
        "vmin": (COMMON_V, "lo"), "vmax": (COMMON_V, "hi"),
        "noise": (r"Noise Density", "num"), "vos": (r"Input Offset Voltage$", "num"),
        "slew": (r"^Slew Rate", "num"), "rr": (r"^Rail.to.Rail", "text")}),
    "photodiode": (["Spectral Range"], {
        "peak": (r"^Peak\s+Wavelength", "nm"), "wlo": (r"^Spectral Range", "lo"),
        "whi": (r"^Spectral Range", "hi"), "dark": (r"^(Dark Current|Current Dark)", "num"),
        "tr": (r"(Rise|Response) time", "num"), "cap": (r"Capacitance", "num"),
        "area": (r"area", "num"), "vr": (r"(DC Reverse|Reverse Voltage)", "num"),
        "angle": (r"angle", "num")}),
}
BASE = ["stock", "price", "lcsc", "mfr", "maker", "pkg"]


def number(s):
    m = NUM.search(s)
    return float(m[1]) * SI[m[2]] if m else None


def read(s, how):
    if not s or s.strip() in "-":
        return None
    if how == "text":
        return s
    if how in ("lo", "hi"):
        v = [float(a) * SI[p] for a, p in re.findall(r"([-+]?\d+(?:\.\d+)?)\s*([mk]?)(?=[Vn])", s)]
        return (min(v) if how == "lo" else max(v)) if v else None
    if how == "nm":
        m = NUM.search(s)
        return float(m[1]) if m else None
    return number(s)


def price(s, qty):
    best = None
    for part in s.split(","):
        rng, _, p = part.partition(":")
        if p and int(rng.split("-")[0] or 0) <= qty:
            best = float(p)
    if best is None and ":" in s:
        best = float(s.split(",")[0].split(":")[1])
    return best


def rows(kind, qty):
    """All parts of a kind. The slow scan of the catalogue is cached per kind."""
    need, fields = KINDS[kind]
    f = CACHE / f"{kind}.json"
    if f.exists() and f.stat().st_mtime > DB.stat().st_mtime:
        raw = json.loads(f.read_text())
    else:
        db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
        cond = " and ".join("attributes like ?" for _ in need)
        raw = db.execute("select lcsc,mfr,manufacturer,package,stock,price,attributes,datasheet "
                         f"from jlc_components where present=1 and {cond}",
                         [f'%"{n}%' for n in need]).fetchall()
        f.write_text(json.dumps(raw))
    for lcsc, mfr, maker, pkg, stock, pr, attrs, ds in raw:
        a = json.loads(attrs)
        r = {"lcsc": f"C{lcsc}", "mfr": mfr, "maker": maker, "pkg": pkg, "stock": stock,
             "price": price(pr, qty), "datasheet": ds, "attrs": a}
        for name, (rx, how) in fields.items():
            r[name] = next((v for k, s in a.items() if re.search(rx, k, re.I)
                            and (v := read(str(s), how)) is not None), None)
        yield r


def compile_filter(text):
    m = re.fullmatch(r"\s*(\w+)\s*(>=|<=|!=|!~|=|>|<|~)\s*(.+?)\s*", text)
    if not m:
        sys.exit(f"bad filter: {text!r}")
    f, op, val = m.groups()
    if op in ("~", "!~"):
        rx = re.compile(val, re.I)
        return f, lambda v: bool(rx.search(str(v))) == (op == "~")
    want = number(val)
    if want is None:
        sys.exit(f"not a number: {text!r}")
    tol = abs(want) * 1e-9
    return f, {">=": lambda v: v >= want - tol, "<=": lambda v: v <= want + tol,
               ">": lambda v: v > want + tol, "<": lambda v: v < want - tol,
               "=": lambda v: abs(v - want) <= tol, "!=": lambda v: abs(v - want) > tol}[op]


def show(v, field):
    if v is None:
        return "?"
    if isinstance(v, str):
        return v[:34]
    if field in ("stock", "bits", "ch", "peak", "wlo", "whi", "snr", "angle"):
        return f"{v:g}" if field != "stock" else str(v)
    if field == "price":
        return f"{v:.2f}"
    for p, k in (("G", 1e9), ("M", 1e6), ("k", 1e3), ("", 1), ("m", 1e-3), ("u", 1e-6), ("n", 1e-9)):
        if abs(v) >= k:
            return f"{v / k:.4g}{p}"
    return f"{v / 1e-12:.4g}p" if v else "0"


def fetch():
    d = DB.parent
    d.mkdir(parents=True, exist_ok=True)
    for ext in ["zip"] + [f"z{i:02}" for i in range(1, 100)]:
        try:
            print("downloading", ext, file=sys.stderr)
            urllib.request.urlretrieve(URL + ext, d / f"cache.{ext}")
        except urllib.error.HTTPError as e:
            if e.code == 404 and ext != "zip":
                break
            raise
    subprocess.run(["7z", "x", "-y", "cache.zip"], cwd=d, check=True, stdout=subprocess.DEVNULL)
    for f in d.glob("cache.z*"):
        f.unlink()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("kind", nargs="?", choices=KINDS)
    p.add_argument("filters", nargs="*")
    p.add_argument("--sort", default="price", help="field, or field:desc")
    p.add_argument("--missing", default="", help="comma-separated fields that may be unknown")
    p.add_argument("--limit", type=int, default=30)
    p.add_argument("--qty", type=int, default=10, help="quantity for the price column")
    p.add_argument("--cols", help="comma-separated columns")
    p.add_argument("--json", action="store_true", help="full records, one per line")
    p.add_argument("--fields", action="store_true")
    p.add_argument("--fetch", action="store_true", help="download the catalogue (about 0.5 GB, 4.1 GB unpacked)")
    a = p.parse_args()
    if a.fetch:
        fetch()
    if not a.kind:
        return None if a.fetch else p.error("kind required")
    if not DB.exists():
        sys.exit("no catalogue: run tools/parts.py --fetch")
    fields = list(KINDS[a.kind][1])
    allr = list(rows(a.kind, a.qty))
    if a.fields:
        for f in fields:
            print(f"{f:8} known for {sum(r[f] is not None for r in allr)}/{len(allr)}")
        return
    ok_missing = set(filter(None, a.missing.split(",")))
    out = allr
    for text in a.filters:
        f, test = compile_filter(text)
        if f not in fields + BASE:
            sys.exit(f"unknown field {f!r}; have {' '.join(BASE + fields)}")
        unknown = sum(r[f] is None for r in out)
        out = [r for r in out if (f in ok_missing if r[f] is None else test(r[f]))]
        note = f"  ({unknown} unknown {'kept' if f in ok_missing else 'dropped'})" if unknown else ""
        print(f"{text:22} -> {len(out)}{note}", file=sys.stderr)
    key, _, order = a.sort.partition(":")
    if key not in fields + BASE or order not in ("", "asc", "desc"):
        sys.exit(f"bad --sort {a.sort!r}")
    known = sorted((r for r in out if r[key] is not None), key=lambda r: r[key], reverse=order == "desc")
    out = known + [r for r in out if r[key] is None]
    if a.json:
        for r in out[:a.limit]:
            print(json.dumps(r, ensure_ascii=False))
        return
    cols = a.cols.split(",") if a.cols else BASE + fields
    table = [cols] + [[show(r[c], c) for c in cols] for r in out[:a.limit]]
    w = [max(len(t[i]) for t in table) for i in range(len(cols))]
    for t in table:
        print("  ".join(c.ljust(n) for c, n in zip(t, w)).rstrip())


if __name__ == "__main__":
    main()
