from datetime import datetime
from pathlib import Path

from langchain_community.tools import DuckDuckGoSearchRun
from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain_core.tools import tool


# --- Herramienta 1: Búsqueda web (DuckDuckGo) con manejo de errores ---
_duckduckgo_raw = DuckDuckGoSearchRun()


@tool
def duckduckgo_search(query: str) -> str:
    """Busca en la web información actualizada sobre un tema.
    Úsala cuando necesites datos recientes, noticias o fuentes externas.
    """
    try:
        return _duckduckgo_raw.invoke(query)
    except Exception as e:
        return (
            f"[duckduckgo_search falló: {e}. "
            "Intenta reformular la consulta o usar wikipedia.]"
        )


# --- Herramienta 2: Wikipedia ---
wikipedia_api = WikipediaAPIWrapper(
    top_k_results=2,
    doc_content_chars_max=2000,
    lang="es",
)

wikipedia_tool = WikipediaQueryRun(
    name="wikipedia",
    description=(
        "Consulta Wikipedia en español para obtener resúmenes enciclopédicos "
        "sobre un tema. Úsala para conceptos, definiciones o contexto histórico."
    ),
    api_wrapper=wikipedia_api,
)


# --- Herramienta 3: Guardar a txt ---
@tool
def save_to_txt(content: str, filename: str = "research_output.txt") -> str:
    """Guarda el contenido de la investigación en un archivo .txt con fecha y hora.

    Args:
        content: Texto completo a guardar (puede ser JSON o texto plano).
        filename: Nombre del archivo de salida. Por defecto 'research_output.txt'.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    path = Path(filename)

    with path.open("a", encoding="utf-8") as f:
        f.write(f"\n{'=' * 60}\n")
        f.write(f"Fecha: {timestamp}\n")
        f.write(f"{'=' * 60}\n")
        f.write(content)
        f.write("\n")

    return f"Contenido guardado en {path.resolve()} ({len(content)} caracteres)"


# Lista de herramientas para el Agent
ALL_TOOLS = [duckduckgo_search, wikipedia_tool, save_to_txt]