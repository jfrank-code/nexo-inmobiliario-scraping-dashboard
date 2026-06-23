# 📈 Arquitectura Serverless de Inteligencia Inmobiliaria (Lima, Perú)

Este proyecto despliega un pipeline automatizado de extracción, transformación y carga de datos (**ETL**) utilizando una arquitectura en la nube sin servidor (**Serverless**) para el análisis del mercado inmobiliario en Lima.

> 🔒 **ACCESO DIRECTO AL DASHBOARD (Power BI Service):**
> Si eres parte del equipo de asesores o cuentas con las credenciales institucionales de Microsoft 365 asignadas, puedes acceder al panel interactivo y seguro desde aquí:
> 👉 **[Haga clic aquí para abrir el Dashboard en Vivo](https://app.powerbi.com/groups/me/reports/ec00bc17-50ce-40c9-82cf-0f9eb84ff81a?ctid=e2100d2f-44b7-452c-a1a5-3de7709b63c2&pbi_source=linkShare)**

---

## 🏗️ Arquitectura del Sistema y Flujo de Datos

El flujo de ingeniería de datos se divide en tres capas principales:

1. **Extracción y Automatización (Azure Functions & Python):**
   * Una función serverless programada mediante un activador de tiempo (*Timer Trigger*) despierta el script de Python periódicamente.
   * El script realiza peticiones HTTP optimizadas y aplica técnicas de **Web Scraping** (usando `Requests` y `BeautifulSoup4`) para extraer la data cruda directamente del portal Nexo Inmobiliario.

2. **Procesamiento y Almacenamiento (Azure SQL / Cloud DB):**
   * Los datos crudos (precios, áreas, habitaciones, distritos) son limpiados y formateados en tiempo real.
   * Se calculan métricas críticas como el precio por metro cuadrado ($Precio/m^2$) y se parsean las coordenadas geográficas exactas (Latitud y Longitud) de cada proyecto.
   * La información estructurada se inserta de manera incremental en una base de datos **Azure SQL / Aiven Cloud**, asegurando la persistencia y la integridad de los datos.

3. **Capa de Negocio y Visualización (Power BI Service):**
   * El motor de **Power BI** se conecta de manera segura a la base de datos en la nube para actualizar el modelo de datos.
   * Se implementa un modelo estrella con medidas analíticas avanzadas en **DAX** para segmentar el comportamiento del mercado por distritos de Lima.

---

## 📊 Detalles del Reporte de Inteligencia Comercial

El reporte interactivo ha sido protegido bajo estrictos estándares de seguridad corporativa. Está diseñado específicamente para la asesoría comercial de clientes e inversionistas, permitiendo filtrar en tiempo real:
* Precios de entrada mínimos y máximos.
* Áreas promedio y costo por $m^2$ según la zona.
* Ubicación real geolocalizada mediante mapas de calor interactivos.

---

## 🛠️ Tecnologías y Herramientas Utilizadas

* **Lenguaje Principal:** Python (Nivel Intermedio) para la lógica de extracción y limpieza.
* **Web Scraping:** `BeautifulSoup4` y `Requests` para el parseo de la estructura HTML/JSON.
* **Cloud Computing:** **Azure Functions** para el orquestamiento serverless y tareas automatizadas.
* **Bases de Datos:** **Azure SQL** / Cloud Database para el almacenamiento seguro y relacional de los datos estructurados.
* **Business Intelligence:** **Power BI** (Power Query, Modelado Estrella, DAX) para el desarrollo del Dashboard analítico corporativo.
* **Control de Versiones:** Git y GitHub para el despliegue ordenado del entorno.
