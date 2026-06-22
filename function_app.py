import logging
import azure.functions as func
import os
import requests
import time
import pandas as pd
from sqlalchemy import create_engine

# 1. Inicializar la aplicación de Azure Functions
app = func.FunctionApp()

# 2. Configuración del temporizador: Se ejecuta todos los días a las 5:00 AM UTC
@app.timer_trigger(schedule="0 0 5 * * *", arg_name="myTimer", run_on_startup=False, use_monitor=False) 
def NexoDailyScraper(myTimer: func.TimerRequest) -> None:
    
    if myTimer.past_due:
        logging.info('La función se retrasó un poco, pero arrancando ahora mismo...')

    logging.info('🚀 Iniciando extracción híbrida en Azure (Paginación + URLs Blindadas Antirecorte)...')
    
    BASE_URL = "https://nexoinmobiliario.pe/home/search/getProjectsPagination"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "X-Requested-With": "XMLHttpRequest",
        "Referer": "https://nexoinmobiliario.pe/busqueda/departamentos/lima"
    }

    todos = []
    page = 1
    per_page = 50

    fases_mapeo = {
        "1": "En planos",
        "2": "En construcción",
        "3": "Entrega inmediata"
    }

    try:
        # Bucle de paginación integrado para capturar los 683 registros reales
        while True:
            payload = {
                "page": page,
                "per_page": per_page,
                "filters[feria_nexo_filtrado]": "false",
                "filters[property_type_id]": "1",
                "filters[ids_ubigeo][]": "15",  # Código de Lima
                "filters[principal_order_general]": "0"
            }

            r = requests.post(BASE_URL, data=payload, headers=headers)

            if r.status_code != 200:
                logging.error(f"❌ Error en la página {page} (Código: {r.status_code})")
                break

            data = r.json()
            projects = data.get("projects", [])

            # Freno automático al vaciar o pasar el límite en la página 15
            if len(projects) == 0 or page > 40:
                logging.info(f"🏁 ¡Extracción finalizada con éxito en la página {page}!")
                break

            logging.info(f"📦 Página {page}: Procesando {len(projects)} proyectos...")

            for p in projects:
                id_fase = str(p.get("project_phase", ""))
                estado_texto = fases_mapeo.get(id_fase, "En planos") 

                # 🎯 ESTRATEGIA ANTI-CORTE DE URLS VERIFICADA
                full_slug = p.get("full_slug") or ""
                
                if "..." in full_slug or not full_slug:
                    distrito_seo = p.get("ubicacion_seo") or p.get("distrito") or ""
                    distrito_url = str(distrito_seo).lower().strip().replace(" ", "-")
                    slug_proyecto = str(p.get("slug", "")).strip()
                    
                    if distrito_url and slug_proyecto:
                        url_real = f"https://nexoinmobiliario.pe/departamentos/{distrito_url}/{slug_proyecto}"
                    else:
                        url_real = "No disponible"
                else:
                    full_slug = full_slug.lstrip('/')
                    url_real = f"https://nexoinmobiliario.pe/{full_slug}"

                fila = {
                    "Proyecto": p.get("name"),
                    "Estado": estado_texto,
                    "Distrito": p.get("distrito"),
                    "Direccion": p.get("direccion"),
                    "Precio_Min": p.get("min_price"),
                    "Area_Min": p.get("area_min"),
                    "Area_Max": p.get("area_max"),
                    "Dorm_Min": p.get("room_min"),
                    "Dorm_Max": p.get("room_max"),
                    "Baños_Min": p.get("bathroom_min"),
                    "Baños_Max": p.get("bathroom_max"),
                    "Inmobiliaria": p.get("builder_name"),
                    "URL": url_real,
                    "Latitud": p.get("coord_lat"),
                    "Longitud": p.get("long")
                }
                todos.append(fila)

            page += 1
            time.sleep(0.4) # Un delay prudente para evitar bloqueos en la nube

        # Construcción del DataFrame final con toda la data consolidada
        df = pd.DataFrame(todos)
        logging.info(f"📈 Filas consolidadas y listas para cargar a SQL: {df.shape[0]} registros.")

        # Configuración segura con las variables de entorno de Azure
        PASSWORD = os.environ.get("AZURE_SQL_PASSWORD") 
        HOST = os.environ.get("AZURE_SQL_HOST")          
        DB_NAME = os.environ.get("AZURE_SQL_DB")         
        USER = os.environ.get("AZURE_SQL_USER")          

        if not all([PASSWORD, HOST, DB_NAME, USER]):
            logging.error("Error crítico: Faltan variables de configuración en la nube de Azure.")
            return

        # Conexión nativa MSSQL vía pymssql
        DATABASE_URL = f"mssql+pymssql://{USER}:{PASSWORD}@{HOST}/{DB_NAME}"

        logging.info("Conectando con Azure SQL Database...")
        engine = create_engine(DATABASE_URL)
        
        logging.info("Sincronizando tabla 'propiedades_nexo' (Reemplazo total)...")
        df.to_sql('propiedades_nexo', engine, if_exists='replace', index=False)
        
        logging.info(f"¡Éxito absoluto! Se cargaron los {len(df)} proyectos con URLs y Coordenadas perfectas.")

    except Exception as e:
        logging.error(f"Ocurrió un error en la ejecución automatizada: {str(e)}")