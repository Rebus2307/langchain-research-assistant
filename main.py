from dotenv import load_dotenv
load_dotenv()

from langchain_core.output_parsers import PydanticOutputParser
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from schemas import ResearchOutput
from tools import ALL_TOOLS, save_to_txt


def build_agent():
    parser = PydanticOutputParser(pydantic_object=ResearchOutput)

    system_prompt = (
        "Eres un asistente de investigación. Usa las herramientas disponibles "
        "para investigar el tema solicitado. Cuando tengas suficiente información, "
        "responde ÚNICAMENTE con un JSON válido que cumpla el siguiente esquema, "
        "sin texto adicional ni bloques de código:\n\n"
        f"{parser.get_format_instructions()}"
    )

    llm = ChatOpenAI(
        base_url="http://127.0.0.1:4000/v1",
        api_key="freelm",
        model="auto",
        temperature=0.3,
    )

    agent = create_agent(
        model=llm,
        tools=ALL_TOOLS,
        system_prompt=system_prompt,
    )
    return agent, parser


def get_topic() -> str:
    """Pide el tema al usuario por consola, rechazando entradas vacías."""
    while True:
        topic = input("¿Qué tema quieres investigar? > ").strip()
        if topic:
            return topic
        print("El tema no puede estar vacío. Inténtalo de nuevo.\n")


def run_research(topic: str):
    agent, parser = build_agent()
    result = agent.invoke({
        "messages": [{"role": "user", "content": f"Investiga sobre: {topic}"}]
    })

    raw = result["messages"][-1].content
    print("\n=== RAW OUTPUT ===")
    print(raw)

    try:
        parsed = parser.parse(raw)
        print("\n=== PARSED ===")
        print(f"topic: {parsed.topic}")
        print(f"summary: {parsed.summary}")
        print(f"sources: {parsed.sources}")
        print(f"tools_used: {parsed.tools_used}")

        save_msg = save_to_txt.invoke({
            "content": parsed.model_dump_json(indent=2),
            "filename": "research_output.txt",
        })
        print(f"\n=== SAVED ===\n{save_msg}")
        return parsed
    except Exception as e:
        print(f"\n=== PARSE ERROR ===\n{e}")
        return None


if __name__ == "__main__":
    while True:
        topic = get_topic()
        run_research(topic)

        again = input("\n¿Investigar otro tema? (s/n): ").strip().lower()
        if again != "s":
            print("¡Hasta luego!")
            break