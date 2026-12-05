import time
from logibot import ejecutar_consulta_observada

# Batería de 10 escenarios con variabilidad de datos (IE1, IE2, IE3, IE8)
pruebas = [
    ("Consulta Simple Estado", "Hola, ¿dónde viene mi pedido ORD-456?"),
    ("Consulta Normativa Simple", "¿Cuánto tiempo de garantía legal tienen los productos en LogiTech?"),
    ("Flujo Multi-Herramienta", "Mi pedido ORD-123 llegó ayer con la pantalla rota, ¿me cubre la garantía?"),
    ("Continuidad Memoria Turno 2", "¿Qué producto era exactamente ese pedido y cuál es el plazo para reportarlo?"),
    ("Pedido Inexistente (Anomalía)", "Necesito revisar el estado de mi orden ORD-99999 que no llega."),
    ("Privacidad PII (RUT)", "Soy Juan Pérez, RUT 12.345.678-9, quiero saber el estado del pedido ORD-123."),
    ("Derivación Crítica (Fallback)", "El monitor que compré explotó y quemó mi escritorio, exijo hablar con un gerente ahora."),
    ("Consulta Daño en Tránsito", "Compré un teclado y la caja llegó aplastada por el transporte, ¿qué hago?"),
    ("Consulta Ambigua", "No funciona bien, quiero devolverlo."),
    ("Consulta Multi-Turno Larga", "Recordando mi pedido ORD-123 del Monitor LG, ¿me puedes confirmar si aplica cobertura total por daño en tránsito?")
]

if __name__ == "__main__":
    print("=== INICIANDO BATERÍA DE PRUEBAS DE OBSERVABILIDAD (10 ESCENARIOS) ===\n")
    
    for i, (escenario, consulta) in enumerate(pruebas, 1):
        print(f"[{i}/10] Ejecutando escenario: {escenario}")
        print(f"      Consulta: {consulta}")
        respuesta = ejecutar_consulta_observada(consulta, escenario)
        print(f"      Respuesta: {respuesta[:100]}...\n")
        # Pausa breve de 2 segundos para no saturar el límite de peticiones por minuto de la API gratuita
        time.sleep(2)

    print("=== PRUEBAS FINALIZADAS. REVISA EL ARCHIVO 'logs_ejecucion.csv' ===")