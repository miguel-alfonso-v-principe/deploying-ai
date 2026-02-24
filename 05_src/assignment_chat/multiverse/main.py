import sys
sys.path.append('../../../deploying-ai-env/Lib/site-packages')
from langgraph.graph import StateGraph, MessagesState, START, END
from langchain.chat_models import init_chat_model
from langgraph.prebuilt.tool_node import ToolNode, tools_condition
from langchain_core.messages import SystemMessage,  HumanMessage, AnyMessage, ToolMessage
from openai import OpenAI
from typing import Literal
from typing_extensions import TypedDict, Annotated
from langchain_community.document_loaders import WebBaseLoader
import operator
from langchain.tools import tool

from dotenv import load_dotenv

import json
import requests
import os

sys.path.append('../../05_src/')
from utils.logger import get_logger
_logs = get_logger(__name__)
load_dotenv(".env")
os.environ["LANGSMITH_TRACING"] = 'false'
load_dotenv(".secrets")

sys.path.append('../../05_src/assignment_chat/')
#from multiverse.prompts import return_instructions
#from multiverse.poetry import interpret_poem, recommend_poem
#from assignment_chat.multiverse.bible import get_bible
#from multiverse.lyrics import interpret_song
from multiverse.prompts import return_instructions

@tool
def interpret_poem(title: str) -> str:
    """
    Finds the poem requested using PoetryDB and interprets the resulting prompt.
    """
    url = "https://poetrydb.org/"

    response = requests.get(f"{url}title/{title}")
    resp_dict = json.loads(response.text)
    poem = resp_dict[0]['lines']

    instructions = "You are an helpful assistant that summarizes poems to a high school English class."
    prompt = """
    Summarize the poem with at most four sentences.
    <poem>
    {poem}
    </poem>
    Begin all prompts by repeating the poem.
    """

    client = OpenAI(base_url='https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1', 
                api_key='any value',
                default_headers={"x-api-key": os.getenv('API_GATEWAY_KEY')})
    openai_response = client.responses.create(
    model="gpt-4o-mini",
    instructions=instructions,
    input=[
        {"role": "user", 
         "content": prompt.format(poem=poem)}
    ],
    temperature=1.2
    )
    
    interpretation = openai_response.output_text

    return interpretation


@tool
def recommend_poem(title: str) -> str:
    """
    Recommend other poems by the same poet.
    """
    url = "https://poetrydb.org/"
    response_1 = requests.get(f"{url}title/{title}")
    resp_dict = json.loads(response_1.text)
    
    if isinstance(resp_dict, dict) and resp_dict.get("status") == 404:
        error_msg = print("Pasensya na, walang ganon tao sa database namin.")
        return error_msg # exits the function immediately

    author = resp_dict[0]['author']
    response_2 = requests.get(f"{url}author,random/{author};3")
    resp_dict2 = json.loads(response_2.text)
    poems = [inner['title'] for inner in resp_dict2]
    return poems

@tool
def interpret_song(title: str, author: str) -> str:
    """
    Finds the song by calling the Genius API, then scrapes the associated URL and lets GPT interpret.
    """
    url = "https://api.genius.com/"
    client_access_token = os.getenv('GENIUS_ACCESS_TOKEN')
    search_path = '/search'
    request_uri = url + search_path
    headers = {'Authorization': f'Bearer {client_access_token}'}
    params = {'q': f'{title} {author}'}

    api_response = requests.get(request_uri, params=params, headers=headers)
    resp_dict = json.loads(api_response.text)
    
    api_output = resp_dict.get('response')
    if api_output is None:
        print("No such song.")
        return 

    lyrics_path = api_output['hits'][0]['result']['url']
   
    lyrics_loader = WebBaseLoader(f"{lyrics_path}")
    lyrics = lyrics_loader.load()
    song = lyrics[0].page_content

    instructions = "You are an helpful assistant that summarizes song lyrics accurately.."
    prompt = """
    Summarize the song with at most four sentences. 
    Avoid repeating expeltive and slurs, but address any societal issues addressed or exacerbated by the song.
    <song>
    {song}
    </song>
    """

    client = OpenAI(base_url='https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1', 
                api_key='any value',
                default_headers={"x-api-key": os.getenv('API_GATEWAY_KEY')})
    openai_response = client.responses.create(
    model="gpt-4o-mini",
    instructions=instructions,
    input=[
        {"role": "user", 
         "content": prompt.format(song=song)}
    ],
    temperature=1.2
    )
    
    interpretation = openai_response.output_text

    return interpretation

def recommend_songs(artist: str) -> str:
    """
    Finds the artists by calling the Genius API, then recommends 5 songs by the artist.
    """
    url = "https://api.genius.com/"
    client_access_token = os.getenv('GENIUS_ACCESS_TOKEN')
    search_path = '/search'
    request_uri = url + search_path
    headers = {'Authorization': f'Bearer {client_access_token}'}
    params = {'q': f'{artist}'}

    api_response = requests.get(request_uri, params=params, headers=headers)
    resp_dict = json.loads(api_response.text)
    
    api_output = resp_dict.get('response')
    if api_output is None:
        err = print("No such artist.")
        return err
    artistpath = api_output['hits'][0]['result']['primary_artist']['api_path']
  

    request_uri2 = url + artistpath + '/songs'
    headers = {'Authorization': f'Bearer {client_access_token}'}
    params_sort = {'sort': 'popularity'}

    response2 = requests.get(request_uri2, params=params_sort, headers=headers)
    resp_dict2 = json.loads(response2.text)
    meta2 = resp_dict2.get('response')
    titles = [meta2['songs'][i]['full_title'] for i in range(5)]
    recommendations = ', '.join(titles)
    
    clean_recommendations = recommendations.replace('\xa0', ' ')

    return clean_recommendations 

chat_agent = init_chat_model(
    "openai:gpt-4o-mini",
    temperature=0.7,
    base_url='https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1', 
    api_key='any_value',
    default_headers={"x-api-key": os.getenv("API_GATEWAY_KEY")}
)


tools = [interpret_poem, recommend_poem, interpret_song, recommend_songs]
#tools_by_name = {'tool.name': tool for tool in tools}
model_with_tools = chat_agent.bind_tools(tools)

instructions = return_instructions()

##taken from course_chat

class MessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
    llm_calls: int




from langchain_core.messages import SystemMessage


def llm_call(state: dict):
    """LLM decides whether to call a tool or not"""
    return {
        "messages": [
            model_with_tools.invoke(
                [
                    SystemMessage(
                        content=instructions
                    )
                ]
                + state["messages"]
            )
        ],
        "llm_calls": state.get('llm_calls', 0) + 1
    }

def tool_node(state: dict):
    """Performs the tool call"""

    result = []
    for tool_call in state["messages"][-1].tool_calls:
        tool = tools_by_name[tool_call["name"]]
        observation = tool.invoke(tool_call["args"])
        result.append(ToolMessage(content=observation, tool_call_id=tool_call["id"]))
    return {"messages": result}


def should_continue(state: MessagesState) -> Literal["tool_node", END]:
    """Decide if we should continue the loop or stop based upon whether the LLM made a tool call"""

    messages = state["messages"]
    last_message = messages[-1]

    # If the LLM makes a tool call, then perform an action
    if last_message.tool_calls:
        return "tool_node"

    # Otherwise, we stop (reply to the user)
    return END

def get_graph():
    tools = [interpret_poem, recommend_poem, interpret_song, recommend_songs]
    agent_builder = StateGraph(MessagesState)

    # Add nodes
    agent_builder.add_node("llm_call", llm_call)
    agent_builder.add_node("tool_node", ToolNode(tools))

    # Add edges to connect nodes
    agent_builder.add_edge(START, "llm_call")
    agent_builder.add_conditional_edges(
    "llm_call",
    should_continue,
    ["tool_node", END]
    )
    agent_builder.add_edge("tool_node", "llm_call")

    # Compile the agent
    graph = agent_builder.compile()

    return graph
