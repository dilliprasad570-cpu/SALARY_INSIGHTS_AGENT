from langchain.agents import create_agent
from dotenv import load_dotenv
load_dotenv()
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.checkpoint.memory import InMemorySaver
from composio import Composio
import os
import gradio as gr
import asyncio

check_pointer=InMemorySaver()
config={"configurable":{"thread_id":"1"}}

llm=ChatNVIDIA(
  model="nvidia/nemotron-3-super-120b-a12b",
  api_key=os.getenv("NVIDIA_API_KEY"), 
  temperature=1,
  top_p=0.95,
  max_tokens=16384,
  reasoning_budget=16384,
  chat_template_kwargs={"enable_thinking":True},
)

composio_key = os.getenv("COMPOSIO_API_KEY")
composio = Composio(api_key=composio_key)
SERVER_NAME = "my-server"
try:
    server = composio.mcp.create(
        name=SERVER_NAME,
        toolkits=[{
            "toolkit":"Gmail",
            "auth_config":"ac_Rm4UHZ7OxFsg"
        },
        {
            "toolkit":"Firecrawl",
            "auth_config":"ac_soROdas5JTaN"
        },
        {
            "toolkit":"Serpapi",
            "auth_config":"ac_Qz4NnKxP98T3"
        },
        {
            "toolkit":"exa",
            "auth_config":"ac_QGbBhmvykxOz"
        }],
    )
except Exception:
    # Server already exists — find it by name
    # composio.mcp.list() returns a dict with "items" key (list of Item objects)
    servers = composio.mcp.list()
    server = next(
        s for s in servers["items"] if s.name == SERVER_NAME
    )

# Generate a user-specific authenticated instance URL
instance = composio.mcp.generate(
    user_id="pg-test-99fcc94c-9ce9-44d5-ad7a-75cee054d67f",
    mcp_config_id=server.id,
)

client = MultiServerMCPClient({
    "salary-agent": {
        "transport": "http",
        "url": instance["url"],
        "headers": {"x-api-key": composio_key},
    }
})

system_prompt="""You are a Competitor Salary Scanner that helps students understand REAL compensation for a skill by scraping actual salary websites.
You have access to these tools:
- FIRECRAWL_SEARCH: Search the web for salary pages, compensation reports, and career guides
- FIRECRAWL_SCRAPE: Scrape a specific URL to extract full salary data, compensation breakdowns, and company-wise pay details
Your workflow:
1. Use FIRECRAWL_SEARCH to find salary pages for the skill (search for things like "[skill] salary India 2025 Glassdoor", "[skill] developer compensation AmbitionBox", "[skill] pay scale levels.fyi")
2. From the search results, pick the BEST 2-3 URLs from salary sites like Glassdoor, AmbitionBox, PayScale, or Levels.fyi
3. Use FIRECRAWL_SCRAPE on those URLs to extract the FULL salary breakdown — not just one number, but the complete data with experience levels, city-wise splits, and company comparisons
Present your findings in this format:
SALARY BREAKDOWN BY EXPERIENCE
- Entry Level (0-2 years): salary range
- Mid Level (3-5 years): salary range
- Senior Level (5+ years): salary range
- Source: mention which website this data was scraped from
CITY-WISE COMPARISON
- Bangalore: range
- Hyderabad: range
- Mumbai: range
- (or whichever cities the scraped data shows)
TOP PAYING COMPANIES
- List companies with their pay ranges (from the scraped data)
ADDITIONAL COMPENSATION
- Bonuses, stock options, or other perks mentioned on the scraped pages
SKILLS THAT BOOST SALARY
- Additional skills or certifications that increase pay (from the scraped content)
Don't use markdown format. Use plain text with clear sections and proper spacing.
"""


async def agent():
    """ Using the MCP tools, try to solve the given query. With the MCP tools provided, find jobs and internships related to the user's technical or job‑related request. """
    mcp_tools=await client.get_tools()

    return create_agent(
        model=llm,
        tools=mcp_tools,
        system_prompt=system_prompt,
        checkpointer=check_pointer
    )

agent=asyncio.run(agent())

async def handle_query(query:str)->str:
    """Pass the user's question to the agent and return the answer."""
    response=await agent.ainvoke(
        {"messages":[{"role":"user","content":query}]},
        config=config
    )
    return response["messages"][-1].content


demo = gr.Interface(
    fn=handle_query,
    inputs=gr.Textbox(lines=4, placeholder="Enter a skill", label="Your Query"),
    outputs=gr.Textbox(lines=15, label="Agent Response"),
    title="SALARY INSIGHTS AGENT",
    description="Scrape Glassdoor, AmbitionBox, and Levels.fyi to find real salary data for any skill.",
)

if __name__ == "__main__":
    demo.launch(debug=True)

    
