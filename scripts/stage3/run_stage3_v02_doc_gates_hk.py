# -*- coding: utf-8 -*-
"""Run writing_check, gate_text and writing-gate on the Hong Kong stage-3 v0.2 documents."""
import datetime
import json
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
BASE = HERE.parents[2]
S3 = BASE / "阶段3-B-香港劳工处职业安全及健康统计测量审计"
PY = sys.executable
WRITING_CHECK = r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts\writing_check.py"
GATE_TEXT = r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py"
WRITING_GATE = r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py"

docs = [
    ("manuscript_v02", S3 / "Manuscript_draft_v0.2_HK.md"),
    ("title_page_v02", S3 / "Title_Page_JOEH_v0.2_HK.md"),
    ("strobe_v02", S3 / "STROBE_checklist_en_v2_HK.md"),
    ("supplementary_v02", S3 / "Supplementary_Tables_S1_S7_HK.md"),
    ("numbers_traceability_v02", S3 / "Numbers_traceability_stage3_v02_HK.md"),
    ("argument_chain_v02", S3 / "论证链自检.md"),
    ("ai_use_record_v02", S3 / "AI使用记录.md"),
    ("v02_record", S3 / "阶段3_v0.2_门B_v1裁决落实与文本修订记录_20261231.md"),
    ("repo_sync_record", S3 / "公开仓库同步记录_HK_v0.2_20261231.md"),
]


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return {"cmd": cmd, "returncode": p.returncode, "stdout": p.stdout, "stderr": p.stderr}


out = {"generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "documents": {}}
all_pass = True
for tag, path in docs:
    if not path.exists():
        print(tag, "MISSING", path)
        all_pass = False
        continue
    wc = run([PY, "-X", "utf8", WRITING_CHECK, str(path)])
    gt = run([PY, "-X", "utf8", GATE_TEXT, str(path), "--json"])
    wg = run([PY, "-X", "utf8", WRITING_GATE, str(path), "--json"])
    gt_json = None
    try:
        gt_json = json.loads(gt["stdout"])
    except Exception:
        pass
    wg_json = None
    try:
        wg_json = json.loads(wg["stdout"])
    except Exception:
        pass
    out["documents"][tag] = {"path": str(path), "bytes": path.stat().st_size, "writing_check": wc,
                             "gate_text": gt_json, "gate_text_rc": gt["returncode"],
                             "writing_gate": wg_json, "writing_gate_rc": wg["returncode"]}
    ok = wc["returncode"] == 0 and gt["returncode"] == 0 and wg["returncode"] == 0
    if not ok:
        all_pass = False
    wg_level = None
    ai = None
    if wg_json and isinstance(wg_json, list) and wg_json:
        wg_level = wg_json[0].get("level")
        ai = (wg_json[0].get("ai") or {}).get("ai_score")
    print(tag, "writing_check", wc["returncode"], "gate_text", gt["returncode"], "writing_gate", wg["returncode"], wg_level, "ai", ai)
    if wc["returncode"] != 0:
        print("  wc:", (wc["stdout"] + wc["stderr"]).strip()[:400].replace("\n", " | "))
    if gt["returncode"] != 0:
        print("  gt:", (gt["stdout"] + gt["stderr"]).strip()[:500].replace("\n", " "))
    if wg["returncode"] != 0:
        print("  wg:", (wg["stdout"] + wg["stderr"])[:700])
out["all_pass"] = all_pass
txt = json.dumps(out, ensure_ascii=False, indent=2) + "\n"
(S3 / "stage3_v02_doc_gates_hk.json").write_text(txt, encoding="utf-8")
(HERE / "stage3_v02_doc_gates_hk.json").write_text(txt, encoding="utf-8")
print("all_pass", all_pass)
