import sys
import os
sys.path.append('../../../deploying-ai-env/Lib/site-packages')
import gradio as gr
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv
from openai import OpenAI

print(os.getcwd())

sys.path.append('../../05_src/')
from utils.logger import get_logger

_logs = get_logger(__name__)
load_dotenv(".env")
load_dotenv('.secrets')

os.environ["LANGSMITH_TRACING"] = 'false'

model = init_chat_model(
    "openai:gpt-4o-mini",
    temperature=0.7,
    base_url='https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1', 
    api_key='any value',
    default_headers={"x-api-key": os.getenv("API_GATEWAY_KEY")}
    )

def course_chat(message: str, history: list[dict]) -> str:
    langchain_messages = []
    n = 0
    _logs.debug(f"History: {history}")
    for msg in history:
        if msg['role'] == 'user':
            langchain_messages.append(HumanMessage(content=msg['content']))
        elif msg['role'] == 'assistant':
            langchain_messages.append(AIMessage(content=msg['content']))
            n += 1
    langchain_messages.append(HumanMessage(content=message))

    state = {
        "messages": langchain_messages,
        "llm_calls": n
    }

    latest_message = state["messages"][-1]

    response = model.invoke(str(latest_message))
    return response.content

with gr.Blocks(theme=gr.themes.Soft(font=[gr.themes.GoogleFont("Jost")])) as demo:
    gr.ChatInterface(
        fn = course_chat,
        type = "messages",
        chatbot = gr.Chatbot(type = 'messages', height = 300),
        textbox = gr.Textbox(placeholder = "What verse would you like: from a poem, the Bible, or a song?"),
        title = "Multiverse",
        description= "A verse-atile tool in all the verses in the universe.",
        examples=["How does Shakespeare's sonnet, Sonnet 18, go?", "What is the fruit of the spirit?", "What are the lyrics to Pink Pony Club?"]
    )
    with gr.Accordion("Credits"):
        gr.Markdown("Miguel Alfonso V. Principe <br>"
        "For the Data Sciences Doctoral Certificate from the Data Science Institute, University of Toronto<br>" \
        "Home of the Godfather of Artificial Intelligence, Geoffrey Hinton.")

demo.launch()