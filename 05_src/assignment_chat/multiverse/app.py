import sys
sys.path.append('../../../deploying-ai-env/Lib/site-packages')
from langchain_core.messages import HumanMessage, AIMessage
import gradio as gr
from dotenv import load_dotenv
import os


##need to append 05_src to these
import sys
sys.path.append('../../05_src/assignment_chat/')

from multiverse.main import get_graph

sys.path.append('../../05_src/')
from utils.logger import get_logger

_logs = get_logger(__name__)

llm = get_graph()

load_dotenv('.secrets')

def multiverse(message: str, history: list[dict]) -> str:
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

    response = llm.invoke(state)
    return response["messages"][-1].content


with gr.Blocks(theme=gr.themes.Soft(font=[gr.themes.GoogleFont("Jost")])) as chat:
    gr.ChatInterface(
        fn=multiverse,
        type = "messages",
        chatbot = gr.Chatbot(type = 'messages', height = 300),
        textbox = gr.Textbox(placeholder = "What verse would you like: from a poem, the Bible, or a song?"),
        title = "Multiverse",
        description= "A verse-atile tool in all the verses in the universe.",
        examples=["What does Shakespeare's poem, Sonnet 18 mean?", "What is the fruit of the spirit?", "What does Chappell Roan mean in Pink Pony Club?"]
        )
    with gr.Accordion("Credits"):
        gr.Markdown("By Miguel Alfonso V. Principe (he/him) <br>"
        "For the Data Sciences Doctoral Certificate from the Data Science Institute, University of Toronto<br>" \
        "Home of the Godfather of Artificial Intelligence, Geoffrey Hinton.")

if __name__ == "__main__":
    _logs.info('Entering the Multiverse...')
    chat.launch()
