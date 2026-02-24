import ast
from typing import List

from langchain.schema import BaseMessage
from langgraph.graph import StateGraph, START, END
from langchain.agents import tool

from llm.model import model
from llm.classes.GraphState import GraphState
from llm.nodes import (
    node_testing_one,
    node_extract_mga_name,
    node_retrieve_context,
    node_generate_response,
    node_retrieving_guidelines,
)

from llm.prompts import mga_question_prompt, retrieve_mga_guidelines_prompt


@tool(description=(
    "Responde preguntas específicas sobre si un cliente es elegible para ser cotizado por una MGA. "
    "Evalúa condiciones como el estado donde opera, tipo de unidades, millaje, edad de conductores, etc. "
    "Úsala para preguntas como '¿Puedo cotizar a este cliente con RPS?' o '¿Qualitas acepta transportar gasolina?'."
))
def tool_for_questions_support(messages: List[BaseMessage]) -> str:
    print('ENTRÓ A LA TOOL DE QUESTIONS SUPPORT!!!!')

    question = next((message.content for message in reversed(
        messages) if message.type == "human"), messages[-1].content)

    state: GraphState = {
        "question": question,
        "messages": messages,
        "response": None,
        "mga": "",
        "context": ""
    }

    state_graph = StateGraph(state_schema=GraphState)

    state_graph.add_node('extract_mga_name', node_extract_mga_name)
    state_graph.add_node('retrieve_context', node_retrieve_context)
    state_graph.add_node('node_generate_response', node_generate_response)

    state_graph.add_edge(START, 'extract_mga_name')
    state_graph.add_edge('extract_mga_name', 'retrieve_context')
    state_graph.add_edge('retrieve_context', 'node_generate_response')
    state_graph.add_edge('node_generate_response', END)

    compiled_graph = state_graph.compile()
    final_state = compiled_graph.invoke(state)
    return final_state['response']


@tool(description=(
    "Devuelve los requisitos y lineamientos (guidelines) de suscripción de una MGA específica."
    "Puede responder con la cantidad total de requisitos y lineamientos que tiene una MGA o solo aquellos enfocados a un aspecto en especifico."
    "Incluye condiciones para nuevos negocios, tipos de unidades, requisitos de conductores, millaje y más. "
    "Úsala para preguntas como '¿Cuáles son los requisitos de Progressive?' o 'Dame los guidelines de Qualitas respecto a drivers'."
    )
)
def tool_for_retrieving_guidelines(messages: List[BaseMessage]):
    print('ENTRÓ A LA TOOL DE RETRIEVING GUIDELINES!!!!')
    
    question = next((message.content for message in reversed(
        messages) if message.type == "human"), messages[-1].content)

    state: GraphState = {
        "question": question,
        "messages": messages,
        "response": None,
        "mga": "",
        "context": ""
    }

    state_graph = StateGraph(state_schema=GraphState)

    state_graph.add_node('extract_mga_name', node_extract_mga_name)
    state_graph.add_node('retrieve_context', node_retrieve_context)
    state_graph.add_node('retrieve_guidelines', node_retrieving_guidelines)

    state_graph.add_edge(START, 'extract_mga_name')
    state_graph.add_edge('extract_mga_name', 'retrieve_context')
    state_graph.add_edge('retrieve_context', 'retrieve_guidelines')
    state_graph.add_edge('retrieve_guidelines', END)

    compiled_graph = state_graph.compile()
    final_state = compiled_graph.invoke(state)
    return final_state['response']


@tool(description=(
    "Sugiere el nombre de una o varias MGAs que cumplan con condiciones específicas proporcionadas por el usuario. "
    "Evalúa cualquier criterio referente a negocios de transporte como si experiencia de negocio, cantidad de unidades, millaje, etc. "
    "Úsala para preguntas como 'Dime qué MGA acepta drivers sin licencia del estado' o '¿Quién acepta nuevos negocios?'."
))
def tool_for_matching_mga():
    pass


@tool(description=(
    "Recomienda las mejores MGA para cotizar a un cliente basándose en sus características específicas. "
    "Usa esta herramienta cuando el usuario proporcione datos estructurados del cliente (JSON) con información como: "
    "estado, años de experiencia, millaje, commodities, conductores, coberturas y vehículos. "
    "Formato esperado: {'state': '', 'businessExperience': '', 'operationRadius': '', 'commodities': [], 'drivers': [], 'coverages': [], 'vehicles': [], 'additional_comments': ''}"
))
def tool_for_mga_suggestions(messages: List[BaseMessage]):
    print('ENTRÓ A LA TOOL DE MGA SUGGESTIONS!!!!')

    question = ast.literal_eval(next((message.content for message in reversed(
        messages) if message.type == "human"), messages[-1].content))
    
    
    print(f'ESTE ES EL QUESTION: {question}')
    
    state: GraphState = {
        "question": question,
        "messages": messages,
        "response": "",
        "mga": "",
        "context": ""
    }
    
    print(f'ESTE ES EL STATE: {state}')
    
    state_graph = StateGraph(state_schema=GraphState)
    
    state_graph.add_node('start_test', node_testing_one)
    
    state_graph.add_edge(START, 'start_test')
    state_graph.add_edge('start_test', END)
    
    compiled_graph = state_graph.compile()
    final_state = compiled_graph.invoke(state)
    print(f'ESTE ES EL FINAL STATE: {final_state}')
    return final_state['response']


@tool(
    description='Esta tool le cuenta un chiste al usuario cuando pide que se le cuente un chiste'
)
def graph_for_testing(messages: List[BaseMessage]):
    print('ENTRÓ AL GRAFO DE TESTING!!!!')
    question = next((message.content for message in reversed(
        messages) if message.type == "human"), messages[-1].content)
    state: GraphState = {
        "question": question,
        "messages": messages,
        "response": None,
        "mga": "",
        "context": ""
    }

    state_graph = StateGraph(state_schema=GraphState)

    state_graph.add_node('joke', node_testing_one)

    state_graph.add_edge(START, 'joke')
    state_graph.add_edge('joke', END)

    compiled_graph = state_graph.compile()
    final_state = compiled_graph.invoke(state)
    return final_state['response']


tools = [tool_for_questions_support, tool_for_retrieving_guidelines, tool_for_mga_suggestions, graph_for_testing]
