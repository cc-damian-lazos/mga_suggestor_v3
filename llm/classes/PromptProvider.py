import os

from langchain.prompts import (
    load_prompt, 
    PromptTemplate, 
    ChatPromptTemplate,
    HumanMessagePromptTemplate, 
    SystemMessagePromptTemplate,
    )



class PromptProvider:
    def get_prompt_from_file(self, prompt_template_name):
        prompt_url = os.path.join(os.getenv('LLM_PROMPT_TEMPLATES_FOLDER'), prompt_template_name)
        prompt = load_prompt(prompt_url, encoding='utf-8')
        return prompt
    
    def mga_name_extraction_prompt(self, prompt_file_name):
        # prompt = PromptTemplate(
        #     input_variables=['context', 'question'],
        #     template=(self.get_prompt_from_file(prompt_file_name).template)
        #     )
        # return prompt
        template = self.get_prompt_from_file(prompt_file_name).template
        prompt = ChatPromptTemplate.from_messages([
            HumanMessagePromptTemplate.from_template(template=template)
        ])
        return prompt
    
    def mga_question_prompt(self, prompt_file_name):
        # prompt = PromptTemplate(
        # input_variables=['context', 'question', 'chat_history'],
        # template=(self.get_prompt_from_file(prompt_file_name).template)
        #     )   
        # return prompt
        template = self.get_prompt_from_file(prompt_file_name).template
        prompt = ChatPromptTemplate.from_messages([
            HumanMessagePromptTemplate.from_template(template=template)
        ])
        return prompt
    
    def agent_system_message_prompt(self, prompt_file_name):
        template = self.get_prompt_from_file(prompt_file_name).template
        prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(template=template)
            ])
        return prompt
    
    def mga_guidelines_retrieve_prompt(self, prompt_file_nane):
        template = self.get_prompt_from_file(prompt_file_nane).template
        prompt = ChatPromptTemplate.from_messages([
            HumanMessagePromptTemplate.from_template(template=template)
        ])
        return prompt
        