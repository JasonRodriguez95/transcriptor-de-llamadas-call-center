import os
import yaml

def ensure_dir(directory):
    """Crea un directorio si no existe."""
    if not os.path.exists(directory):
        os.makedirs(directory)
        print(f"Carpeta '{directory}' creada.")

def load_config(config_path):
    """Carga la configuración desde un archivo YAML."""
    with open(config_path, "r") as f:
        return yaml.safe_load(f)