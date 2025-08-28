##raise NotImplementedError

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

## Primer Metodo: Usando Multiprocessing y ThreadPoolExecutor

def main(session, image_url, save_path, pokemon_name):
    """Función que maneja la descarga de UNA SOLA imagen."""
    try:
        response = session.get(image_url, timeout=10)
        if response.status_code == 200:
            with open(save_path, 'wb') as f:
                f.write(response.content)
            print(f"Descargado: {pokemon_name}.png")
        else:
            print(f"Fallo en {pokemon_name} (Código: {response.status_code})")
    except requests.exceptions.RequestException as e:
        print(f"Error de red para {pokemon_name}: {e}")

def main():
    """
    Función principal que organiza las tareas y las distribuye a un pool de hilos.
    """
    start_time = time.monotonic()  # <--- 2. GUARDAR EL TIEMPO DE INICIO

    print("Iniciando el proceso de descarga concurrente...")

    # ... (el resto del código de la función main no cambia) ...
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)

    csv_paths = glob.glob(os.path.join(CSV_FOLDER, '*.csv'))
    if not csv_paths:
        print(f"Error: No se encontraron archivos .csv en la carpeta '{CSV_FOLDER}'.")
        return

    pokemon_generator = read_pokemons(csv_paths)
    session = requests.Session()

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        print(f"Distribuyendo tareas a {MAX_WORKERS} hilos trabajadores...")
        for pokemon in pokemon_generator:
            try:
                pokemon_name = pokemon['Pokemon']
                type_name = pokemon['Type1']
                image_url = pokemon['Sprite']
                
                type_folder_path = os.path.join(OUTPUT_FOLDER, type_name)
                os.makedirs(type_folder_path, exist_ok=True)

                image_path = os.path.join(type_folder_path, f"{pokemon_name}.png")

                if not os.path.exists(image_path):
                    executor.submit(main, session, image_url, image_path, pokemon_name)
                else:
                    print(f"⏭️ Omitiendo {pokemon_name}.png, ya existe.")

            except KeyError as e:
                print(f"Error de clave en una fila: {e}. Revisa tus CSVs.")
    
    # 3. CALCULAR Y MOSTRAR LA DURACIÓN
    end_time = time.monotonic()
    duration = end_time - start_time
    print("\n" + "="*40)
    print(f"¡Proceso completado!")
    print(f"Duración total: {duration:.2f} segundos.")
    print("="*40)


if __name__ == "__main__":
    main()