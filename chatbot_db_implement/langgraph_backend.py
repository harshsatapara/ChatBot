from langgraph.graph import StateGraph, START,END
from typing import TypedDict,Annotated
from langchain_core.messages import SystemMessage, HumanMessage, BaseMessage
from langchain_community.chat_models.oci_generative_ai import (
    ChatOCIGenAI,
    CohereProvider,
    MetaProvider,
)
from dotenv import load_dotenv
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph.message import add_messages
import operator
from langchain_openai import ChatOpenAI

load_dotenv()

model = ChatOpenAI()

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage],add_messages]

def chat_node(state: ChatState):
    messages = state.get("messages")

    response = model.invoke(messages)

    return {"messages" : [response]}

checkpointer = MemorySaver()
graph = StateGraph(ChatState)

graph.add_node("chat_node",chat_node)

graph.add_edge(START,"chat_node")
graph.add_edge("chat_node",END)

chatbot = graph.compile(checkpointer=checkpointer)

# config = {"configurable":{"thread_id":"1"}}

# if __name__ == "__main__":
#     for message_chunk, metadata in chatbot.stream(
#         {"messages" : [HumanMessage(content="Write a 500 word blog on cricket.")]},
#         config=config,
#         stream_mode="messages",
#     ):
#         if message_chunk.content:
#             print(message_chunk.content, end="", flush=True)
