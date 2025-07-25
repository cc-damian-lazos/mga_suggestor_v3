from llm.classes.PromptProvider import PromptProvider

from llm.db import prompts_db


prompt_provider = PromptProvider(db=prompts_db)
mga_question_prompt = prompt_provider.mga_question_prompt('tool_questions_support_v3')
mga_name_extraction_prompt = prompt_provider.mga_name_extraction_prompt('function_mga_name_extraction_v2')
agent_system_prompt = prompt_provider.agent_system_message_prompt('agent_system_message')
retrieve_mga_guidelines_prompt = prompt_provider.mga_guidelines_retrieve_prompt('tool_guidelines_retrieve')

