# Speech Analytics

Speech Analytics es un proyecto diseñado para automatizar el análisis de calidad de llamadas de un call center. Descarga grabaciones de audio, las transcribe usando la API de Deepgram, y analiza las transcripciones con el modelo `gpt-4o-mini` de OpenAI para evaluar el cumplimiento de políticas (Habeas Data, Ley 2300) y el desempeño comercial de los asesores.

## Descripción

El flujo del proyecto consta de tres etapas principales:
1. **Descarga**: Obtiene grabaciones de audio desde una API de call center y las guarda en `data/raw/`.
2. **Transcripción**: Convierte los audios a texto usando Deepgram y guarda las transcripciones en `data/transcribed/`.
3. **Análisis**: Evalúa las transcripciones con `gpt-4o-mini` para generar reportes detallados en `data/results/`.

El proyecto está estructurado de forma modular en Python, con un pipeline que orquesta todo el proceso.

## Requisitos previos

- **Python**: Versión 3.10 o superior.
- **Conda**: Para gestionar el entorno virtual (recomendado).
- **Claves API**:
  - Deepgram API Key (para transcripción).
  - OpenAI API Key (para análisis con `gpt-4o-mini`).
- Acceso a la API del call center y una base de datos MySQL (configurables en `config.yaml`).

## Instalación

1. **Clonar el repositorio** (si está en Git):
   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd Speech-Analytics