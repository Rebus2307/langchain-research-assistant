# LangChain Research Assistant

Asistente de investigación con IA construido con **LangChain 1.x**, usando un LLM **100 % gratuito** (Gemini vía `freelm`), herramientas de búsqueda web y Wikipedia, y salida estructurada con Pydantic.

El programa te pide un tema por consola, investiga usando el Agent, guarda el resultado en un archivo `.txt` y te permite investigar varios temas seguidos en la misma sesión.

---

## Tabla de contenidos

- [Arquitectura](#arquitectura)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Configuración](#configuración)
- [Uso](#uso)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Salida estructurada](#salida-estructurada)
- [Solución de problemas](#solución-de-problemas)
- [Notas técnicas](#notas-técnicas)
- [Licencia](#licencia)

---

## Arquitectura

- **LLM**: Gemini gratuito a través de `freelm serve` (endpoint local compatible con OpenAI)
- **Agent**: `create_agent` de LangChain 1.x (basado en LangGraph)
- **Salida estructurada**: `PydanticOutputParser` con el esquema `ResearchOutput`
- **Herramientas**:
  - `duckduckgo_search` — búsqueda web gratuita (`ddgs`)
  - `wikipedia` — consultas enciclopédicas en español
  - `save_to_txt` — guarda resultados con fecha/hora en `.txt`

```
┌─────────────┐      ┌──────────────────────┐      ┌─────────────────┐
│  Usuario    │─────▶│  main.py (Agent)     │─────▶│  freelm serve   │
│  (consola)  │      │  create_agent        │◀─────│  (localhost)    │
└─────────────┘      │  + Pydantic parser   │      │  Gemini gratuito│
                     └──────────┬───────────┘      └─────────────────┘
                                │
                    ┌───────────┼───────────┐
                    ▼           ▼           ▼
             duckduckgo_search  wikipedia  save_to_txt
                                              │
                                              ▼
                                     research_output.txt
```

---

## Requisitos

- **Python 3.10+** (probado con 3.12)
- **Cuenta de Google** para obtener una API key gratuita de Gemini (sin tarjeta de crédito)
- **Windows / Linux / macOS** (los ejemplos usan PowerShell en Windows)

---

## Instalación

### 1. Clonar el repositorio

```powershell
git clone https://github.com/TU_USUARIO/langchain-research-assistant.git
cd langchain-research-assistant
```

### 2. Crear y activar el entorno virtual

**Windows (PowerShell):**

```powershell
python -m venv .venv

# Si PowerShell bloquea la activación de scripts, ejecuta primero:
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned

.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

> ⚠️ **Importante**: verifica que el prompt de tu terminal muestre `(.venv)` al inicio antes de instalar dependencias. Si no aparece, el entorno no está activo.

### 3. Instalar dependencias

```powershell
python -m pip install -r requirements.txt
```

> Usa `python -m pip` en lugar de `pip` a secas para asegurarte de que instalas dentro del `.venv` activo y no en el Python global.

### 4. Configurar el intérprete en VS Code (recomendado)

Si usas VS Code y ves avisos como `Import "dotenv" could not be resolved`:

1. Presiona `Ctrl + Shift + P`
2. Escribe y selecciona **Python: Select Interpreter**
3. Elige `.\.venv\Scripts\python.exe` (aparece como `Python 3.12.x ('.venv': venv)`)
4. Si no aparece, usa **Enter interpreter path...** → **Find...** y navega hasta `.venv\Scripts\python.exe`

---

## Configuración

### 1. Obtener una API key gratuita de Gemini

1. Visita **https://aistudio.google.com/apikey**
2. Inicia sesión con tu cuenta de Google
3. Haz clic en **Create API Key** y copia la clave (formato `AIza...`)

> No se requiere tarjeta de crédito para el nivel gratuito.

### 2. Crear el archivo `.env`

En la raíz del proyecto, crea un archivo llamado `.env` con:

```env
GEMINI_API_KEY=AIza...tu_clave_aqui
```

Puedes crearlo desde PowerShell:

```powershell
notepad .env
```

> ⚠️ `.env` está en `.gitignore` y **no** se sube al repositorio. Nunca compartas tu clave.

---

## Uso

El proyecto necesita **dos terminales**: una para el servidor local de `freelm` y otra para ejecutar el asistente.

### Terminal 1 — Iniciar el servidor `freelm`

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1

# Cargar el .env en las variables de entorno de esta ventana
Get-Content .env | ForEach-Object { $name, $value = $_.split('=', 2); Set-Item Env:$name $value }

freelm serve
```

Debe mostrar algo como:

```
freelm 0.7.8: OpenAI-compatible endpoint on http://127.0.0.1:4000/v1
providers: google · strategy: smart
use it:    base_url=http://127.0.0.1:4000/v1  api_key=anything  model=auto
```

**Deja esta ventana abierta** mientras usas el asistente.

### Terminal 2 — Ejecutar el asistente

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
python main.py
```

Verás:

```
¿Qué tema quieres investigar? > 
```

Escribe un tema (por ejemplo `cambio climático`) y presiona Enter. El Agent:

1. Decide qué herramientas usar (Wikipedia, DuckDuckGo, etc.)
2. Investiga el tema
3. Devuelve un JSON estructurado
4. Lo guarda en `research_output.txt` con fecha y hora

Al final pregunta:

```
¿Investigar otro tema? (s/n): 
```

- `s` → vuelve a pedir tema y repite el ciclo
- cualquier otra cosa (o Enter) → muestra `¡Hasta luego!` y termina

### Ejemplo de salida

```
¿Qué tema quieres investigar? > inteligencia artificial

=== RAW OUTPUT ===
{"topic": "Inteligencia artificial", "summary": "La inteligencia artificial (IA) es...", "sources": ["https://es.wikipedia.org/wiki/Inteligencia_artificial"], "tools_used": ["wikipedia"]}

=== PARSED ===
topic: Inteligencia artificial
summary: La inteligencia artificial (IA) es...
sources: ['https://es.wikipedia.org/wiki/Inteligencia_artificial']
tools_used: ['wikipedia']

=== SAVED ===
Contenido guardado en C:\...\research_output.txt (620 caracteres)

¿Investigar otro tema? (s/n): n
¡Hasta luego!
```

---

## Estructura del proyecto

```
langchain-research-assistant/
├── .env                  # (no subido a Git) claves API
├── .gitignore
├── main.py               # Agent + bucle interactivo
├── schemas.py            # Modelo Pydantic ResearchOutput
├── tools.py              # DuckDuckGo, Wikipedia, save_to_txt
├── requirements.txt
├── research_output.txt   # (generado, no subido a Git)
└── README.md
```

---

## Salida estructurada

Cada ejecución produce un JSON que cumple el esquema `ResearchOutput`:

```json
{
  "topic": "Inteligencia artificial",
  "summary": "La inteligencia artificial (IA) es una disciplina...",
  "sources": ["https://es.wikipedia.org/wiki/Inteligencia_artificial"],
  "tools_used": ["wikipedia"]
}
```

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `topic` | `str` | Tema principal de la investigación |
| `summary` | `str` | Resumen conciso de los hallazgos |
| `sources` | `List[str]` | URLs o referencias consultadas |
| `tools_used` | `List[str]` | Nombres de las herramientas invocadas |

El resultado se guarda en `research_output.txt` con un bloque por ejecución:

```
============================================================
Fecha: 2026-12-26 21:36:37
============================================================
{
  "topic": "...",
  "summary": "...",
  "sources": [...],
  "tools_used": [...]
}
```

---

## Solución de problemas

### `No se puede cargar el archivo ... Activate.ps1 ... está deshabilitada`

PowerShell bloquea la ejecución de scripts por defecto. Solución temporal (solo para la ventana actual):

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

Luego vuelve a activar el `.venv`.

### `ModuleNotFoundError: No module named 'dotenv'`

El `.venv` no tiene las dependencias instaladas. Esto pasa si `pip install` se ejecutó cuando el `.venv` no estaba activo (se instaló en el Python global).

Solución:

```powershell
# Verifica que el prompt muestre (.venv)
.\.venv\Scripts\Activate.ps1

# Instala dentro del .venv
python -m pip install -r requirements.txt
```

Verifica con:

```powershell
python -c "import dotenv; print(dotenv.__file__)"
```

La ruta debe estar dentro de `...\langchain-research-assistant\.venv\...`.

### `freelm.errors.ConfigError: no provider keys found`

`freelm serve` no encontró la clave. Asegúrate de cargar el `.env` en la misma ventana antes de iniciar el servidor:

```powershell
Get-Content .env | ForEach-Object { $name, $value = $_.split('=', 2); Set-Item Env:$name $value }
freelm serve
```

Debe mostrar `providers: google` (no `providers: kilo, ovh` ni `no API keys found`).

### `Connection refused` al ejecutar `main.py`

`freelm serve` no está corriendo en la Terminal 1. Inícialo antes de ejecutar `main.py`.

### `DDGSException: DNSError` o `duckduckgo_search falló`

Fallo transitorio de DuckDuckGo (límite de frecuencia o DNS). La herramienta está envuelta con manejo de errores, así que el Agent continúa y usa Wikipedia. Si persiste, espera unos segundos y reintenta.

### `PARSE ERROR` al parsear la salida

El LLM devolvió texto extra alrededor del JSON. Ocurre ocasionalmente con modelos pequeños. Soluciones:
- Reintentar la ejecución (suele resolverse solo)
- Ajustar el prompt del sistema en `main.py` para ser más estricto con el formato JSON
- Cambiar de modelo en `freelm` (por ejemplo, añadir una clave gratuita de Groq u OpenRouter al `.env`)

### Avisos de VS Code: `Import "..." could not be resolved`

VS Code está usando el intérprete global en lugar del `.venv`. Sigue el paso 4 de [Instalación](#instalación) para seleccionar `.venv\Scripts\python.exe`.

### Los acentos se ven como `Ã³`, `Ã¡` en PowerShell

Es un problema de codificación de la consola (cp1252), no de los datos. El archivo `research_output.txt` está en UTF-8 y se ve bien en VS Code o Notepad. Si quieres forzar UTF-8 en PowerShell:

```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
```

---

## Notas técnicas

- **`freelm` vs LangChain**: `FreeLLM` de `freelm` no es un `BaseChatModel` de LangChain (no tiene `bind_tools`), por lo que no se puede pasar directamente a `create_agent`. La solución es iniciar `freelm serve` (endpoint local compatible con OpenAI) y conectarse con `ChatOpenAI`.
- **Proveedores gratuitos**: `freelm` enruta automáticamente entre proveedores gratuitos. Si añades claves de Groq (`GROQ_API_KEY`), OpenRouter (`OPENROUTER_API_KEY`), NVIDIA (`NVIDIA_API_KEY`), etc. al `.env`, los usará como respaldo cuando Gemini alcance su cuota.
- **`duckduckgo-search` → `ddgs`**: el paquete `duckduckgo-search` fue renombrado a `ddgs`. `langchain-community` 0.4.x importa `ddgs` internamente; por eso `requirements.txt` usa `ddgs>=9.0.0`.
- **Guardado explícito**: `run_research` guarda el resultado en `.txt` llamando directamente a `save_to_txt` tras el parseo, en lugar de depender de que el LLM decida invocar la herramienta. Así el archivo se guarda siempre que el parseo sea exitoso.
- **Reconstrucción del Agent**: cada tema reconstruye el Agent (`build_agent()`). Es simple y funcional; si se investigan muchos temas seguidos y se nota lentitud, se puede optimizar construyendo el Agent una sola vez fuera del bucle.

---