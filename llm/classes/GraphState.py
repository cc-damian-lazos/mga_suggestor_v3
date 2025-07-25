from typing import TypedDict, List, Union

from langchain.schema import BaseMessage
from langgraph.graph import MessagesState

class GraphState(MessagesState):
    question: str
    response: Union[str, None]
    mga: str
    context: str