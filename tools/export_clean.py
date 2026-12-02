"""Clean n8n workflow exports for the public repo.

Usage (from the repo root):
  docker exec local-n8n sh -c "rm -rf /tmp/wfexp && n8n export:workflow --all --separate --output=/tmp/wfexp/"
  docker cp local-n8n:/tmp/wfexp/. <export-folder>
  python tools/export_clean.py <export-folder>

Keeps only the VYRON workflows, drops run data and owner info, and swaps private
values (phones, domain, sheet/Drive IDs, instance name) for placeholders.
Put the real values back after importing (see workflows/README.md).
"""
import json, os, re, sys, glob

WORKFLOWS = {  # id -> file name
    "OqcYqEroELCC63ea": "01-main",
    "p2ReNATY4R1LHOKy": "02-whatsapp-input",
    "O7YAGn6KlSMSHeTC": "03-buffer-15s",
    "B3HJoh1DgC8V2m7J": "04-log-food",
    "aBYmY9vWDTXLE4hU": "05-save-note",
    "EvOJJeb9AQtip8O9": "06-workout-form",
    "9I1bfsGbwYGCHmWk": "07-measure-form",
    "vOtUOWh5SxeOqTU1": "08-vyron-links",
    "GlkcU13FRdCx7ddo": "09-clients-9pm",
    "fQ2PgBWsDyDRECVT": "10-coach-report-1155pm",
    "zGZGNbVkgmarezX1": "11-coach-summary",
    "XdlIbi2fL0XhNVec": "12-dashboard",
    "E8PVSNvoRtI0ngfM": "13-error-alert",
    "tYPncBiT39bvPtOy": "14-public-pages",
}

PRIVATE = os.environ.get("VYRON_PRIVATE_MAP")  # optional JSON file {"real": "placeholder"}
REPLACE = {}
if PRIVATE and os.path.exists(PRIVATE):
    REPLACE.update(json.load(open(PRIVATE, encoding="utf-8-sig")))

PHONE = re.compile(r"(?<!\d)20(?:10|11|12|15)\d{8}(?!\d)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
SUSPECT = re.compile(r"(password|passwd|secret|token|api[_-]?key|bearer\s|sk-[a-z0-9]|AIza[0-9A-Za-z_-]{10})", re.I)
KEEP_NODE = ("id", "name", "type", "typeVersion", "position", "parameters", "credentials", "webhookId",
             "disabled", "onError", "alwaysOutputData", "executeOnce", "retryOnFail", "maxTries",
             "waitBetweenTries", "notes", "notesInFlow")

findings = []

def clean(v, where):
    if isinstance(v, dict):
        return {k: clean(x, f"{where}.{k}") for k, x in v.items()}
    if isinstance(v, list):
        return [clean(x, f"{where}[{i}]") for i, x in enumerate(v)]
    if isinstance(v, str):
        for real, ph in REPLACE.items():
            v = v.replace(real, ph)
        for m in PHONE.findall(v):
            findings.append(("phone", where, m))
        for m in EMAIL.findall(v):
            findings.append(("email", where, m))
        for m in SUSPECT.findall(v):
            findings.append(("suspect", where, m if isinstance(m, str) else m[0]))
    return v

def main(src, dst):
    os.makedirs(dst, exist_ok=True)
    by_id = {}
    for p in glob.glob(os.path.join(src, "*.json")):
        d = json.load(open(p, encoding="utf-8"))
        by_id[d["id"]] = d
    for wid, fname in WORKFLOWS.items():
        d = by_id[wid]
        out = {
            "name": d["name"],
            "nodes": [{k: n[k] for k in KEEP_NODE if k in n} for n in d["nodes"]],
            "connections": d["connections"],
            "settings": {k: v for k, v in (d.get("settings") or {}).items() if k in ("executionOrder", "timezone", "callerPolicy", "binaryMode")},
        }
        out = clean(out, fname)
        with open(os.path.join(dst, fname + ".json"), "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
        print("wrote", fname, len(out["nodes"]), "nodes")
    for kind, where, val in findings:
        print("CHECK", kind, where, val[:60])

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "..", "workflows"))
