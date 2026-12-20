import time
from dataclasses import dataclass
from ollama import ChatResponse
import ollama
from config import Settings, get_settings

@dataclass
class LLMResponse:
    text: str
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0

class LLMClient:
    def __init__(self, settings:Settings | None = None):
        cfg = settings or get_settings()
        self.config = cfg
        self.model = cfg.llm_model
        self.client = ollama.Client(host=cfg.llm_base_url, timeout= cfg.llm_timeout_seconds)

    def generate(self, messages: list[dict[str, str]], temperature: float = 0.7, max_tokens: int = 768, retries: int = 2) -> LLMResponse:
        for attempt in range(retries + 1):
            try:
                response: ChatResponse = self.client.chat(model=self.model, messages=messages, options={
                    'temperature' : temperature,
                    'num_predict' : max_tokens
                })

                prompt_tokens = response.prompt_eval_count or 0
                completion_tokens = response.eval_count or 0
                total_tokens = prompt_tokens + completion_tokens
                return LLMResponse(
                    response.message.content or '',
                    response.model,
                    prompt_tokens,
                    completion_tokens,
                    total_tokens
                )
            except Exception as exc:
                if attempt == retries:
                    raise RuntimeError(f'LLM failed: {exc}')
                time.sleep(1.5 * (attempt + 1))

