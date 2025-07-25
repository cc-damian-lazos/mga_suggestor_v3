from llm.classes.PromptProvider import PromptProvider


prompt_provider = PromptProvider()
mga_question_prompt = prompt_provider.mga_question_prompt('mga_questions_v3.json')
mga_name_extraction_prompt = prompt_provider.mga_name_extraction_prompt('mga_name_extraction_v2.json')
agent_system_prompt = prompt_provider.agent_system_message_prompt('agent_system_message_prompt.json')
retrieve_mga_guidelines_prompt = prompt_provider.mga_guidelines_retrieve_prompt('mga_guidelines_retrieve_prompt.json')