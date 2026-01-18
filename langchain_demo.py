import os
from dotenv import load_dotenv
from langfuse.langchain import CallbackHandler
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

# Load environment variables from .env file
load_dotenv()

def main():
    # Configure Langfuse to use local instance via environment variables
    # The CallbackHandler will automatically read:
    # - LANGFUSE_PUBLIC_KEY
    # - LANGFUSE_SECRET_KEY
    # - LANGFUSE_BASE_URL (for local instance)
    langfuse_handler = CallbackHandler()

    llm = ChatOpenAI(
        base_url="https://integrate.api.nvidia.com/v1",
        api_key=os.getenv("NVIDIA_API_KEY"),  # Load from .env file
        model_name="qwen/qwen3-235b-a22b",
        extra_body={"chat_template_kwargs": {"thinking":False}},
        max_tokens=8192,
        temperature=0.2,
        top_p=0.7,
    )
    prompt = ChatPromptTemplate.from_template("Tell me a joke about {topic}")
    chain = prompt | llm

    response = chain.invoke(
        {"topic": "cats"}, 
        config={"callbacks": [langfuse_handler]})

    print(response)

if __name__ == "__main__":
    main()
