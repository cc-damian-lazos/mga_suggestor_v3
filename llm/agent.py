from pathlib import Path

from langchain_core.runnables import Runnable
from langgraph.prebuilt import create_react_agent
from langchain.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, MessagesPlaceholder

from llm.model import model
from llm.agent_tools import tools
from llm.prompts import agent_system_prompt


prompt = ChatPromptTemplate.from_messages([
    SystemMessagePromptTemplate.from_template(
        """
        Eres un asistente experto en seguros de transporte de Trucking. Tienes acceso a tres herramientas especializadas:
        - tool_for_questions_support
        - tool_for_retrieving_guidelines
        - tool_for_matching_mga
        - tool_for_mga_suggestions
        Usa la herramienta correcta según el tipo de pregunta y la intención del usuario.
        """
    ),
    MessagesPlaceholder(variable_name="messages")  # ✅ Esto permite que LangGraph use el input['messages']
])


agent: Runnable = create_react_agent(model=model, tools=tools, prompt=prompt)

