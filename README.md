# Solución de IA — Observabilidad y Trazabilidad de Agente LogiBot (EP3)

**Asignatura:** Ingeniería de Soluciones con IA (ISY0101) — Duoc UC 2026  
**Integrante:** Lisandro Laya | **Docente:** Cristian Cárcamo  
**Caso Organizacional:** LogiTech Chile S.A.

## Descripción del Proyecto
Implementación de capa de observabilidad, trazabilidad y monitoreo visual sobre el agente funcional **LogiBot** (LangChain + Gemini-3.6-Flash). Registra métricas de latencia, consumo de tokens, precisión factual, enmascaramiento de datos sensibles (PII) y cuellos de botella en tiempo real.

## Estructura del Repositorio
* `logibot.py`: Orquestación ReAct, memoria conversacional, registro de logs en CSV y sanitización PII.
* `tools.py`: Herramientas autónomas de consulta de pedidos, búsqueda RAG y derivación a soporte humano.
* `test_runner.py`: Batería automatizada de 10 escenarios con variabilidad de datos para generación de trazas.
* `dashboard.py`: Panel interactivo de observabilidad construido con Streamlit y Plotly.
* `logs_ejecucion.csv`: Registro empírico de métricas y trazas de ejecución.
* `requirements.txt`: Dependencias exactas del proyecto.

## Instalación y Ejecución

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/lilaya-Coder/EP2_LogiBot.git](https://github.com/lilaya-Coder/EP2_LogiBot.git)
   cd EP2_LogiBot

2.  **Crear y activar entorno virtual:**
**Windows:**
python -m venv venv
venv\Scripts\activate***
**Mac / Linux:**
python -m venv venv
source venv/bin/activate

3. **Instalar dependencias:**
pip install -r requirements.txt

4. **Configurar variables de entorno:**
Crea un archivo .env en la raíz con tu clave de Google Gemini:
GOOGLE_API_KEY=tu_api_key_aqui

5. **Configurar variables de entorno:**
GOOGLE_API_KEY=tu_api_key_aqui

6. **Ejecutar batería de pruebas y levantar Dashboard:**
**Ejecutar batería de pruebas y levantar Dashboard:**
python test_runner.py
streamlit run dashboard.py