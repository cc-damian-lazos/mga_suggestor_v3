import os

from langchain_ollama.llms import OllamaLLM


class LlmModel():
    def select_model_llama3_2(self, temperature=0):
        model = OllamaLLM(model='llama3.2', temperature=temperature)
        return model
    
    def select_model_qwen2_5(self, temperature=0):
        model = OllamaLLM(model='qwen2.5:7b', temperature=temperature)
        return model
    
    def select_model_qwen3(self, temperature=0):
        model = OllamaLLM(model='qwen3:8b', temperature=temperature)
        return model
    
    def select_codecraft_server(self, temperature=0):
        model = OllamaLLM(base_url=os.getenv('LLM_CODECRAFT_SERVER'), default=None, model='codegemma', temperature=temperature, verbose=True)
        return model