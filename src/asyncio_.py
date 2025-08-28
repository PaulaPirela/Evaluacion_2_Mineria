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


# Tercer metodo: asyncio

# --- Lógica Asíncrona Principal ---

async def _download_image(session, image_url, save_path, pokemon_name):
    """
    Corutina que maneja la descarga de UNA SOLA imagen de forma asíncrona.
    """
    try:
        async with session.get(image_url, timeout=10) as response:
            if response.status == 200:
                image_data = await response.read()
                with open(save_path, 'wb') as f:
                    f.write(image_data)
                print(f"Descargado: {os.path.basename(save_path)}")
            else:
                print(f"Fallo en {pokemon_name} (Código: {response.status})")
    except Exception as e:
        print(f"Error de red para {pokemon_name}: {e}")


def main(output_folder, csv_folder):
    """
    Punto de entrada síncrono que configura y ejecuta el proceso de descarga.
    Esta función envuelve y ejecuta la lógica principal de asyncio.
    """
    
    async def _run_downloads():
        """
        Corutina principal que organiza y ejecuta todas las tareas de descarga.
        """
        start_time = time.monotonic()
        print("Iniciando el proceso de descarga con asyncio...")

        if not os.path.exists(output_folder):
            os.makedirs(output_folder)

        csv_paths = glob.glob(os.path.join(csv_folder, '*.csv'))
        if not csv_paths:
            print(f"Error: No se encontraron archivos .csv en la carpeta '{csv_folder}'.")

        pokemon_generator = read_pokemons(csv_paths)
        tasks = []

        async with aiohttp.ClientSession() as session:
            for pokemon in pokemon_generator:
                try:
                    pokemon_name = pokemon['Pokemon']
                    type_name = pokemon['Type1']
                    image_url = pokemon['Sprite']

                    type_folder_path = os.path.join(output_folder, type_name)
                    os.makedirs(type_folder_path, exist_ok=True)

                    image_path = os.path.join(type_folder_path, f"{pokemon_name}.png")

                    if not os.path.exists(image_path):
                        task = asyncio.create_task(
                            _download_image(session, image_url, image_path, pokemon_name)
                        )
                        tasks.append(task)
                    else:
                        print(f"Omitiendo {pokemon_name}.png, ya existe.")

                except KeyError as e:
                    print(f"Error de clave en una fila: {e}.")

            if tasks:
                print(f"Ejecutando {len(tasks)} tareas de descarga concurrentemente...")
                await asyncio.gather(*tasks)
            else:
                print("No hay nuevas imágenes para descargar.")

        duration = time.monotonic() - start_time
        print("\n" + "="*40)
        print("¡Proceso completado!")
        print(f"Duración total: {duration:.2f} segundos.")
        print("="*40)

    # Ejecuta la corutina principal desde la función síncrona 'main'.
    asyncio.run(_run_downloads())

#### 

# async def main(session, image_url, save_path, pokemon_name):
#     """
#     Corutina que maneja la descarga de UNA SOLA imagen de forma asíncrona.
#     """
#     try:
#         # 'async with' no bloquea el programa; le cede el control mientras espera la respuesta.
#         async with session.get(image_url, timeout=10) as response:
#             if response.status == 200:
#                 # 'await' espera a que el contenido se lea completamente.
#                 image_data = await response.read()
#                 with open(save_path, 'wb') as f:
#                     f.write(image_data)
#                 print(f"Descargado: {pokemon_name}.png")
#             else:
#                 print(f"Fallo en {pokemon_name} (Código: {response.status})")
#     except Exception as e:
#         print(f"Error de red para {pokemon_name}: {e}")

# async def main():
#     """
#     Corutina principal que organiza y ejecuta todas las tareas de descarga.
#     """
#     start_time = time.monotonic()
#     print("Iniciando el proceso de descarga con asyncio...")

#     if not os.path.exists(OUTPUT_FOLDER):
#         os.makedirs(OUTPUT_FOLDER)

#     csv_paths = glob.glob(os.path.join(CSV_FOLDER, '*.csv'))
#     if not csv_paths:
#         print(f"Error: No se encontraron archivos .csv en la carpeta '{CSV_FOLDER}'.")
#         return

#     pokemon_generator = read_pokemons(csv_paths)
#     tasks = []

#     # Creamos una única sesión de aiohttp para reutilizar conexiones.
#     async with aiohttp.ClientSession() as session:
#         for pokemon in pokemon_generator:
#             try:
#                 pokemon_name = pokemon['Pokemon']
#                 type_name = pokemon['Type1']
#                 image_url = pokemon['Sprite']

#                 type_folder_path = os.path.join(OUTPUT_FOLDER, type_name)
#                 os.makedirs(type_folder_path, exist_ok=True)

#                 image_path = os.path.join(type_folder_path, f"{pokemon_name}.png")

#                 if not os.path.exists(image_path):
#                     # Creamos una 'tarea' para cada descarga y la añadimos a la lista.
#                     # Esto no inicia la descarga todavía, solo la prepara.
#                     task = asyncio.create_task(main(session, image_url, image_path, pokemon_name))
#                     tasks.append(task)
#                 else:
#                     print(f"Omitiendo {pokemon_name}.png, ya existe.")

#             except KeyError as e:
#                 print(f"Error de clave en una fila: {e}.")

#         # asyncio.gather() ejecuta todas las tareas de la lista concurrentemente.
#         print(f"Ejecutando {len(tasks)} tareas de descarga concurrentemente...")
#         await asyncio.gather(*tasks)

#     end_time = time.monotonic()
#     duration = end_time - start_time
#     print("\n" + "="*40)
#     print("¡Proceso completado!")
#     print(f"Duración total: {duration:.2f} segundos.")
#     print("="*40)

# # Punto de entrada para ejecutar el código asyncio
# if __name__ == "__main__":
#     asyncio.run(main())
