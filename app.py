import os

import pandas as pd
import streamlit as st

from advisor import ask_advisor, get_client
from core import attendance_status

st.set_page_config(page_title="AttendX Lite", page_icon="📚", layout="centered")
st.title("📚 AttendX Lite")
st.caption("Hinglish attendance advisor. Code does the maths, AI explains it.")


def find_api_key():
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return os.getenv("GEMINI_API_KEY")


api_key = find_api_key()
if not api_key:
    st.error("GEMINI_API_KEY not found. See the README for setup.")
    st.stop()

minimum = st.sidebar.slider("Minimum attendance (%)", 50, 95, 75)

st.subheader("Your attendance")
default = pd.DataFrame(
    [
        {"Subject": "DBMS", "Attended": 18, "Total": 20},
        {"Subject": "OS", "Attended": 12, "Total": 20},
        {"Subject": "Maths", "Attended": 15, "Total": 18},
    ]
)
table = st.data_editor(default, num_rows="dynamic", use_container_width=True)

subjects = {}
rows = []
for _, r in table.dropna().iterrows():
    name = str(r["Subject"]).strip()
    attended, total = int(r["Attended"]), int(r["Total"])
    if not name or total <= 0 or attended < 0 or attended > total:
        continue
    subjects[name] = {"attended": attended, "total": total}
    s = attendance_status(attended, total, minimum)
    rows.append(
        {
            "Subject": name,
            "Attendance %": s["percent"],
            "Can still miss": s["can_miss"],
            "Must attend in a row": s["must_attend"],
        }
    )

if rows:
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
else:
    st.warning("Add at least one valid subject (attended cannot be more than total).")
    st.stop()

st.subheader("Ask in Hinglish")
if "history" not in st.session_state:
    st.session_state.history = []

for role, text in st.session_state.history:
    with st.chat_message(role):
        st.write(text)

question = st.chat_input("e.g. kal OS ki class skip kar sakta hoon?")
if question:
    st.session_state.history.append(("user", question))
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        with st.spinner("Soch raha hoon..."):
            client = get_client(api_key)
            answer = ask_advisor(client, question, subjects, minimum)
        st.write(answer)
    st.session_state.history.append(("assistant", answer))
