import requests
import urllib.parse

# --- Constantes Globales ---
ROUTE_URL = "https://graphhopper.com/api/1/route?"
KEY = "2dea434d-7071-4609-912d-0e13dd552e99"  

# Diccionario para traducir al inglés
TRADUCCION_VEHICULO = {
    "auto": "car",
    "bici": "bike",
    "pie": "foot"
}

# Diccionario para traducir el resultado en español
DISPLAY_VEHICULO = {
    "car": "auto",
    "bike": "bici",
    "foot": "pie"
}

# --- Funciones de la Aplicación ---

def geocoding(location, key):
    """
    Obtiene los datos de geocodificación para una ubicación.
    Maneja la validación de entrada vacía y los errores de API.
    Solicita los resultados en español ('locale=es').
    """
    while location == "":
        location = input("La ubicación no puede estar vacía. Inténtalo de nuevo: ")

    geocode_url = "https://graphhopper.com/api/1/geocode?"
    # Se añade locale="es" para que los nombres (si es posible) vengan en español
    url_params = {"q": location, "limit": "1", "key": key, "locale": "es"}
    url = geocode_url + urllib.parse.urlencode(url_params)

    try:
        replydata = requests.get(url)
        json_data = replydata.json()
        json_status = replydata.status_code

        if json_status == 200 and len(json_data.get("hits", [])) != 0:
            hit = json_data["hits"][0]
            lat = hit["point"]["lat"]
            lng = hit["point"]["lng"]
            name = hit.get("name", "")
            value = hit.get("osm_value", "")
            country = hit.get("country", "")
            state = hit.get("state", "")

            if state and country:
                new_loc = f"{name}, {state}, {country}"
            elif country:
                new_loc = f"{name}, {country}"
            else:
                new_loc = name
            
            # Se traduce "Type" a "Tipo"
            print(f"Geocoding API URL for {new_loc} (Tipo: {value}):\n{url}")
            return json_status, lat, lng, new_loc
        
        else:
            lat = "null"
            lng = "null"
            new_loc = location
            if json_status != 200:
                error_msg = json_data.get("message", "Error desconocido")
                print(f"Geocode API status: {json_status}\nMensaje de error: {error_msg}")
            elif len(json_data.get("hits", [])) == 0:
                print(f"No se encontraron resultados para '{location}'.")
            
            return json_status, lat, lng, new_loc

    except requests.exceptions.RequestException as e:
        print(f"Error de conexión: {e}")
        return None, "null", "null", location

def get_vehicle_profile():
    """
    Muestra el menú de vehículos en español y obtiene una selección válida.
    Devuelve el vehículo en INGLÉS para la API o 'None' si el usuario quiere salir.
    """
    print("\n" + "+" * 45)
    print("Perfiles de vehículo disponibles:")
    # Muestra las claves en español del diccionario
    print(", ".join(TRADUCCION_VEHICULO.keys()))
    print("+" * 45)
    
    # Se añade la opción "salir"
    entrada_usuario = input("Ingresa un perfil de vehículo (o 's'/'salir' para salir): ").lower()

    # Se añade "salir" a las opciones de salida
    if entrada_usuario in ["quit", "q", "s", "salir"]:
        return None  # Señal para salir

    # Traduce la entrada en español al inglés usando el diccionario
    if entrada_usuario in TRADUCCION_VEHICULO:
        return TRADUCCION_VEHICULO[entrada_usuario] # Devuelve "car", "bike", o "foot"
    
    print("No se ingresó un perfil válido. Usando 'auto' (car) por defecto.")
    return "car" # Valor por defecto en inglés

def get_route(orig_data, dest_data, vehicle, key):
    """
    Llama a la API de Routing de Graphhopper con los datos de origen y destino.
    Solicita la narrativa en español ('locale=es').
    """
    status_orig, lat_orig, lng_orig, name_orig = orig_data
    status_dest, lat_dest, lng_dest, name_dest = dest_data

    if status_orig != 200 or status_dest != 200:
        print("Error: Geocoding fallido para origen o destino. No se puede rutear.")
        return None, None

    op = f"&point={lat_orig}%2C{lng_orig}"
    dp = f"&point={lat_dest}%2C{lng_dest}"
    # Se añade locale="es" para que la narrativa (instrucciones) venga en español
    url_params = {"key": key, "vehicle": vehicle, "locale": "es"}
    
    paths_url = ROUTE_URL + urllib.parse.urlencode(url_params) + op + dp
    
    print("=" * 53)
    print(f"Routing API URL:\n{paths_url}")
    
    try:
        paths_reply = requests.get(paths_url)
        paths_status = paths_reply.status_code
        paths_data = paths_reply.json()
        return paths_status, paths_data
    except requests.exceptions.RequestException as e:
        print(f"Error de conexión en la API de rutas: {e}")
        return None, None

def display_route_summary(paths_data, origin_name, dest_name, vehicle):
    """
    Toma los datos de una ruta exitosa y los imprime en español.
    Formatea los números a 2 decimales.
    """
    try:
        path_details = paths_data["paths"][0]
        distance_m = path_details["distance"]
        time_ms = path_details["time"]

        miles = distance_m / 1000 / 1.61
        km = distance_m / 1000
        
        total_seconds = int(time_ms / 1000)
        hr = total_seconds // 3600
        min = (total_seconds % 3600) // 60
        sec = total_seconds % 60

        # Traduce el vehículo (inglés) de nuevo a español para mostrarlo
        vehiculo_display = DISPLAY_VEHICULO.get(vehicle, vehicle)

        print("=" * 53)
        print(f"Instrucciones desde {origin_name} hasta {dest_name} en {vehiculo_display}")
        print("=" * 53)
        # Se cambia el formato a 2 decimales (.2f)
        print(f"Distancia Recorrida: {miles:.2f} millas / {km:.2f} km")
        print(f"Duración del Viaje: {hr:02d}:{min:02d}:{sec:02d}")
        print("=" * 53)

        for instruction in path_details["instructions"]:
            path = instruction["text"]
            distance = instruction["distance"]
            # Se cambia el formato a 2 decimales (.2f)
            print(f"{path} ({(distance/1000):.2f} km / {(distance/1000/1.61):.2f} miles)")
        
        print("=" * 53)

    except (KeyError, IndexError, TypeError) as e:
        print(f"Error al parsear la respuesta de la ruta: {e}")
        print("Datos JSON recibidos:", paths_data)

def display_route_error(paths_data):
    """
    Imprime el mensaje de error de una llamada de API de ruta fallida.
    """
    error_msg = paths_data.get("message", "Error de ruta desconocido")
    print(f"Mensaje de error: {error_msg}")
    print("*" * 53)

def main():
    """
    Bucle principal de la aplicación.
    Acepta 's' o 'salir'.
    """
    while True:
        vehicle = get_vehicle_profile()
        if vehicle is None:
            print("Saliendo del programa.")
            break  # Salir del bucle principal

        # Se actualizan las opciones de salida
        locl_input = input("Ubicación de Inicio (o 's'/'salir' para salir): ")
        if locl_input.lower() in ["quit", "q", "s", "salir"]:
            print("Saliendo del programa.")
            break
        orig = geocoding(locl_input, KEY)
        if orig[0] is None or orig[0] != 200:
            print("No se pudo obtener la ubicación de origen.")
            continue # Vuelve al inicio del bucle

        # Se actualizan las opciones de salida
        loc2_input = input("Destino (o 's'/'salir' para salir): ")
        if loc2_input.lower() in ["quit", "q", "s", "salir"]:
            print("Saliendo del programa.")
            break
        dest = geocoding(loc2_input, KEY)
        if dest[0] is None or dest[0] != 200:
            print("No se pudo obtener la ubicación de destino.")
            continue # Vuelve al inicio del bucle

        # Solo intentar rutear si ambas geocodificaciones fueron exitosas
        if orig[0] == 200 and dest[0] == 200:
            paths_status, paths_data = get_route(orig, dest, vehicle, KEY)
            
            if paths_status == 200:
                display_route_summary(paths_data, orig[3], dest[3], vehicle)
            elif paths_status is not None:
                display_route_error(paths_data)
            # Si paths_status es None, get_route() ya imprimió un error de conexión


# --- Punto de Entrada Principal ---
if __name__ == "__main__":
    main()