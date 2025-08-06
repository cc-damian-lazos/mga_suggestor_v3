from langchain_core.runnables import Runnable
from langgraph.prebuilt import create_react_agent

from llm.model import model
from llm.agent_tools import tools
from llm.prompts import agent_system_prompt


agent: Runnable = create_react_agent(model=model, tools=tools, prompt=agent_system_prompt)

