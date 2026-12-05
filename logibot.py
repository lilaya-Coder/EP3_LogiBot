# agent.py
import os
import re
import time
import csv
from datetime import datetime
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_classic.memory import ConversationBufferMemory
from tools import consultar_estado_pedido, consultar_garantias_rag, derivar_soporte_humano

# 1. Cargar variables de entorno
load_dotenv()

# 2. Inicializar LLM y Memoria
llm = ChatGoogleGenerativeAI(model="gemini-3.6-flash")
memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

# 3. Herramientas disponibles
tools = [consultar_estado_pedido, consultar_garantias_rag, derivar_soporte_humano]

# 4. Prompt del Agente con reglas estrictas
prompt = ChatPromptTemplate.from_messages([
    ("system", "Eres LogiBot, asistente técnico de LogiTech Chile S.A. Resuelve dudas usando tus herramientas. Siempre basa tus respuestas en los datos recuperados y cita la fuente exacta."),
    MessagesPlaceholder(variable_name="chat_history"),
    ("user", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
])

# 5. Configurar Agente con retorno de pasos intermedios para trazabilidad
agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    memory=memory,
    verbose=True,
    return_intermediate_steps=True
)

LOG_FILE = "logs_ejecucion.csv"

def enmascarar_pii(texto: str) -> str:
    """Protocolo de privacidad (IE8): oculta RUTs chilenos y números de tarjeta antes de guardar logs."""
    texto = re.sub(r'\b\d{1,2}\.\d{3}\.\d{3}-[\dkK]\b', '[RUT_PROTEGIDO]', texto)
    texto = re.sub(r'\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b', '[TARJETA_PROTEGIDA]', texto)
    return texto

def registrar_log(consulta: str, respuesta: str, latencia_ms: float, herramientas: list, estado: str, escenario: str):
    """Guarda métricas de observabilidad (IE1, IE2, IE3) en CSV."""
    archivo_existe = os.path.isfile(LOG_FILE)
    
    # Estimación de tokens (aprox. 4 caracteres por token + historial en memoria)
    historial_len = len(str(memory.load_memory_variables({})["chat_history"]))
    tokens_in = int((len(consulta) + historial_len) / 4)
    tokens_out = int(len(respuesta) / 4)
    
    # Validación de precisión/consistencia: ¿citó fuente o confirmó estado correctamente?
    tiene_cita = "Fuente:" in respuesta or "ORD-" in respuesta or "Ticket" in respuesta
    precision = 100 if (estado == "OK" and tiene_cita) else (50 if estado == "OK" else 0)

    with open(LOG_FILE, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not archivo_existe:
            writer.writerow([
                "timestamp", "escenario", "consulta", "herramientas_usadas",
                "num_pasos", "latencia_ms", "tokens_entrada", "tokens_salida",
                "precision_pct", "estado", "respuesta_resumen"
            ])
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            escenario,
            enmascarar_pii(consulta),
            " -> ".join(herramientas) if herramientas else "Ninguna (Directo)",
            len(herramientas),
            round(latencia_ms, 2),
            tokens_in,
            tokens_out,
            precision,
            estado,
            enmascarar_pii(respuesta[:120]).replace("\n", " ") + "..."
        ])

def ejecutar_consulta_observada(consulta: str, escenario: str = "General"):
    """Ejecuta el agente midiendo tiempos, trazabilidad y capturando errores."""
    inicio = time.time()
    try:
        resultado = agent_executor.invoke({"input": consulta})
        latencia_ms = (time.time() - inicio) * 1000
        
        # Extraer nombres de herramientas ejecutadas en orden
        pasos = resultado.get("intermediate_steps", [])
        herramientas = [accion.tool for accion, _ in pasos]
        
        respuesta = resultado["output"]
        if isinstance(respuesta, list):
            respuesta = " ".join([b.get("text", "") for b in respuesta if isinstance(b, dict)])
            
        estado = "DERIVADO" if "derivar_soporte_humano" in herramientas else "OK"
        registrar_log(consulta, str(respuesta), latencia_ms, herramientas, estado, escenario)
        return str(respuesta)
        
    except Exception as e:
        latencia_ms = (time.time() - inicio) * 1000
        registrar_log(consulta, f"ERROR: {str(e)}", latencia_ms, [], "ERROR", escenario)
        return f"Error en ejecución: {str(e)}"

if __name__ == "__main__":
    print("--- PRUEBA DE OBSERVABILIDAD LOGIBOT ---")
    resp = ejecutar_consulta_observada("Hola, mi pedido ORD-123 llegó ayer con la pantalla rota.", "Daño en tránsito")
    print(f"\n[LogiBot]: {resp}")