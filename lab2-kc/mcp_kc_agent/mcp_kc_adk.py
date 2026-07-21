import asyncio
from google.adk import Agent
from toolbox_adk import ToolboxToolset
from dotenv import load_dotenv
import os
# Load variables from the .env file
load_dotenv()

# Access individual variables
toolbox_url = os.getenv("TOOLBOX_URL")
model = os.getenv("MODEL")

# 1. Connect to the local MCP Toolbox server
toolbox_tools = ToolboxToolset(server_url=toolbox_url)

# 2. Define the ADK Agent (exported for ADK Web UI and standalone execution)
root_agent = agent = Agent(
    name="data_steward",
    model=model,
    instruction="""
        You are a data assistant. Your primary goal is to answer questions using the Knowledge Catalog.

        ALWAYS follow these steps:
        1.  **Search Knowledge Catalog:** Use the 'search_kc' tool with the user's query to find relevant data assets, glossary terms, and lineage.
        2.  **Lookup Glossary:** If the search results mention key terms, use 'lookup_kc_glossary' to get their definitions.
        3.  **Synthesize Answer:** Combine the information from the search and glossary lookups.
        4.  **Cite Sources:** Clearly state the table names or asset paths found.
        5.  **Cite Glossary:** Include any glossary definitions used.
        6.  **Note Data Quality:** Report any Data Quality (DQ) scores mentioned in the search results.
        7.  If Knowledge Catalog search yields no results, state that. Do not invent information.
    """,
    tools=[toolbox_tools]
)
