import sys
sys.path.append('../../../deploying-ai-env/Lib/site-packages')
import gradio as gr

def response_test(message, history):
    return "Cool beans."


with gr.Blocks(theme=gr.themes.Soft(font=[gr.themes.GoogleFont("Jost")])) as demo:
    gr.ChatInterface(
        fn = response_test,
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