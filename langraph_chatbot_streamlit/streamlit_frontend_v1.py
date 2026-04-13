import streamlit as st

with st.chat_message("user"):
    st.text("Hi")
    
with st.chat_message("assistant"):
    st.text("Hi, How can I help you?")

user_message= st.chat_input('Type here')

if user_message:
    with st.chat_message("user"):
        st.text(user_message)