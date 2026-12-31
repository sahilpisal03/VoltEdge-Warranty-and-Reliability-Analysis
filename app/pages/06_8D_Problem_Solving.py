"""VoltEdge — Page 6: 8D Problem Solving Workspace (JSON export/import)."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import json
from datetime import date

import streamlit as st

from app.components.branding import apply_page_setup, render_footer
from app.components.sidebar import render_sidebar

st.set_page_config(page_title="VoltEdge | 8D Problem Solving", page_icon="⚡", layout="wide")
render_sidebar()
apply_page_setup(
    "8D Problem Solving Workspace",
    "Structured D0–D8 engineering investigation record with action tracking and JSON export/import.",
)

DISCIPLINES = [
    ("D0", "Plan & Prepare"),
    ("D1", "Establish the Team"),
    ("D2", "Describe the Problem"),
    ("D3", "Interim Containment Actions"),
    ("D4", "Root-Cause Analysis & Verification"),
    ("D5", "Select Permanent Corrective Actions"),
    ("D6", "Implement & Validate Corrective Actions"),
    ("D7", "Prevent Recurrence"),
    ("D8", "Recognize Team & Close"),
]
STATUSES = ["Not Started", "In Progress", "Under Review", "Completed"]
REQUIRED_KEYS = {"title", "steps", "actions"}


def _default_record() -> dict:
    return {
        "title": "Candidate Investigation: Contact Overheating (Synthetic Template)",
        "product_focus": "VE-MCB-032 / VE-MCCB-250 (candidate — not confirmed)",
        "created_date": date.today().isoformat(),
        "steps": {
            code: {
                "name": name,
                "status": "In Progress" if code in ("D0", "D2") else "Not Started",
                "notes": (
                    "Synthetic portfolio template only. Document observed failure frequency and verify before concluding."
                    if code == "D2"
                    else ""
                ),
            }
            for code, name in DISCIPLINES
        },
        "actions": [
            {
                "discipline": "D2",
                "action": "Review batch inspection records and contact resistance test logs (candidate verification)",
                "owner": "Reliability Engineer (TBD)",
                "target_date": date.today().isoformat(),
                "status": "Not Started",
            }
        ],
    }


MAX_UPLOAD_BYTES = 1_048_576  # 1 MB limit for 8D JSON imports.
ACTION_KEYS = {"discipline", "action", "owner", "target_date", "status"}
VALID_STEP_CODES = {code for code, _ in DISCIPLINES}


def _validate_record(payload: object) -> tuple[bool, str]:
    if not isinstance(payload, dict):
        return False, "JSON root must be an object."
    missing = REQUIRED_KEYS - set(payload.keys())
    if missing:
        return False, f"Missing required keys: {sorted(missing)}"
    if not isinstance(payload["title"], str):
        return False, "'title' must be a string."
    if "product_focus" in payload and not isinstance(payload["product_focus"], str):
        return False, "'product_focus' must be a string."
    if not isinstance(payload["steps"], dict) or not isinstance(payload["actions"], list):
        return False, "'steps' must be an object and 'actions' must be a list."
    for code, _ in DISCIPLINES:
        step = payload["steps"].get(code)
        if not isinstance(step, dict):
            return False, f"Missing or invalid discipline step '{code}'."
        if step.get("status") not in STATUSES:
            return False, f"Step '{code}' has invalid status '{step.get('status')}'."
        if not isinstance(step.get("notes", ""), str):
            return False, f"Step '{code}' notes must be a string."
    for idx, act in enumerate(payload["actions"]):
        if not isinstance(act, dict):
            return False, f"Action #{idx + 1} must be an object."
        act_missing = ACTION_KEYS - set(act.keys())
        if act_missing:
            return False, f"Action #{idx + 1} missing keys: {sorted(act_missing)}"
        if act["discipline"] not in VALID_STEP_CODES:
            return False, f"Action #{idx + 1} has invalid discipline '{act['discipline']}'."
        if act["status"] not in STATUSES:
            return False, f"Action #{idx + 1} has invalid status '{act['status']}'."
        if not all(isinstance(act[k], str) for k in ("action", "owner", "target_date")):
            return False, f"Action #{idx + 1} fields 'action', 'owner', and 'target_date' must be strings."
    return True, "Valid 8D record."


if "eight_d_record" not in st.session_state:
    st.session_state["eight_d_record"] = _default_record()

st.warning(
    "Session-only workspace: Changes are stored temporarily in your browser session and are not saved to a cloud database. "
    "Use **Export JSON** to save your work permanently.",
    icon="ℹ️",
)
st.markdown(
    '<div class="ve-note"><strong>Analytical integrity:</strong> VoltEdge does not automatically assign engineering root causes '
    'from synthetic failure-mode counts. Root causes must be documented and validated by the engineering team in D4.</div>',
    unsafe_allow_html=True,
)

# Import / Export / Reset controls
record = st.session_state["eight_d_record"]
t1, t2, t3 = st.columns([2, 2, 1])
with t1:
    st.download_button(
        label="Export 8D Record (JSON)",
        data=json.dumps(record, indent=2).encode("utf-8"),
        file_name="voltedge_8d_investigation.json",
        mime="application/json",
        width="stretch",
    )
with t2:
    uploaded = st.file_uploader("Import 8D JSON (max 1 MB)", type=["json"], label_visibility="collapsed")
    if uploaded is not None:
        raw_bytes = uploaded.read()
        if len(raw_bytes) > MAX_UPLOAD_BYTES:
            st.error("File exceeds the 1 MB upload limit for 8D JSON records.")
        else:
            try:
                loaded = json.loads(raw_bytes.decode("utf-8"))
                ok, msg = _validate_record(loaded)
                if ok:
                    st.caption(f"Validated: `{loaded['title']}` ({len(loaded['actions'])} actions)")
                    if st.button("Confirm & Apply Imported 8D", key="confirm_8d_import", width="stretch"):
                        st.session_state["eight_d_record"] = loaded
                        st.success("Imported 8D record applied.")
                        st.rerun()
                else:
                    st.error(f"Invalid 8D JSON: {msg}")
            except (json.JSONDecodeError, UnicodeDecodeError) as exc:
                st.error(f"Could not parse JSON file: {exc}")
with t3:
    if st.button("New Blank 8D", width="stretch"):
        blank = _default_record()
        blank["title"] = "New 8D Investigation"
        for code, _ in DISCIPLINES:
            blank["steps"][code]["status"] = "Not Started"
            blank["steps"][code]["notes"] = ""
        blank["actions"] = []
        st.session_state["eight_d_record"] = blank
        st.rerun()

# Metadata
m1, m2 = st.columns(2)
record["title"] = m1.text_input("Investigation Title", value=record["title"])
record["product_focus"] = m2.text_input("Product / Scope (Candidate)", value=record.get("product_focus", ""))

# Progress tracker
completed = sum(1 for code, _ in DISCIPLINES if record["steps"][code].get("status") == "Completed")
in_prog = sum(1 for code, _ in DISCIPLINES if record["steps"][code].get("status") in ("In Progress", "Under Review"))
st.markdown(f"**8D Progress:** `{completed}/9 Completed` · `{in_prog} Active`")
st.progress(completed / len(DISCIPLINES))

# D0 - D8 cards
for code, name in DISCIPLINES:
    step = record["steps"][code]
    cur_status = step.get("status", "Not Started")
    status_idx = STATUSES.index(cur_status) if cur_status in STATUSES else 0
    with st.expander(f"{code} — {name}  [{cur_status}]", expanded=(code in ("D2", "D4"))):
        s_col1, s_col2 = st.columns([1, 3])
        step["status"] = s_col1.selectbox("Status", STATUSES, index=status_idx, key=f"8d_status_{code}")
        step["notes"] = s_col2.text_area(
            "Notes, Evidence & Validation Findings",
            value=step.get("notes", ""),
            height=90,
            key=f"8d_notes_{code}",
            placeholder="Record evidence, verification results, or team notes...",
        )

# Action tracker
st.markdown('<div class="ve-section">Corrective & Containment Action Tracker</div>', unsafe_allow_html=True)
with st.form("add_8d_action", clear_on_submit=True):
    ac1, ac2, ac3, ac4, ac5 = st.columns([1, 3, 2, 1.5, 1.5])
    a_disc = ac1.selectbox("Step", [c for c, _ in DISCIPLINES])
    a_text = ac2.text_input("Action description")
    a_owner = ac3.text_input("Owner")
    a_due = ac4.date_input("Target date", value=date.today())
    a_status = ac5.selectbox("Action status", STATUSES)
    if st.form_submit_button("Add Action") and a_text.strip():
        record["actions"].append(
            {
                "discipline": a_disc,
                "action": a_text.strip(),
                "owner": a_owner.strip() or "Unassigned",
                "target_date": a_due.isoformat(),
                "status": a_status,
            }
        )
        st.rerun()

if record["actions"]:
    st.dataframe(record["actions"], width="stretch", hide_index=True)
else:
    st.info("No action items recorded yet.")

render_footer()
