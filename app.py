import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage
from langchain_community.document_loaders import WebBaseLoader

# Split text into meaningful chunks while preserving context.
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma, VectorStore
from langchain_community.embeddings import GPT4AllEmbeddings

# from langchain_google_genai.embeddings import GoogleGenerativeAIEmbeddings
from langchain_google_genai.llms import GoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.chains.retrieval import create_retrieval_chain
from langchain.chains import create_history_aware_retriever
from langchain.chains.combine_documents import create_stuff_documents_chain
import chromadb
from dotenv import load_dotenv
import os

load_dotenv()

llm = GoogleGenerativeAI(model="gemini-pro")

def get_vectorstore_from_url(url):
    loader = WebBaseLoader(url)
    document = loader.load()

    text_splitter = RecursiveCharacterTextSplitter()
    chunks = text_splitter.split_documents(document)

    client = chromadb.PersistentClient(path="./chroma_db")

    embeddings = GPT4AllEmbeddings()
    # embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-2-preview")

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        client=client,
        persist_directory="./chroma_db",
    )
    # vector_store = Chroma.from_documents(chunks, GoogleGenerativeAIEmbeddings(model="models/embedding-001"))

    return vector_store


def get_context_retriever_chain(vector_store: VectorStore):
    print('get_context_retriever_chain')
    retriever = vector_store.as_retriever()

    prompt = ChatPromptTemplate.from_messages([
        MessagesPlaceholder(variable_name="chat_history"),
        ("user", "{input}"),
        # Reformulate the user's request using chat history to improve retrieval accuracy.
        (
            "system",
            "Given the above conversation, generate a search query to look up in order to get information relevant to the conversation",
        ),
    ])

    retriever_chain = create_history_aware_retriever(llm, retriever, prompt)

    return retriever_chain


def get_conversational_rag_chain(retriever_chain):
    print("get_conversational_rag_chain")
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "Answer the user's questions based on the below context:\n\n{context}",
            ),
            MessagesPlaceholder(variable_name="chat_history"),
            ("user", "{input}"),
        ]
    )

    stuff_chain = create_stuff_documents_chain(llm, prompt)

    return create_retrieval_chain(retriever_chain, stuff_chain)


def get_response(user_input):
    print('get response')
    retriever_chain = get_context_retriever_chain(st.session_state.vector_store)
    conversation_rag_chain = get_conversational_rag_chain(retriever_chain)

    response = conversation_rag_chain.invoke(
        {"chat_history": st.session_state.chat_history, "input": user_input}
    )

    print(response)
    return response["answer"]
    

st.set_page_config(
    page_title="Chat with Any Website",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title = "🤖 Chat with Any Website"

with st.sidebar:
    st.header("Settings")
    website_url = st.text_input("Website Url")

if website_url is None or website_url == "":
    st.info("Please enter a website URL")

else:
    # streamlit reruns the entire script on every user interaction,
    # so we store the chat history in session_state to persist it across reruns.
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = [AIMessage("How can I help you?")]
    if "vector_store" not in st.session_state and (
        "website_url" not in st.session_state
        or st.session_state.website_url != website_url
    ):
        st.session_state.vector_store = get_vectorstore_from_url(website_url)
        st.session_state.website_url = website_url

    user_query = st.chat_input("type your prompt here...")
    
    for msg in st.session_state.chat_history:
        if isinstance(msg, AIMessage):
            with st.chat_message("ai"):
                st.write(msg.content)
        elif isinstance(msg, HumanMessage):
            with st.chat_message("human"):
                st.write(msg.content)
    
    if user_query is not None and user_query != "":

        st.session_state.chat_history.append(HumanMessage(user_query))

        response = get_response(user_query)
        st.session_state.chat_history.append(AIMessage(response))

