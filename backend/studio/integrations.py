"""Future adapter contracts only. No external calls or paid jobs are implemented."""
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
