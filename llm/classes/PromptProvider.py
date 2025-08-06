from langchain.prompts import (
    load_prompt, 
    PromptTemplate, 
    ChatPromptTemplate,
    MessagesPlaceholder,
    HumanMessagePromptTemplate, 
    SystemMessagePromptTemplate,
    )


class PromptProvider:
    def __init__(self, db):
        self.db = db
    
    
    def get_prompt_from_db(self, prompt_template_name):
        prompt = self.db.find_one({"name": prompt_template_name})
        return prompt
    
    
    def mga_name_extraction_prompt(self, prompt_name):
        template = self.get_prompt_from_db(prompt_name)['template']
        prompt = ChatPromptTemplate.from_messages([
            HumanMessagePromptTemplate.from_template(template=template)
        ])
        return prompt
    
    def mga_question_prompt(self, prompt_name):
        template = self.get_prompt_from_db(prompt_name)['template']
        prompt = ChatPromptTemplate.from_messages([
            HumanMessagePromptTemplate.from_template(template=template)
        ])
        return prompt
    
    def agent_system_message_prompt(self, prompt_name):
        template = self.get_prompt_from_db(prompt_name)['template']
        prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(template=template),
            MessagesPlaceholder(variable_name="messages")
            ])
        return prompt
    
    def mga_guidelines_retrieve_prompt(self, prompt_name):
        template = self.get_prompt_from_db(prompt_name)['template']
        prompt = ChatPromptTemplate.from_messages([
            HumanMessagePromptTemplate.from_template(template=template)
        ])
        return prompt