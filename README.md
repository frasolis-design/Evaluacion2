# Evaluacion2 - Software de Geolocalización 🌎

Este es un proyecto para la asignatura de Telepresencia. Es un script de Python que utiliza la API de Graphhopper para calcular rutas entre dos ubicaciones.

## Descripción

El script solicita al usuario un perfil de vehículo (auto, bici, pie), una ubicación de inicio y un destino. Luego, contacta a la API de Graphhopper para obtener las coordenadas (Geocoding) y la ruta (Routing), mostrando en pantalla la distancia, duración y las instrucciones paso a paso del viaje en español.

## Instrucciones de Ejecución

### 1. Prerrequisitos

* Tener Python 3 instalado.
* Tener la biblioteca `requests` de Python. Si no la tienes, instálala:
    ```bash
    pip install requests
    ```

### 2. Configuración (API Key)

Antes de ejecutar, debes editar el archivo `TELEPRESENCIA.py` y reemplazar la clave API.

1.  Obtén una clave API gratuita desde [Graphhopper.com](https://www.graphhopper.com/).
2.  Abre el archivo `TELEPRESENCIA.py` y busca esta línea:
    ```python
    KEY = "tu_clave_aqui" 
    ```
3.  Reemplaza `"tu_clave_aqui"` con tu clave API real.

### 3. Ejecución

Una vez configurada la clave, puedes ejecutar el script desde tu terminal:

```bash
python3 TELEPRESENCIA.py
