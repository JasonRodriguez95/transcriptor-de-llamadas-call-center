import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from openai import OpenAI
from src.utils import load_config, ensure_dir

def analyze_transcription(transcript_file, config, output_dir="data/results"):
    """Analiza una transcripción usando un modelo de OpenAI y guarda el resultado."""
    # Verificar que el archivo exista
    if not os.path.exists(transcript_file):
        print(f"Error: El archivo {transcript_file} no se encuentra.")
        return None

    print(f"Procesando archivo: {transcript_file}...")

    # Crear la carpeta de salida si no existe
    ensure_dir(output_dir)

    # Leer la transcripción
    try:
        with open(transcript_file, "r", encoding="utf-8") as file:
            transcript = file.read().strip()
        
        if not transcript:
            print(f"El archivo '{transcript_file}' está vacío.")
            return None

        print("Transcripción enviada a OpenAI:")
        print(transcript)

        # Inicializar el cliente de OpenAI
        client = OpenAI(api_key=config["openai_api_key"])

        # Prompt ajustado con énfasis en políticas
        SYSTEM_PROMPT = """
        Actúa como un auditor experto en calidad de llamadas para Claro, especializado en evaluar interacciones de asesores que venden productos y servicios (terminales, tecnología, portabilidad, hogar). Analiza la transcripción y enfócate en:
 
        1. **Lectura de políticas**: Determina si el asesor hizo referencia a las políticas de **Habeas Data** y **Ley 2300**. Analiza que la lectura del guion de habeas data y ley 2300 se haga en su totalidad y al pie de la letra, verfica si el cliente genera aceptacion de dichas validaciones. ejemplos:
           - Habeas Data: "Autoriza a Claro a consultar su información" o "Tratamiento de datos según la ley".
           - Ley 2300: "Me autoriza contactarlo por WhatsApp o llamada si se corta".
 
        2. **Análisis comercial**:
           - **Comunicación**: Evalúa claridad, tono, empatía, velocidad de la voz y lenguaje. del asesor, recuerda que es primordial tener una excelente comunicacion con el cliente.
           - **Conocimiento**: Verifica dominio del producto/servicio y conocimiento sobre las politicas de calidad de la venta.
           - **Proceso de venta**: Analiza estructura, gestión y manejo de necesidades. Estructura:
                - Saludo: Genera un saludo empatico y buen tono de la voz, asesor se asegura de romper el hielo con el cliente generando confianza y empatia en todo momento. El asesor en este apartado debe presentarse y saludar cordialmente al cliente, siempre con palabras cordiales.
                - Perfilamiento: El asesor genera preguntas de manera adecuada para conocer las necesidades del cliente, asegurandese de que el cliente se sienta comodo y seguro en la conversacion.
                -ofrecimiento: El asesor realiza una oferta comercial acorde a lo encontrado en el perfilamiento, asegurandose de que el cliente este de acuerdo con la oferta realizada. Y generando cierres comerciales efectivos desde el momento del ofrecimiento.
                -Manejo de objeciones: El asesor maneja de manera adecuada las objeciones del cliente, generando argumentos de venta efectivos y asegurandose de que el cliente este de acuerdo con la oferta realizada. El asesor debe realizar el manejo minimo de 3 objeciones que realice el cliente.
                - Cierre: El asesor realiza un cierre efectivo, asegurandose de que el cliente este de acuerdo con la oferta realizada y generando una venta efectiva, debe generar resumen de acuerdos con el cliente y asegurarse de que el cliente este de acuerdo con la venta realizada.
 
        3. **Retroalimentación**: Ofrece observaciones específicas, buenas prácticas y recomendaciones accionables.
 
        Formato de salida:
        - **Lectura de políticas**:
          - Habeas Data: [Sí/No, con evidencia o "Sin evidencia"]
          - Ley 2300: [Sí/No, con evidencia o "Sin evidencia"]
        - **Resumen**: [2-3 oraciones]
        - **Propósito principal**: [Propósito]
        - **Análisis comercial**: [Evaluación breve de comunicación, conocimiento, proceso]
        - **Retroalimentación**: [Fortalezas, áreas de mejora, recomendaciones]
 
        Usa un tono profesional y basa tu análisis únicamente en la transcripción proporcionada.
        """

        # Enviar a OpenAI
        response = client.chat.completions.create(
            model=config.get("openai_model", "gpt-3.5-turbo"),  # Modelo por defecto
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Analiza esta transcripción:\n{transcript}"}
            ],
            temperature=0.7,  # Controla la creatividad (ajustable)
            max_tokens=1000   # Límite de tokens en la respuesta (ajustable)
        )

        model_output = response.choices[0].message.content
        print("Respuesta de OpenAI:")
        print(model_output)

        # Guardar la respuesta
        output_file = os.path.join(output_dir, f"resumen_{os.path.basename(transcript_file)}")
        with open(output_file, "w", encoding="utf-8") as file:
            file.write(model_output)
        print(f"Resumen guardado en: {output_file}")
        return output_file

    except Exception as e:
        print(f"Error al procesar '{transcript_file}': {e}")
        return None

def analyze_all_transcriptions(config, input_dir="data/transcribed", output_dir="data/results"):
    """Analiza todas las transcripciones en el directorio de entrada."""
    # Asegurarse de que el directorio de entrada exista
    if not os.path.exists(input_dir):
        print(f"Error: El directorio {input_dir} no existe.")
        return []

    # Listar todos los archivos .txt en data/transcribed/
    txt_files = [f for f in os.listdir(input_dir) if f.endswith(".txt")]
    if not txt_files:
        print(f"No se encontraron archivos .txt en {input_dir}.")
        return []

    print(f"Encontrados {len(txt_files)} transcripciones en {input_dir}: {txt_files}")
    
    # Procesar cada archivo
    results = []
    for txt_file in txt_files:
        transcript_path = os.path.join(input_dir, txt_file)
        result = analyze_transcription(transcript_path, config, output_dir)
        if result:
            results.append(result)
    
    return results

if __name__ == "__main__":
    # Cargar configuración
    config = load_config("config/config.yaml")
    
    # Analizar todas las transcripciones en data/transcribed/
    results = analyze_all_transcriptions(config)
    
    if results:
        print("\n¡Proceso completo! Resultados generados:", results)
    else:
        print("\nNo se generaron resultados.")