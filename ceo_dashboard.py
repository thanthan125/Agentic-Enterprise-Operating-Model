import time
import requests
import streamlit as st

API = "http://127.0.0.1:8000"

st.set_page_config(page_title="Agentic Enterprise – CEO Console", layout="wide")

st.title("🏢 Agentic Enterprise Operating Model (Insurance)")
st.caption("CEO prompts → agents collaborate → governance + approvals → measurable plan with auditability")

# Sidebar controls
st.sidebar.header("Run Settings")
model = st.sidebar.text_input("Gemini model", value="gemini-2.0-flash")
demo_mode = st.sidebar.toggle("Demo mode (faster, no revisions)", value=True)

ceo_prompt = st.text_area(
    "CEO Prompt",
    value="Improve quarterly retention by 8% without increasing CAC",
    height=100
)

constraints = {
    "cac_change_allowed": 0,
    "budget_change_allowed": 0,
    "headcount_change_allowed": "limited",
    "compliance_required": True,
    "demo_mode": demo_mode
}

run = st.button("🚀 Run Enterprise Plan")

col1, col2 = st.columns([1, 1])

# Containers
with col1:
    st.subheader("🧠 Live Agent Collaboration")
    live_box = st.empty()
    agent_cols = st.columns(3)
    agent_status = {
        "Sales Agent": "idle",
        "Marketing Agent": "idle",
        "Finance Agent": "idle",
        "Operations Agent": "idle",
        "Customer Support Agent": "idle",
        "Human Resources Agent": "idle"
    }

    def render_agent_cards():
        names = list(agent_status.keys())
        for i in range(6):
            with agent_cols[i % 3]:
                status = agent_status[names[i]]
                emoji = "🟩" if status == "done" else ("🟨" if status == "running" else "⬜")
                st.markdown(f"**{emoji} {names[i]}**  \nStatus: `{status}`")

with col2:
    st.subheader("✅ CEO Dashboard Output")
    output_box = st.empty()

st.divider()
st.subheader("🛡️ Approvals Queue")
approvals_box = st.empty()

st.subheader("📜 Audit Log (Traceability)")
audit_box = st.empty()

def fetch_audit(limit=50):
    return requests.get(f"{API}/audit", params={"limit": limit}).json()

def fetch_approvals():
    return requests.get(f"{API}/approvals").json()

def pretty_event(e):
    return f"[{e['ts']}] **{e['event_type']}** → {str(e['payload'])[:250]}..."

if run:
    # Reset UI
    for k in agent_status:
        agent_status[k] = "idle"

    output_box.info("Running… Agents are working.")
    approvals_box.info("No approvals loaded yet.")
    audit_box.info("Waiting for audit events…")
    render_agent_cards()

    # Start plan (blocking request, but we still animate by polling audit in parallel)
    # Hacky: start request in background-like way by sending it and polling while waiting.
    # Streamlit doesn't do true threads nicely; we poll logs first, then show final.
    payload = {
        "ceo_prompt": ceo_prompt,
        "model": model,
        "constraints": constraints
    }

    # Fire request (synchronous)
    # While it runs, we can still poll audit logs in a loop if backend is already logging.
    # We'll do a quick pre-poll then post-poll.
    start_time = time.time()

    # Pre-poll loop for a few seconds to show early tool calls
    for _ in range(6):
        events = fetch_audit(30)
        audit_box.markdown("\n\n".join(pretty_event(e) for e in events[:15]))
        time.sleep(0.8)

    # Run plan
    resp = requests.post(f"{API}/ceo/plan", json=payload)
    if resp.status_code != 200:
        output_box.error(f"Error: {resp.status_code} {resp.text}")
    else:
        data = resp.json()

        # Mark agents done (since plan returned)
        for k in agent_status:
            agent_status[k] = "done"
        render_agent_cards()

        # Show CEO dashboard
        output_box.success("Plan ready ✅")
        output_box.json({
            "plan_id": data["plan_id"],
            "status": data["status"],
            "conflicts_found": data["conflicts_found"],
            "approvals_required": data["approvals_required"],
            "plan_options": data["plan_options"]
        })

        # Show department plans (tabs)
        tabs = st.tabs([p["agent_name"] for p in data["department_plans"]])
        for t, p in zip(tabs, data["department_plans"]):
            with t:
                st.write("### Plan Steps")
                st.write(p["plan_steps"])
                st.write("### KPIs")
                st.json(p["kpis"])
                st.write("### Citations (Internal)")
                st.write(p.get("citations_internal", []))
                st.write("### Citations (External)")
                st.write(p.get("citations_external", []))
                st.write("### Confidence")
                st.progress(p.get("confidence", 0.5))

        # Approvals queue
        approvals = fetch_approvals()
        approvals_box.json(approvals)

        # Audit log
        events = fetch_audit(60)
        audit_box.markdown("\n\n".join(pretty_event(e) for e in events[:25]))
