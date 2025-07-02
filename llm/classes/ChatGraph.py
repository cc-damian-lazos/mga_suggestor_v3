from typing import TypedDict, List, Union
from langchain.schema import BaseMessage
from langgraph.graph import StateGraph, END

from llm.nodes import (
    node_extract_mga_name,
    node_retrieve_context,
    node_generate_response,
)

class ChatState(TypedDict):
    question: str
    messages: List[BaseMessage]
    response: Union[str, None]
    mga: str
    context: str

class ChatGraph:
    chat_history = []
    
    def graph_for_questions_support(self, state):
        state_graph = StateGraph(state_schema=ChatState)

        state_graph.add_node('extract_mga_name', node_extract_mga_name)
        state_graph.add_node('retrieve_context', node_retrieve_context)
        state_graph.add_node('node_generate_response', node_generate_response)

        state_graph.set_entry_point('extract_mga_name')
        state_graph.add_edge('extract_mga_name', 'retrieve_context')
        state_graph.add_edge('retrieve_context', 'node_generate_response')
        state_graph.add_edge('node_generate_response', END)

        compiled_graph = state_graph.compile()
        return compiled_graph.invoke(state)

    def graph_for_market_suggestions(self, state):
        pass
    
    def graph_for_mga_guidelines_obtaining(self, state):
        pass
        
