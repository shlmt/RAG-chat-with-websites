

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage

def get_response(user_query):
    return user_query+"? I dont know."

st.set_page_config(
     page_title="Chat with Any Website",
     page_icon="🤖",
     layout="wide",
     initial_sidebar_state="expanded"
)

st.title = "🤖 Chat with Any Website"
    
with st.sidebar:
    st.header("Settings")
    website_url = st.text_input("Website Url")

if "chat_history" not in st.session_state:
    # streamlit reruns the entire script on every user interaction,
    # so we store the chat history in session_state to persist it across reruns.
    st.session_state.chat_history = [
        AIMessage("How can I help you?")
    ]


if website_url is None or website_url == "":
    st.info("Please enter a website URL")

else:
    chat_history = st.session_state.chat_history
    user_query = st.chat_input("type your prompt here...")

    if user_query is not None and user_query != '':
        chat_history.append(HumanMessage(user_query))

        response = get_response(user_query)
        chat_history.append(AIMessage(response))

    for msg in chat_history:
        if isinstance(msg, AIMessage):
            with st.chat_message("ai"):
                st.write(msg.content)
        elif isinstance(msg, HumanMessage):
            with st.chat_message("human"):
                st.write(msg.content)


