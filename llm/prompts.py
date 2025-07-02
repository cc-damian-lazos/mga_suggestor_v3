from llm.classes.PromptProvider import PromptProvider


prompt_provider = PromptProvider()
mga_question_prompt = prompt_provider.mga_question_prompt('mga_questions.json')
mga_name_extraction_prompt = prompt_provider.mga_name_extraction_prompt('mga_name_extraction_v2.json')