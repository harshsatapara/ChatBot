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

    #config = {"configurable":{"thread_id":"1"}}
    #response = chatbot.invoke({"messages" : [HumanMessage(content=user_message)]},config=config)
    #AI_response= response["messages"][-1].content
    with st.chat_message("assistant"):
        config = {"configurable":{"thread_id":"1"}}
        ai_message = st.write_stream(
                message_chunk.content for message_chunk,metadata in chatbot.stream(
                    {"messages" : [HumanMessage(content=user_message)]},
                    config=config,stream_mode="messages"
                )
            )
        st.session_state["message_history"].append({"role": "assistant","content": ai_message})
    # try:
        
    #     response = []
    #     for message_chunk, metadata in chatbot.stream({"messages" : [HumanMessage(content=user_message)]},config=config,stream_mode="messages"):
    #         if message_chunk.content:
    #             response.append(message_chunk.content)
    #             with st.chat_message("assistant"):
    #                 st.text(message_chunk.content)    #print(message_chunk.content,end="",flush=True)
    #     st.session_state["message_history"].append({"role": "assistant","content": "".join(response)})
    # except Exception as e:
    #     None
