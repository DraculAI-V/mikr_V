# from langchain.chat_models import ChatOpenAI
from langchain_openai import ChatOpenAI

def load_llm(model_repo, url,temperature, max_len, k, top_p):
    return ChatOpenAI(
        temperature=temperature,
        max_tokens=max_len,
        top_p=top_p,
        openai_api_base=url,  # vLLM server URL
        openai_api_key="sk-xxx",  # dummy key; vLLM doesn't verify this
        model_name=model_repo  # e.g., "mistral", "llama3"
    )
