import streamlit as st
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage
import uuid


################################ Utility functions ##############################
def generate_session_id():
    return str(uuid.uuid4())


def get_default_thread_name():
    return f"Chat {len(st.session_state['chat_threads']) + 1}"


def add_thread(thread_id, thread_name):
    exists = any(thread["thread_id"] == thread_id for thread in st.session_state["chat_threads"])
    if not exists:
        st.session_state["chat_threads"].append(
            {"thread_id": thread_id, "thread_name": thread_name.strip() or "New Chat"}
        )


def rename_thread(thread_id, new_name):
    cleaned_name = new_name.strip() or "New Chat"
    for thread in st.session_state["chat_threads"]:
        if thread["thread_id"] == thread_id:
            thread["thread_name"] = cleaned_name
            break


def get_current_thread():
    for thread in st.session_state["chat_threads"]:
        if thread["thread_id"] == st.session_state["thread_id"]:
            return thread
    return None


def reset_chat(thread_name=None):
    thread_id = generate_session_id()
    thread_name = (thread_name or "").strip() or get_default_thread_name()
    st.session_state["thread_id"] = thread_id
    add_thread(thread_id, thread_name)
    st.session_state["message_history"] = []
    st.session_state["thread_name_input"] = thread_name


def load_conversation(thread_id):
    messages = chatbot.get_state(config={"configurable": {"thread_id": thread_id}}).values.get("messages", [])
    return messages


################################ Session setup ##############################
if "message_history" not in st.session_state:
    st.session_state["message_history"] = []

if "chat_threads" not in st.session_state:
    st.session_state["chat_threads"] = []

if "thread_id" not in st.session_state:
    initial_thread_id = generate_session_id()
    initial_thread_name = "New Chat"
    st.session_state["thread_id"] = initial_thread_id
    add_thread(initial_thread_id, initial_thread_name)

current_thread = get_current_thread()
if "thread_name_input" not in st.session_state:
    st.session_state["thread_name_input"] = current_thread["thread_name"] if current_thread else "New Chat"


################################ Sidebar UI ##############################
st.sidebar.title("LangGraph ChatBOT")

with st.sidebar.expander("Create New Chat", expanded=False):
    new_thread_name = st.text_input("Thread name", value="", key="new_thread_name_input")
    if st.button("New Chat"):
        reset_chat(new_thread_name)
        st.rerun()

st.sidebar.header("My Conversations")

for thread in st.session_state.get("chat_threads", [])[::-1]:
    if st.sidebar.button(thread["thread_name"], key=f"thread_{thread['thread_id']}"):
        st.session_state["thread_id"] = thread["thread_id"]
        st.session_state["thread_name_input"] = thread["thread_name"]
        messages = load_conversation(thread["thread_id"])
        tmp_messages = []
        for msg in messages:
            role = "user" if isinstance(msg, HumanMessage) else "assistant"
            tmp_messages.append({"role": role, "content": msg.content})
        st.session_state["message_history"] = tmp_messages
        st.rerun()

current_thread = get_current_thread()
if current_thread:
    st.sidebar.subheader("Rename Current Chat")
    updated_thread_name = st.sidebar.text_input(
        "Thread name",
        value=current_thread["thread_name"],
        key="thread_name_input",
    )
    if st.sidebar.button("Save Thread Name"):
        rename_thread(st.session_state["thread_id"], updated_thread_name)
        st.rerun()


################################ Chat UI ##############################
for message in st.session_state["message_history"]:
    with st.chat_message(message.get("role")):
        st.text(message.get("content"))

user_message = st.chat_input("Type here")

if user_message:
    st.session_state["message_history"].append({"role": "user", "content": user_message})
    with st.chat_message("user"):
        st.text(user_message)

    current_thread = get_current_thread()
    if current_thread and current_thread["thread_name"] in {"New Chat", ""}:
        rename_thread(st.session_state["thread_id"], user_message[:30])

    with st.chat_message("assistant"):
        config = {"configurable": {"thread_id": st.session_state.get("thread_id")}}
        ai_message = st.write_stream(
            message_chunk.content
            for message_chunk, metadata in chatbot.stream(
                {"messages": [HumanMessage(content=user_message)]},
                config=config,
                stream_mode="messages",
            )
        )

    st.session_state["message_history"].append({"role": "assistant", "content": ai_message})
