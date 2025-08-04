import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import requests
import json
from src.utils import load_config, ensure_dir

def get_jwt_token(config):
    """Obtiene el token JWT desde la API."""
    auth_headers = {"ApiToken": config["api_token"], "Content-Type": "application/json"}
    auth_data = {"user": config["user"], "password": config["password"]}
    
    print("Obteniendo token JWT...")
    try:
        response = requests.post(
            f"{config['host']}/OCMAPI/Authorization",
            headers=auth_headers,
            data=json.dumps(auth_data)
        )
        response.raise_for_status()
        token = response.json().get("data", {}).get("token")
        if not token:
            raise ValueError("No se encontró el token.")
        print(f"Token JWT obtenido: {token}")
        return token
    except requests.exceptions.RequestException as e:
        print(f"Error al obtener el token: {e}")
        raise

def get_idcalls(config):
    """Consulta los idcall desde MySQL."""
    import pymysql
    from pymysql.err import OperationalError, ProgrammingError
    
    print(f"Conectando a MySQL y consultando idcall para el {config['fecha']}...")
    try:
        connection = pymysql.connect(
            host=config["mysql_host"],
            user=config["mysql_user"],
            password=config["mysql_password"],
            database=config["mysql_database"],
            port=config["mysql_port"],
            connect_timeout=10
        )
        print("¡Conexión exitosa a MySQL con pymysql!")
        
        with connection.cursor() as cursor:
            query = """
            SELECT idlog_calls 
            FROM ocm_log_calls 
            WHERE typecall = 'Transfer' and typeskill = 'SKILL' 
            and fecha >= %s
            limit 20
            """
            cursor.execute(query, (config["fecha"],))
            idcalls = [row[0] for row in cursor.fetchall()]
            print(f"Se encontraron {len(idcalls)} idcall para el {config['fecha']} o posterior: {idcalls}")
            return idcalls
    except (OperationalError, ProgrammingError) as e:
        print(f"Error en MySQL: {e}")
        raise
    finally:
        if 'connection' in locals() and connection.open:
            connection.close()
            print("Conexión a MySQL cerrada.")

def download_audio(idcall, token, config, output_dir="data/raw"):
    """Descarga el audio para un idcall específico."""
    audio_headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    ensure_dir(output_dir)
    
    print(f"Procesando idcall: {idcall}")
    recording_data = {"idcall": str(idcall)}
    try:
        # Obtener token de grabación
        recording_response = requests.post(
            f"{config['host']}/OCMAPI/V2/GetRecording",
            headers=audio_headers,
            data=json.dumps(recording_data)
        )
        recording_response.raise_for_status()
        recordings = recording_response.json()

        if recordings and isinstance(recordings, list) and len(recordings) > 0:
            audiotoken = recordings[0]["token"]
            print(f"Grabación encontrada: idcall={idcall}, audiotoken={audiotoken}")

            # Descargar audio
            audio_data = {"idcall": str(idcall), "audiotoken": str(audiotoken)}
            audio_response = requests.post(
                f"{config['host']}/OCMAPI/V2/GetAudio",
                headers=audio_headers,
                data=json.dumps(audio_data)
            )
            audio_response.raise_for_status()

            content_type = audio_response.headers.get("Content-Type", "Desconocido")
            print(f"Tipo de contenido: {content_type}")

            if "audio/wav" in content_type.lower() or "audio/wave" in content_type.lower():
                filename = os.path.join(output_dir, f"{idcall}.wav")
                with open(filename, "wb") as archivo:
                    archivo.write(audio_response.content)
                print(f"Grabación guardada como '{filename}'.")
                return filename
            else:
                print(f"Error: No se devolvió WAV para idcall {idcall}. Respuesta: {audio_response.text}")
        else:
            print(f"No se encontraron grabaciones para idcall {idcall}.")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Error al procesar idcall {idcall}: {e}")
        return None

def download_calls(config, output_dir="data/raw"):
    """Orquesta la descarga de todas las llamadas."""
    token = get_jwt_token(config)
    idcalls = get_idcalls(config)
    downloaded_files = []
    
    for idcall in idcalls:
        file_path = download_audio(idcall, token, config, output_dir)
        if file_path:
            downloaded_files.append(file_path)
    
    print("\n¡Proceso completo!")
    return downloaded_files

if __name__ == "__main__":
    config = load_config("config/config.yaml")
    download_calls(config)