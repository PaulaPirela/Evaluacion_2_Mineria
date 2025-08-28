import threading
import time
from concurrent.futures import ThreadPoolExecutor
import requests
import os
import glob
import csv
import typing as t
from utils import read_pokemons
import asyncio
import aiohttp  # La versión asíncrona de 'requests'
from utils import read_pokemons

# --- Configuración ---
CSV_FOLDER = "C:/Users/paula/Downloads/computer-vision-data-loader-main/computer-vision-data-loader-main/data"
OUTPUT_FOLDER = 'output'
MAX_WORKERS = 10 


# Segundo Metodo: Threading
def main():
    """
    Función principal para encontrar CSVs, procesar los datos
    y descargar las imágenes en la estructura de carpetas correcta.
    """
    start_time = time.monotonic()  # <--- 2. GUARDAR EL TIEMPO DE INICIO

    print("Iniciando el proceso de descarga de imágenes de Pokémon...")

    # 1. Crear la carpeta de salida principal si no existe
    # (El resto de tu código permanece igual)
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)
        print(f"Directorio principal '{OUTPUT_FOLDER}' creado.")

    # 2. Encontrar todos los archivos CSV
    csv_paths = glob.glob(os.path.join(CSV_FOLDER, '*.csv'))
    if not csv_paths:
        print(f"Error: No se encontraron archivos .csv en la carpeta '{CSV_FOLDER}'.")
        return

    # 3. Procesar cada Pokémon
    print(f"Procesando {len(csv_paths)} archivo(s) CSV...")
    pokemon_generator = read_pokemons(csv_paths)

    for pokemon in pokemon_generator:
        try:
            pokemon_name = pokemon['Pokemon']
            type_name = pokemon['Type1']
            image_url = pokemon['Sprite']

            # ... (Lógica de creación de carpetas y definición de rutas)
            type_folder_path = os.path.join(OUTPUT_FOLDER, type_name)
            if not os.path.exists(type_folder_path):
                os.makedirs(type_folder_path)
            
            image_path = os.path.join(type_folder_path, f"{pokemon_name}.png")

            # 6. Descargar la imagen solo si no existe
            if not os.path.exists(image_path):
                print(f"Descargando {pokemon_name}.png en '{type_folder_path}'...")
                response = requests.get(image_url, timeout=10)
                
                if response.status_code == 200:
                    with open(image_path, 'wb') as f:
                        f.write(response.content)
                else:
                    print(f"Fallo al descargar {pokemon_name} (Código: {response.status_code})")
            else:
                print(f"Omitiendo {pokemon_name}.png, ya existe.")

        except KeyError as e:
            print(f"Error de clave en una fila: {e}.")
        except requests.exceptions.RequestException as e:
            print(f"Error de red para {pokemon.get('Pokemon', 'un Pokémon')}: {e}")

    # --- 3. CALCULAR Y MOSTRAR LA DURACIÓN ---
    end_time = time.monotonic()
    duration = end_time - start_time

    print("\n" + "="*40)
    print("¡Proceso completado!")
    print(f"Duración total: {duration:.2f} segundos.")
    print("="*40)

# Ejecutar la función principal solo cuando el script se corre directamente
if __name__ == "__main__":
    main()




### Generacion de bytes 


import pathlib
import os

def get_image_bytes_from_folders(main_folder_path: str):
    """
    Busca recursivamente archivos .png en todas las subcarpetas de una carpeta principal
    y devuelve los bytes de cada imagen encontrada.

    Args:
        main_folder_path: La ruta a la carpeta principal (ej: 'output').

    Yields:
        Un diccionario con la ruta y los bytes de cada imagen PNG.
    """
    # Convierte la ruta de texto a un objeto Path para un mejor manejo
    main_path = pathlib.Path(main_folder_path)

    # Verifica si la carpeta principal existe
    if not main_path.is_dir():
        print(f"Error: La carpeta '{main_folder_path}' no existe o no es un directorio.")
        return

    # .rglob('*.png') busca recursivamente ('r') cualquier archivo que termine en '.png'
    print(f"Buscando imágenes .png en '{main_path.resolve()}'...\n")
    
    image_paths = list(main_path.rglob('*.png'))

    if not image_paths:
        print("No se encontraron imágenes .png en las subcarpetas.")
        return

    for image_path in image_paths:
        # .read_bytes() abre, lee el archivo en modo binario ('rb') y lo cierra.
        # Es la forma más directa de obtener los bytes de un archivo.
        image_bytes = image_path.read_bytes()
        yield {
            "path": str(image_path),
            "bytes": image_bytes
        }


if __name__ == "__main__":
    # Define el nombre de la carpeta madre.
    # El script asumirá que esta carpeta está en el mismo lugar que el archivo .py
    output_folder = "C:/Users/paula/Downloads/computer-vision-data-loader-main/computer-vision-data-loader-main/ouput"

    # Llama a la función generadora y procesa cada imagen encontrada
    image_generator = get_image_bytes_from_folders(output_folder)

    image_count = 0
    for image_data in image_generator:
        image_count += 1
        # Obtenemos la ruta y los bytes de la imagen actual
        path = image_data["path"]
        img_bytes = image_data["bytes"]
        
        # Imprimimos información como ejemplo
        print(f"Imagen encontrada: {path}")
        print(f"Tamaño en bytes: {len(img_bytes)}")
        print("-" * 20)

    if image_count > 0:
        print(f"\nProceso completado. Se leyeron {image_count} imágenes.")
