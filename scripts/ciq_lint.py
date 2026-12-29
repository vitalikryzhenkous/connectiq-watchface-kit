#!/usr/bin/env python3
"""Static checks for a Connect IQ watch face project (no SDK needed).

  python3 scripts/ciq_lint.py <project_dir> [--mip] [--json]

Checks:
  manifest  - XML parses, 32-hex app id, type=watchface, products listed, launcher icon set
  palette   - with --mip: every 0xRRGGBB literal in source/*.mc uses only 00/55/AA/FF channels
  resources - fonts/drawables referenced in XML exist on disk
  location  - warns if a non-zero Lat/Lon default is baked into properties.xml
              (personal location; reset with scripts/set_location.py --reset before publishing)
  amoled    - warns if the manifest lists an AMOLED device (per mcp/devices.json) but the source
              never reads requiresBurnInProtection. A heuristic: it proves the always-on case was
              considered, not that the layout is right. Check that in the simulator.
Exit code 1 if any error.
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

MIP_LEVELS = {0x00, 0x55, 0xAA, 0xFF}
NS = {"iq": "http://www.garmin.com/xml/connectiq"}
DEVICES_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mcp", "devices.json")
HEX_RE = re.compile(r"\b0x([0-9A-Fa-f]{6})\b")


def is_mip_color(value):
    return all(((value >> s) & 0xFF) in MIP_LEVELS for s in (16, 8, 0))


def nearest_mip(value):
    def snap(c):
        return min(MIP_LEVELS, key=lambda m: abs(m - c))
    r, g, b = (value >> 16) & 255, (value >> 8) & 255, value & 255
    return (snap(r) << 16) | (snap(g) << 8) | snap(b)


def check_manifest(project):
    issues = []
    path = os.path.join(project, "manifest.xml")
    if not os.path.isfile(path):
        return [{"level": "error", "check": "manifest", "msg": "manifest.xml not found"}], None
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        return [{"level": "error", "check": "manifest", "msg": f"XML parse error: {e}"}], None
    app = root.find("iq:application", NS)
    if app is None:
        return [{"level": "error", "check": "manifest", "msg": "no <iq:application>"}], None
    app_id = app.get("id", "")
    if not re.fullmatch(r"[0-9a-fA-F]{32}", app_id):
        issues.append({"level": "error", "check": "manifest", "msg": f"app id must be 32 hex chars, got '{app_id}'"})
    if app.get("type") != "watchface":
        issues.append({"level": "warning", "check": "manifest", "msg": f"type is '{app.get('type')}', expected 'watchface'"})
    products = [p.get("id") for p in app.findall("iq:products/iq:product", NS)]
    if not products:
        issues.append({"level": "error", "check": "manifest", "msg": "no products listed"})
    if not app.get("launcherIcon"):
        issues.append({"level": "warning", "check": "manifest", "msg": "launcherIcon not set"})
    perms = [p.get("id") for p in app.findall("iq:permissions/iq:uses-permission", NS)]
    return issues, {"id": app_id, "products": products, "permissions": perms,
                    "minApiLevel": app.get("minApiLevel")}


def check_palette(project):
    issues = []
    src = os.path.join(project, "source")
    for dirpath, _, files in os.walk(src):
        for fn in sorted(files):
            if not fn.endswith(".mc"):
                continue
            fp = os.path.join(dirpath, fn)
            with open(fp, encoding="utf-8") as f:
                for n, line in enumerate(f, 1):
                    code = line.split("//", 1)[0]
                    for m in HEX_RE.finditer(code):
                        v = int(m.group(1), 16)
                        if not is_mip_color(v):
                            issues.append({
                                "level": "error", "check": "palette",
                                "msg": f"{os.path.relpath(fp, project)}:{n}: 0x{m.group(1).upper()} is not a MIP color, "
                                       f"nearest is 0x{nearest_mip(v):06X}",
                            })
    return issues


def check_resources(project):
    issues = []
    res = os.path.join(project, "resources")
    for dirpath, _, files in os.walk(res):
        for fn in files:
            if not fn.endswith(".xml"):
                continue
            fp = os.path.join(dirpath, fn)
            try:
                root = ET.parse(fp).getroot()
            except ET.ParseError as e:
                issues.append({"level": "error", "check": "resources", "msg": f"{os.path.relpath(fp, project)}: {e}"})
                continue
            for el in root.iter():
                ref = el.get("filename")
                if ref and not os.path.isfile(os.path.join(dirpath, ref)):
                    issues.append({"level": "error", "check": "resources",
                                   "msg": f"{os.path.relpath(fp, project)}: missing file '{ref}'"})
    return issues


def check_location(project):
    path = os.path.join(project, "resources", "settings", "properties.xml")
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as f:
        xml = f.read()
    vals = {}
    for key in ("Lat", "Lon"):
        m = re.search(r'<property id="%s" type="float">([^<]*)</property>' % key, xml)
        if m:
            try:
                vals[key] = float(m.group(1))
            except ValueError:
                vals[key] = None
    if any(v not in (None, 0.0) for v in vals.values()):
        return [{"level": "warning", "check": "location",
                 "msg": f"Lat/Lon default is {vals.get('Lat')}, {vals.get('Lon')} (a personal location). "
                        "Fine for sideload testing; run scripts/set_location.py --reset before committing or store export"}]
    return []


def amoled_products(products):
    """Listed products known to be AMOLED. Unknown ids are skipped (release_check reports those)."""
    try:
        with open(DEVICES_FILE, encoding="utf-8") as f:
            devices = json.load(f)["devices"]
    except (OSError, ValueError, KeyError):
        return []  # script copied out of the kit: no device data
    return [p for p in products if devices.get(p, {}).get("display") == "AMOLED"]


def check_amoled(project, products):
    amoled = amoled_products(products)
    if not amoled:
        return []
    for dirpath, _, files in os.walk(os.path.join(project, "source")):
        for fn in files:
            if not fn.endswith(".mc"):
                continue
            with open(os.path.join(dirpath, fn), encoding="utf-8") as f:
                code = re.sub(r"/\*.*?\*/|//[^\n]*", "", f.read(), flags=re.S)
            if re.search(r"\brequiresBurnInProtection\b", code):
                return []
    return [{"level": "warning", "check": "amoled",
             "msg": f"{', '.join(amoled)}: AMOLED, but the source never reads requiresBurnInProtection. "
                    "Add a separate always-on layout (few lit pixels, shifted every minute) before release"}]


def lint(project, mip=False):
    issues, manifest = check_manifest(project)
    issues += check_resources(project)
    issues += check_location(project)
    issues += check_amoled(project, (manifest or {}).get("products", []))
    if mip:
        issues += check_palette(project)
    return {"project": project, "manifest": manifest, "issues": issues,
            "ok": not any(i["level"] == "error" for i in issues)}


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        sys.exit(2)
    result = lint(args[0], mip="--mip" in sys.argv)
    if "--json" in sys.argv:
        print(json.dumps(result, indent=2))
    else:
        for i in result["issues"]:
            print(f"[{i['level']}] {i['check']}: {i['msg']}")
        print("OK" if result["ok"] else "FAILED")
    sys.exit(0 if result["ok"] else 1)
