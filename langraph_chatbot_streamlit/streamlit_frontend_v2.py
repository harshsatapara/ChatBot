import streamlit as st

if not st.session_state.get("message_history"):
    st.session_state["message_history"] = []

#message_history = []

for message in st.session_state["message_history"]:
    with st.chat_message(message.get("role")):
        st.text(message.get("content"))

user_message= st.chat_input('Type here')

if user_message:
    st.session_state["message_history"].append({"role": "user","content": user_message})
    with st.chat_message("user"):
        st.text(user_message)
    st.session_state["message_history"].append({"role": "assistant","content": user_message})
    with st.chat_message("assistant"):
        st.text(user_message)