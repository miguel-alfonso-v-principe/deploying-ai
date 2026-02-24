from langchain.tools import tool
import json
import requests

##this is for get_poem, recommend_poem
@tool
def get_poem(title: str) -> str:
    """
    Finds the poem requested using PoetryDB and returns the list as an object.
    """
    url = "https://poetrydb.org/"

    response = requests.get(f"{url}title/{title}")
    resp_dict = json.loads(response.text)
    lines = resp_dict[0]['lines']
    return lines

@tool
def recommend_poem(title: str) -> str:
    """
    Recommend other poems by the same poet.
    """
    url = "https://poetrydb.org/"
    response_1 = requests.get(f"{url}title/{title}")
    resp_dict = json.loads(response_1.text)
    author = resp_dict[0]['author']
    response_2 = requests.get(f"{url}author,random/{author};3")
    resp_dict2 = json.loads(response_2.text)
    poems = [inner['title'] for inner in resp_dict2]
    return poems
