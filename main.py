"""Streamlit UI for the agent in main.py. main.py itself is not modified."""
import ast
import queue
import threading
from pathlib import Path

import streamlit as st

AGENT_FILE = Path(__file__).with_name("using_create_agent.py")  # change if your file has another name


class Bridge:
    """Passes approval questions and answers between the agent thread and the page."""

    def __init__(self):
        self.events = queue.Queue()
        self.answers = queue.Queue()
        self.lock = threading.Lock()  # one approval question at a time

    def ask(self, prompt=""):
        """Stands in for input() inside your code."""
        with self.lock:
            self.events.put(("ask", prompt))
            return self.answers.get()


def load_agent(bridge):
    """Run your file without its terminal `while True` loop."""
    tree = ast.parse(AGENT_FILE.read_text(encoding="utf-8"))
    tree.body = [node for node in tree.body if not isinstance(node, ast.While)]
    namespace = {
        "__name__": "agent_module",
        "__file__": str(AGENT_FILE),
        "input": bridge.ask,
    }
    exec(compile(tree, str(AGENT_FILE), "exec"), namespace)
    return namespace["agent"]


def run_agent(agent, bridge, query):
    """Background thread: no Streamlit calls here."""
    try:
        response = agent.invoke({"messages": [{"role": "user", "content": query}]})
        bridge.events.put(("done", response["messages"][-1].content))
    except Exception as error:
        bridge.events.put(("done", f"Something went wrong: {error}"))


st.set_page_config(page_title="Weather and news agent", page_icon="🌦️")
st.title("🌦️ Weather and news agent")
st.caption("Ask about a city. You approve each tool before it runs.")

state = st.session_state
if "agent" not in state:
    state.bridge = Bridge()
    state.agent = load_agent(state.bridge)
    state.history = []
    state.busy = False
    state.question = None
    state.question_id = 0

for role, text in state.history:
    with st.chat_message(role):
        st.markdown(text)

query = st.chat_input("What's the weather in Pune?", disabled=state.busy)
if query:
    state.history.append(("user", query))
    state.busy = True
    threading.Thread(
        target=run_agent, args=(state.agent, state.bridge, query), daemon=True
    ).start()
    st.rerun()

if state.busy:
    if state.question is None:
        with st.spinner("Thinking..."):
            kind, value = state.bridge.events.get()
        if kind == "ask":
            state.question = value
            state.question_id += 1
        else:
            state.history.append(("assistant", value))
            state.busy = False
        st.rerun()

    st.warning(state.question.replace("enter (yes/no) :", "").strip() + "?")
    yes, no = st.columns(2)
    approved = yes.button("Allow", key=f"yes{state.question_id}", type="primary", use_container_width=True)
    denied = no.button("Deny", key=f"no{state.question_id}", use_container_width=True)
    if approved or denied:
        state.question = None
        state.bridge.answers.put("yes" if approved else "no")
        st.rerun()