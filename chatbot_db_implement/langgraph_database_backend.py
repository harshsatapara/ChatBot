from langgraph.graph import StateGraph, START,END
from typing import TypedDict,Annotated
from langchain_core.messages import SystemMessage, HumanMessage, BaseMessage
from langchain_openai import ChatOpenAI
from langchain_community.chat_models.oci_generative_ai import (
    ChatOCIGenAI,
    CohereProvider,
    MetaProvider,
)
from dotenv import load_dotenv
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
import operator
import sqlite3
import os
from pathlib import Path 

load_dotenv(dotenv_path=Path(__file__).with_name(".env"), override=True)
os.environ["LANGCHAIN_PROJECT"] = "Chatbot-Project"

class SafeMetaProvider(MetaProvider):
    """Handle terminal Meta streaming events that omit message.content."""

    def chat_stream_to_text(self, event_data: dict) -> str:
        message = event_data.get("message") or {}
        content = message.get("content") or []
        if not content:
            return ""

        first_item = content[0] or {}
        return first_item.get("text", "")

    def is_chat_stream_end(self, event_data: dict) -> bool:
        message = event_data.get("message") or {}
        return ("message" not in event_data) or (
            event_data.get("finishReason") is not None
            and not message.get("content")
        )


class SafeChatOCIGenAI(ChatOCIGenAI):
    @property
    def _provider_map(self):
        return {
            "cohere": CohereProvider(),
            "meta": SafeMetaProvider(),
        }


model = ChatOpenAI(
                    model="gpt-4o"
                )

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage],add_messages]

def chat_node(state: ChatState):
    messages = state.get("messages")

    response = model.invoke(messages)

    return {"messages" : [response]}

from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "chatbot.db"

conn = sqlite3.connect(DB_PATH,check_same_thread=False) #,database='chatbot.db'

checkpointer = SqliteSaver(conn=conn)

graph = StateGraph(ChatState)

graph.add_node("chat_node",chat_node)

graph.add_edge(START,"chat_node")
graph.add_edge("chat_node",END)

chatbot = graph.compile(checkpointer=checkpointer)

def retrieve_threads():
    threads = set()
    for checkpoint in checkpointer.list(None):
        threads.add(checkpoint.config["configurable"].get("thread_id"))
    return list(threads)
# config = {"configurable":{"thread_id":"2"}}

# response = chatbot.invoke(
#         {"messages" : [HumanMessage(content="What is my name?")]},
#         config=config
#     )

# print(response)