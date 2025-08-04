import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from deepgram import DeepgramClient, PrerecordedOptions
from src.utils import load_config, ensure_dir

def transcribe_audio(audio_path, config, output_dir="data/transcribed"):
    """Transcribe un archivo de audio usando Deepgram y guarda el resultado."""
    # Verificar que el archivo exista
    if not os.path.exists(audio_path):
        print(f"Error: El archivo {audio_path} no se encuentra.")
        return None

    print(f"Procesando el archivo: {audio_path}...")
    
    # Crear la carpeta de salida si no existe
    ensure_dir(output_dir)

    # Inicializar el cliente de Deepgram
    try:
        deepgram = DeepgramClient(config["deepgram_api_key"])

        # Leer el archivo WAV
        with open(audio_path, "rb") as audio_file:
            buffer_data = audio_file.read()

        # Configurar opciones de transcripción
        options = PrerecordedOptions(
            model="nova-2",  # Modelo de transcripción
            language="es",   # Idioma (español)
            punctuate=True,  # Añadir puntuación
            diarize=True     # Identificar diferentes hablantes
        )

        # Enviar el audio a Deepgram
        response = deepgram.listen.rest.v("1").transcribe_file(
            {"buffer": buffer_data, "mimetype": "audio/wav"},
            options
        )

        # Extraer la transcripción
        transcript = response["results"]["channels"][0]["alternatives"][0]["transcript"]
        if not transcript:
            print("No se detectó transcripción en el audio.")
            return None

        print("Transcripción obtenida:")
        print(transcript)

        # Guardar la transcripción
        output_file = os.path.join(output_dir, f"{os.path.splitext(os.path.basename(audio_path))[0]}.txt")
        with open(output_file, "w", encoding="utf-8") as text_file:
            text_file.write(transcript)
        print(f"Transcripción guardada en: {output_file}")
        return output_file

    except Exception as e:
        print(f"Error al procesar con Deepgram: {e}")
        return None

def transcribe_all_audios(config, input_dir="data/raw", output_dir="data/transcribed"):
    """Transcribe todos los archivos WAV en el directorio de entrada."""
    # Asegurarse de que el directorio de entrada exista
    if not os.path.exists(input_dir):
        print(f"Error: El directorio {input_dir} no existe.")
        return []

    # Listar todos los archivos WAV en data/raw/
    audio_files = [f for f in os.listdir(input_dir) if f.endswith(".wav")]
    if not audio_files:
        print(f"No se encontraron archivos WAV en {input_dir}.")
        return []

    print(f"Encontrados {len(audio_files)} archivos WAV para transcribir: {audio_files}")
    
    # Procesar cada archivo
    transcriptions = []
    for audio_file in audio_files:
        audio_path = os.path.join(input_dir, audio_file)
        transcription = transcribe_audio(audio_path, config, output_dir)
        if transcription:
            transcriptions.append(transcription)
    
    return transcriptions

if __name__ == "__main__":
    # Cargar configuración
    config = load_config("config/config.yaml")
    
    # Transcribir todos los audios en data/raw/
    transcriptions = transcribe_all_audios(config)
    
    if transcriptions:
        print("\n¡Proceso completo! Transcripciones generadas:", transcriptions)
    else:
        print("\nNo se generaron transcripciones.")