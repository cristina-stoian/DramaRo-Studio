from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, StringConstraints, Field

Name = Annotated[str, StringConstraints(strip_whitespace=True,min_length=1,max_length=150)]
Notes = Annotated[str, StringConstraints(max_length=100000)]
Positive = Annotated[int, Field(gt=0,le=100000)]
Status = Literal['draft','script','storyboard','video','audio','editing','review','approved']
Engine = Literal['ollama','qwen-image','wan','ltx','tts','ffmpeg','comfyui']

class Input(BaseModel):
    model_config=ConfigDict(extra='forbid')
class SeriesInput(Input):
    title: Name
    genre: Name = 'Dramă'
    synopsis: Notes = ''
class SeasonInput(Input):
    number: Positive = 1
    title: Annotated[str,StringConstraints(max_length=150)] = ''
class EpisodeInput(Input):
    number: Positive
    title: Name
    script: Notes = ''
    storyboard: Notes = ''
    duration_seconds: Annotated[int,Field(ge=1,le=3600)] = 60
    premium: bool = False
class StatusInput(Input):
    status: Status
class CharacterInput(Input):
    name: Name
    description: Notes = ''
    voice_notes: Notes = ''
class CostInput(Input):
    series_id: int | None = None
    episode_id: int | None = None
    category: Name
    cents: Annotated[int, Field(ge=0,le=100000000)]
    notes: Notes = ''
class JobInput(Input):
    episode_id: int
    engine: Engine
    prompt: Annotated[str,StringConstraints(strip_whitespace=True,min_length=1,max_length=100000)]
