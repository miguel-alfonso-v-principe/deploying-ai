from langgraph.graph import StateGraph, MessagesState, START
from langchain.chat_models import init_chat_model
from langgraph.prebuilt.tool_node import ToolNode, tools_condition
from langchain_core.messages import SystemMessage,  HumanMessage

from typing import Literal
from typing_extensions import TypedDict, Annotated
import operator

from dotenv import load_dotenv
from multiverse.prompts import return_instructions_root
import json
import requests
from utils.logger import get_logger
import os

##need to append 05_src to these
import sys
sys.path.append('../../05_src/')
from multiverse.prompts import return_instructions
from multiverse.poetry import get_poem, recommend_poem
from multiverse.bible import get_bible
from multiverse.lyrics import get_song
from utils.logger import get_logger


##need to append to 05_src/secrets

_logs = get_logger(__name__)
load_dotenv(".env")
load_dotenv(".secrets")


chat_agent = init_chat_model(
    "openai:gpt-4o-mini",
)
tools = [get_poem, recommend_poem]

instructions = return_instructions()

##taken from course_chat

# @traceable(run_type="llm")
def call_model(state: MessagesState):
    """LLM decides whether to call a tool or not"""
    response = chat_agent.bind_tools(tools).invoke( [SystemMessage(content=instructions)] + state["messages"])
    return {
        "messages": [response]
    }

def get_graph():
    
    builder = StateGraph(MessagesState)
    builder.add_node(call_model)
    builder.add_node(ToolNode(tools))
    builder.add_edge(START, "call_model")
    builder.add_conditional_edges(
        "call_model",
        tools_condition,
    )
    builder.add_edge("tools", "call_model")
    graph = builder.compile()
    return graph

