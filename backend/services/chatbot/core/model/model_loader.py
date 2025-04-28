from langchain_ollama.llms import OllamaLLM

def load_llm(model_repo, temperature, max_len, k, top_p,host):
    base_url = f"http://{host}:11434"
    return OllamaLLM(
        model=model_repo, temperature=temperature,
        num_predict=2048, num_ctx=max_len, top_k=k, top_p=top_p,base_url=base_url 
    )
