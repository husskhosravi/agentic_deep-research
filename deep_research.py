import gradio as gr
from dotenv import load_dotenv

from research_manager import ResearchManager

load_dotenv(override=True)


async def run(query: str):
    """Stream status updates and the final report to the Gradio UI."""
    async for chunk in ResearchManager().run(query):
        yield chunk


with gr.Blocks(theme=gr.themes.Default(primary_hue="sky")) as ui:
    gr.Markdown("# Deep Research")
    gr.Markdown(
        "Ask a question and a team of agents will plan searches, research the web "
        "in parallel, write a detailed report, and email it to you."
    )
    query_textbox = gr.Textbox(label="What would you like to research?")
    run_button = gr.Button("Run", variant="primary")
    report = gr.Markdown(label="Report")

    run_button.click(fn=run, inputs=query_textbox, outputs=report)
    query_textbox.submit(fn=run, inputs=query_textbox, outputs=report)


if __name__ == "__main__":
    ui.launch(inbrowser=True)
