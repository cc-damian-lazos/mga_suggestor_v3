import os

from langchain.prompts import load_prompt


class PromptProvider:
    def get_prompt(self, prompt_template_name):
        prompt_url = os.path.join(os.getenv('LLM_PROMPT_TEMPLATES_FOLDER'), prompt_template_name)
        prompt = load_prompt(prompt_url, encoding='utf-8')
        return prompt