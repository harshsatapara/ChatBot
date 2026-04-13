import streamlit as st
from langgraph_backend import chatbot
from langchain_core.messages import SystemMessage, HumanMessage, BaseMessage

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

    config = {"configurable":{"thread_id":"1"}}
    response = chatbot.invoke({"messages" : [HumanMessage(content=user_message)]},config=config)
    AI_response= response["messages"][-1].content
    st.session_state["message_history"].append({"role": "assistant","content": AI_response})
    with st.chat_message("assistant"):
        st.text(AI_response)