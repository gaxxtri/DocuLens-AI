import requests


class OllamaLLM:
    def __init__(self, model: str = "llama3.2", host: str = "http://localhost:11434"):
        self.model = model
        self.host = host.rstrip("/")

    def check_installation(self, timeout: float = 3) -> tuple[bool, str]:
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=timeout)
            response.raise_for_status()
            return True, "Ollama is reachable"
        except Exception as exc:
            return False, f"Ollama is unavailable: {exc}"

    def list_models(self) -> list[str]:
        response = requests.get(f"{self.host}/api/tags", timeout=5)
        response.raise_for_status()
        return [item["name"] for item in response.json().get("models", [])]

    def check_model_available(self) -> tuple[bool, list[str]]:
        models = self.list_models()
        available = any(
            name == self.model or name.split(":")[0] == self.model.split(":")[0]
            for name in models
        )
        return available, models

    def generate(self, prompt: str, system_prompt: str | None = None,
                 temperature: float = 0.2) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature},
        }
        if system_prompt:
            payload["system"] = system_prompt
        response = requests.post(f"{self.host}/api/generate", json=payload, timeout=120)
        if response.status_code >= 400:
            raise RuntimeError(f"Ollama returned HTTP {response.status_code}: {response.text}")
        return response.json().get("response", "")
