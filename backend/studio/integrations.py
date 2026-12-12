"""Local service discovery and future adapter contracts. No paid jobs are implemented."""
import json
from http.client import HTTPConnection, HTTPException
from typing import Protocol, TypedDict

class GenerationRequest(TypedDict):
    episode_id: int
    engine: str
    prompt: str
    max_cost_cents: int

class GenerationResult(TypedDict):
    external_job_id: str
    status: str
    artifact_paths: list[str]

class GenerationAdapter(Protocol):
    def submit(self, request: GenerationRequest) -> str: ...
    def poll(self, job_id: str) -> GenerationResult: ...
    def cancel(self, job_id: str) -> None: ...

class GPUProvider(Protocol):
    def provision(self, *, max_cost_cents: int) -> str: ...
    def terminate(self, instance_id: str) -> None: ...

class CatalogPublisher(Protocol):
    def publish(self, catalog: dict) -> str: ...


def ollama_status():
    """Probe only the local Ollama API; never generate or download models."""
    result = {'engine': 'ollama', 'enabled': False, 'mode': 'local_offline', 'models': []}
    conn = HTTPConnection('127.0.0.1', 11434, timeout=1.5)
    try:
        conn.request('GET', '/api/tags')
        response = conn.getresponse()
        if response.status != 200:
            return result
        raw = json.loads(response.read(1024 * 1024))
        if not isinstance(raw, dict) or not isinstance(raw.get('models'), list):
            return result
        models = [m['name'] for m in raw['models'] if isinstance(m, dict) and isinstance(m.get('name'), str) and m['name']]
        return {**result, 'enabled': bool(models), 'mode': 'local_online' if models else 'local_no_models', 'models': models}
    except (OSError, HTTPException, ValueError):
        return result
    finally:
        conn.close()
