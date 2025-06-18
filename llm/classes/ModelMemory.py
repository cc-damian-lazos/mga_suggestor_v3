from langchain.memory import ConversationSummaryMemory
from langchain_community.memory.kg import ConversationKGMemory

from llm.model import model


class ModelMemory:
    def summary_memory(self) -> ConversationSummaryMemory:
        memory = ConversationSummaryMemory(
            llm=model,
            input_key='question',
            output_key='text',
            return_messages=True
        )
        return memory
    
    # def summary_buffer(self):
    #     memory = ConversationSummaryBufferMemory(
    #         llm=model,
    #         return_messages=True,
    #         memory_key="chat_history"
    #     )
    
    def KG_memory(self) -> ConversationKGMemory:
        memory = ConversationKGMemory(
            llm=model,
            memory_key='chat_history',
            input_key='question',
            output_key='text'
        )
        return memory