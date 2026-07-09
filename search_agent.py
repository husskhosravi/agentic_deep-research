from agents import Agent, WebSearchTool
from agents.model_settings import ModelSettings

INSTRUCTIONS = (
    "You are a research assistant. Given a search term, you search the web for "
    "that term and produce a concise summary of the results. The summary must be "
    "2-3 paragraphs and less than 300 words. Capture the main points. Write "
    "succinctly, no need for complete sentences or good grammar. This will be "
    "consumed by someone synthesising a report, so it is vital you capture the "
    "essence and ignore any fluff. Do not include any additional commentary "
    "other than the summary itself."
)

# tool_choice="required" forces the agent to actually call the search tool
# rather than answering from the model's own memory.
# search_context_size="low" keeps the per-call cost down.
search_agent = Agent(
    name="SearchAgent",
    instructions=INSTRUCTIONS,
    tools=[WebSearchTool(search_context_size="low")],
    model="gpt-4o-mini",
    model_settings=ModelSettings(tool_choice="required"),
)
