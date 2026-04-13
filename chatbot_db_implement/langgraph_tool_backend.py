from langgraph.graph import StateGraph,START,END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage,SystemMessage,BaseMessage
from langgraph.graph.message import add_messages

from langgraph.prebuilt import ToolNode,tools_condition
from ddgs import DDGS
from langchain_core.tools import tool
from langgraph.checkpoint.sqlite import SqliteSaver
from dotenv import load_dotenv
from typing import TypedDict,Annotated
from pathlib import Path
import sqlite3
import requests

load_dotenv()
llm = ChatOpenAI()


# tools creation
api_key = "<<api_key>>"
@tool
def search_tool(query: str) -> str:
    """DuckDuckGoSearchRun module to search any query over web and provide the response back."""
    with DDGS() as ddgs:
        results = ddgs.text(query, max_results=5)
        if not results:
            return "No results found."
        return "\n\n".join(
            f"Title: {r['title']}\nURL: {r['href']}\nSummary: {r['body']}"
            for r in results
        )
        
@tool
def calculator(first_number: float , second_number: float , operator: str) -> float:
    """Perform basic arithmetic operation on two numbers.
    Supported Operations are: add , sub, mul, div
    """
    if operator.lower() == "add":
        result = first_number + second_number
    elif operator.lower() == "sub":
        result = first_number - second_number
    elif operator.lower() == "mul":
        result = first_number * second_number
    elif operator.lower() == "div":
        if second_number == 0:
            return {"error" : "Division by Zero is not allowed."}
        result = first_number / second_number
    else:
        return {"error" : f"Unsupported arithmetic operation {operator}"}
        
    return {"first_number": first_number,"second_number": second_number,"operator": operator,"result" : result}

#tool
def get_stock_price(company_symbol:str) -> float:
    """Function to retrieve latest stock price for given company symbol"""
    url = f'https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={company_symbol}&apikey=<<api_key>>'
    
    result = requests.get(url).json()
    
    return result 

tools = [search_tool,get_stock_price,calculator]

llm_with_tools = llm.bind_tools(tools)

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage],add_messages]
    
def chatNode(state: ChatState) -> ChatState:
    messages = state.get("messages")
    result = llm_with_tools.invoke(messages)
    return {"messages" : [result]}
    

tool_node = ToolNode(tools)

DB_PATH = Path(__file__).resolve().parent / "chatbot.db"

conn = sqlite3.connect(DB_PATH,check_same_thread=False) #,database='chatbot.db'

checkpointer = SqliteSaver(conn=conn)


graph = StateGraph(ChatState)

graph.add_node("chatNode",chatNode)
graph.add_node("tools",tool_node)

graph.add_edge(START,"chatNode")
graph.add_conditional_edges("chatNode",tools_condition)

graph.add_edge("tools","chatNode")
chatbot = graph.compile(checkpointer=checkpointer)

def retrieve_threads():
    threads = set()
    for checkpoint in checkpointer.list(None):
        threads.add(checkpoint.config["configurable"].get("thread_id"))
    return list(threads)