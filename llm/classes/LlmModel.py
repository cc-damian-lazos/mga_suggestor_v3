import os

from langchain_ollama.llms import OllamaLLM
from langchain_ollama.chat_models import ChatOllama


class LlmModel():
    def select_model_llama3_2(self, model_type:str, temperature=0):
        if model_type == 'llm':
            model = OllamaLLM(model='llama3.2', temperature=temperature)
            return model
        elif model_type == 'chat':
            model = ChatOllama(model='llama3.2', temperature=temperature)
            return model
    
    def select_model_qwen2_5(self, model_type:str, temperature=0):
        if model_type == 'llm':
            model = OllamaLLM(model='qwen2.5:7b', temperature=temperature)
            return model
        elif model_type == 'chat':
            model = ChatOllama(model='qwen2.5:7b', temperature=temperature)
            return model
        
    
    def select_model_qwen3(self, model_type:str, temperature=0):
        if model_type == 'llm':
            model = OllamaLLM(model='qwen3:8b', temperature=temperature)
            return model
        elif model_type == 'chat':
            model = ChatOllama(model='qwen3:8b', temperature=temperature)
            return model
    
    def select_codecraft_server(self, model_type:str, temperature=0):
        if model_type == 'llm':
            model = OllamaLLM(base_url=os.getenv('LLM_CODECRAFT_SERVER'), default=None, model='codegemma', temperature=temperature, verbose=True)
            return model
        elif model_type == 'chat':
            model = ChatOllama(base_url=os.getenv('LLM_CODECRAFT_SERVER'), default=None, model='codegemma', temperature=temperature, verbose=True)
            return model
    
    def select_chat_model_qwen2_5(self, model_type:str, temperature=0):
        if model_type == 'llm':
            model = OllamaLLM(model='qwen2.5:7b', temperature=temperature)
            return model
        elif model_type == 'chat':
            model = ChatOllama(model='qwen2.5:7b', temperature=temperature)
            return model