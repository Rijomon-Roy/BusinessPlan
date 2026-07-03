import config
llm = config.get_llm()
print("Model name:", llm.model)
print("API Key:", llm.api_key[:15] + "..." if llm.api_key else "None")
