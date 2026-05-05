import os

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic

load_dotenv()

MODEL = "claude-sonnet-4-6"


def get_llm(temperature: float = 0.3, max_tokens: int = 8192) -> ChatAnthropic:
    return ChatAnthropic(
        model=MODEL,
        api_key=os.environ["ANTHROPIC_API_KEY"],
        temperature=temperature,
        max_tokens=max_tokens,
    )
