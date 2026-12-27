# LangChain Research Assistant

Asistente de investigación con IA construido con **LangChain 1.x**, usando un LLM **100 % gratuito** (Gemini vía `freelm`) y herramientas de búsqueda web, Wikipedia y guardado en archivo.

## Arquitectura

- **LLM**: Gemini gratuito a través de `freelm serve` (endpoint local compatible con OpenAI)
- **Agent**: `create_agent` de LangChain 1.x (basado en LangGraph)
- **Salida estructurada**: `PydanticOutputParser` con el esquema `ResearchOutput`
- **Herramientas**:
  - `duckduckgo_search` — búsqueda web gratuita (`ddgs`)
  - `wikipedia` — consultas enciclopédicas en español
  - `save_to_txt` — guarda resultados con fecha/hora en `.txt`

## Requisitos

- Python 3.10+ (probado con 3.12)
- Cuenta de Google para obtener una API key gratuita de Gemini (sin tarjeta de crédito)

## Instalación

```powershell
# 1. Clonar el repo
git clone https://github.com/TU_USUARIO/langchain-research-assistant.git
cd langchain-research-assistant

# 2. Crear y activar el entorno virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Instalar dependencias
pip install -r requirements.txt
```

## Configuración

1. Obtén una API key gratuita en https://aistudio.google.com/apikey
2. Crea un archivo `.env` en la raíz del proyecto:

```env
GEMINI_API_KEY=AIza...tu_clave_aqui
```

> ⚠️ `.env` está en `.gitignore` y **no** se sube al repositorio.

## Uso

### Terminal 1 — Iniciar el servidor `freelm`

```powershell
.\.venv\Scripts\Activate.ps1
Get-Content .env | ForEach-Object { $name, $value = $_.split('=', 2); Set-Item Env:$name $value }
freelm serve
```

Debe mostrar: `OpenAI-compatible endpoint on http://127.0.0.1:4000/v1` y `providers: google`.

### Terminal 2 — Ejecutar el asistente

```powershell
.\.venv\Scripts\Activate.ps1
python main.py
```

Para cambiar el tema, edita la línea final de `main.py`:

```python
run_research("tu tema aquí")
```

El resultado se guarda en `research_output.txt` (se va añadiendo un bloque por ejecución).

## Estructura del proyecto

```
langchain-research-assistant/
├── .env                  # (no subido a Git) claves API
├── .gitignore
├── main.py               # Agent + ejecución
├── schemas.py            # Modelo Pydantic ResearchOutput
├── tools.py              # DuckDuckGo, Wikipedia, save_to_txt
├── requirements.txt
├── research_output.txt   # (generado, no subido a Git)
└── README.md
```

## Salida estructurada

Cada ejecución produce un JSON que cumple el esquema `ResearchOutput`:

```json
{
  "topic": "Inteligencia artificial",
  "summary": "La inteligencia artificial (IA) es...",
  "sources": ["https://es.wikipedia.org/wiki/Inteligencia_artificial"],
  "tools_used": ["wikipedia"]
}
```

## Notas

- `duckduckgo_search` puede fallar ocasionalmente por límites de frecuencia o DNS; la herramienta está envuelta con manejo de errores para que el Agent continúe.
- Si Gemini alcanza su cuota gratuita, `freelm` puede cambiar automáticamente a otros proveedores gratuitos (Groq, OpenRouter, etc.) si añades sus claves al `.env`.
- Los acentos pueden verse como `Ã³` en PowerShell por la codificación de la consola; el archivo `.txt` está en UTF-8 y se ve bien en VS Code o Notepad.