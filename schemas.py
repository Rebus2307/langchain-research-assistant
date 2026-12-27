from pydantic import BaseModel, Field
from typing import List


class ResearchOutput(BaseModel):
    """Esquema de salida estructurada del asistente de investigación."""
    topic: str = Field(description="Tema principal de la investigación")
    summary: str = Field(description="Resumen conciso de los hallazgos")
    sources: List[str] = Field(
        default_factory=list,
        description="Lista de URLs o referencias consultadas"
    )
    tools_used: List[str] = Field(
        default_factory=list,
        description="Nombres de las herramientas invocadas durante la investigación"
    )