from langchain_ollama.llms import OllamaLLM


class LlmModel():
    def select_model_llama(self, temperature=0):
        model = OllamaLLM(model='llama3.2', temperature=temperature)
        return model
    
    def select_model_qwen(self, temperature=0):
        model = OllamaLLM(model='qwen2.5:7b', temperature=temperature)
        return model