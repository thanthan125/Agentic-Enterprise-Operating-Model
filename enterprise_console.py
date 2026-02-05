# ui/enterprise_console.py
import json
import requests
import streamlit as st
from datetime import datetime

API_BASE = "http://127.0.0.1:8000"


def api_post(path: str, payload: dict):
    r = requests.post(f"{API_BASE}{path}", json=payload, timeout=300)
    r.raise_for_status()
    return r.json()


def human_ts(ts: str):
    try:
        return datetime.fromisoformat(ts.replace("Z", "")).strftime("%d %b, %I:%M %p")
    except Exception:
        return ts


st.set_page_config(page_title="Agentic Enterprise OS", layout="wide")
st.title("🏢 Agentic Enterprise OS (Insurance)")

# ---------------- Sidebar ----------------
st.sidebar.header("⚙️ Settings")

model_name = st.sidebar.text_input("Gemini Model (any working)", value="gemini-2.0-flash")

all_agents = [
    "Sales Agent",
    "Marketing Agent",
    "Finance Agent",
    "Operations Agent",
    "Customer Support Agent",
    "Human Resources Agent",
]

selected_agents = st.sidebar.multiselect(
    "Select agents (auto if empty)",
    options=all_agents,
    default=["Finance Agent", "Customer Support Agent", "Operations Agent", "Sales Agent"]
)

budget_mode = st.sidebar.selectbox("Budget constraint", ["reallocate_only", "increase_ok", "decrease_ok"], index=0)
headcount_mode = st.sidebar.selectbox("Headcount constraint", ["none", "reallocate_only", "increase_ok"], index=0)

st.sidebar.markdown("---")
st.sidebar.caption("Tip: fewer agents = faster demo.")

# ---------------- Session state ----------------
if "plan_id" not in st.session_state:
    st.session_state.plan_id = None
if "ceo_messages" not in st.session_state:
    st.session_state.ceo_messages = []
if "last_payload" not in st.session_state:
    st.session_state.last_payload = None

# ---------------- Layout ----------------
left, right = st.columns([1, 1], gap="large")

# ================= LEFT: CEO CHAT =================
with left:
    st.subheader("👩‍💼 CEO Chat")

    for m in st.session_state.ceo_messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    user_msg = st.chat_input("Type a CEO prompt / follow-up...")

    if user_msg:
        st.session_state.ceo_messages.append({"role": "user", "content": user_msg})
        with st.chat_message("user"):
            st.markdown(user_msg)

        # Create plan
        if st.session_state.plan_id is None:
            with st.spinner("Creating plan..."):
                payload = api_post("/ceo/plan", {
                    "prompt": user_msg,
                    "model_name": model_name,
                    "model": model_name,  # compat
                    "constraints": {
                        "budget_change_allowed": budget_mode,
                        "headcount_change_allowed": headcount_mode,
                        "selected_agents": selected_agents
                    }
                })

            st.session_state.plan_id = payload.get("plan_id")
            st.session_state.last_payload = payload

            plan_opts = payload.get("plan_options", [])
            decision = payload.get("final_decision", {})
            status = payload.get("status", "UNKNOWN")

            assistant_text = f"✅ **Plan created** (status: `{status}`)\n\n"
            if plan_opts:
                assistant_text += "### Plan options\n"
                for o in plan_opts:
                    assistant_text += f"- **{o.get('name','Option')}** — Focus: {', '.join(o.get('focus',[]))} | Trade-offs: {', '.join(o.get('tradeoffs',[]))}\n"

            if decision:
                assistant_text += f"\n### Recommended\n**{decision.get('recommended_option','')}** — {decision.get('rationale','')}\n"

            assistant_text += "\n\n➡️ Follow-up like: **Pick Option A** / **Revise with zero hiring** / **Ask Finance to reduce risk**"

            st.session_state.ceo_messages.append({"role": "assistant", "content": assistant_text})
            with st.chat_message("assistant"):
                st.markdown(assistant_text)

        # Continue chat
        else:
            with st.spinner("Consulting necessary agents + updating plan..."):
                payload = api_post("/ceo/chat", {
                    "plan_id": st.session_state.plan_id,
                    "message": user_msg,
                    "model_name": model_name,
                    "model": model_name,
                    "target_agents": []  # empty => auto-select necessary agents
                })

            st.session_state.last_payload = payload

            agents = (payload.get("last_followup", {}) or {}).get("agents_consulted", [])
            status = payload.get("status", "UNKNOWN")
            conflicts = payload.get("conflicts_found", [])

            assistant_text = f"🧠 **Update applied** (status: `{status}`)\n\n"
            assistant_text += f"**Agents consulted:** {', '.join(agents) if agents else 'Auto'}\n\n"
            if conflicts:
                assistant_text += "⚠️ **Conflicts:**\n"
                for c in conflicts[:6]:
                    assistant_text += f"- {c}\n"
            else:
                assistant_text += "✅ No major conflicts detected.\n"

            st.session_state.ceo_messages.append({"role": "assistant", "content": assistant_text})
            with st.chat_message("assistant"):
                st.markdown(assistant_text)

# ================= RIGHT: AGENTS / NEGOTIATION =================
with right:
    st.subheader("🤖 Agents Working + Agreements / Disagreements")

    payload = st.session_state.last_payload
    if not payload:
        st.info("Run a CEO prompt on the left to see agent collaboration.")
    else:
        # Executive snapshot
        st.markdown("### Executive Snapshot")
        rec = (payload.get("final_decision", {}) or {}).get("recommended_option", "")
        rat = (payload.get("final_decision", {}) or {}).get("rationale", "")
        st.write(f"**Recommended:** {rec}" if rec else "**Recommended:** (not set yet)")
        if rat:
            st.caption(rat)

        # --- Negotiation thread
        neg = payload.get("negotiation") or {}
        st.markdown("### 🗣️ Agent-to-Agent Conversation")

        msgs = neg.get("agent_messages") or []
        if msgs:
            for m in msgs:
                stance = m.get("stance", "")
                frm = m.get("from", "")
                to = m.get("to", "all")
                topic = m.get("topic", "")
                text = m.get("message", "")
                st.markdown(f"**{frm} → {to}** · *{stance}* · **{topic}**")
                st.write(text)
                st.markdown("---")
        else:
            st.caption("No negotiation thread yet (run a plan first).")

        # --- Agreements
        st.markdown("### ✅ Agreements")
        agreements = neg.get("agreements") or []
        if agreements:
            for a in agreements:
                st.success(f"**{a.get('topic','')}** — {a.get('decision','')} (by: {', '.join(a.get('who',[]))})")
        else:
            st.write("No agreements extracted yet.")

        # --- Disagreements
        st.markdown("### ⚠️ Disagreements")
        disagreements = neg.get("disagreements") or []
        if disagreements:
            for d in disagreements:
                st.warning(f"**{d.get('topic','')}**")
                sides = d.get("sides") or []
                for s in sides:
                    st.write(f"- **{s.get('agent','')}**: {s.get('position','')}")
                st.caption(f"Resolution: {d.get('resolution','')}")
        else:
            st.write("No disagreements extracted yet.")

        if neg.get("final_alignment_summary"):
            st.markdown("### 🧾 Alignment Summary")
            st.info(neg["final_alignment_summary"])

        st.markdown("---")
        st.caption(f"Plan ID: {payload.get('plan_id')}")
