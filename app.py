

import streamlit as st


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

user_query = st.chat_input("type your prompt here...")

with st.chat_message('ai'):
    st.write("How can I help you?")

if user_query is not None and user_query != '':

    with st.chat_message('human'):
        st.write(user_query)

    response = get_response(user_query)
    
    with st.chat_message('ai'):
        st.write(response)

