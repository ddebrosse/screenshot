import os
import datetime
from PIL import Image
from pixelmatch.contrib.PIL import pixelmatch
from docx import Document
from docx.shared import Inches

def comparar_carpetas(dir_base='base', dir_actual='actual', dir_diff='diff'):
    # Crear carpeta diff si no existe
    if not os.path.exists(dir_diff):
        os.makedirs(dir_diff)

    if not os.path.exists(dir_base) or not os.path.exists(dir_actual):
        print(f"❌ Error: Faltan carpetas. Asegúrate de que '{dir_base}' y '{dir_actual}' existen.")
        return

    # Listar solo imágenes PNG de la carpeta base
    imagenes = [f for f in os.listdir(dir_base) if f.endswith('.png')]

    if not imagenes:
        print(f"⚠️ No se encontraron imágenes PNG en la carpeta '{dir_base}'.")
        return

    print(f"Comenzando comparación de {len(imagenes)} imágenes...\n")

    for img_name in imagenes:
        ruta_base = os.path.join(dir_base, img_name)
        ruta_actual = os.path.join(dir_actual, img_name)
        ruta_diff = os.path.join(dir_diff, img_name)

        if not os.path.exists(ruta_actual):
            print(f"⚠️ Falta {img_name} en la carpeta '{dir_actual}'. Saltando...")
            continue

        try:
            # Abrir imágenes
            img_a = Image.open(ruta_base)
            img_b = Image.open(ruta_actual)

            # Validar que ambas imágenes tengan las mismas dimensiones
            if img_a.size != img_b.size:
                print(f"⚠️ {img_name} tiene diferentes tamaños. Redimensionando actual para forzar comparación...")
                img_b = img_b.resize(img_a.size)

            # Crear lienzo vacío para el diff
            img_diff = Image.new("RGBA", img_a.size)

            # pixelmatch devuelve el número de píxeles diferentes
            mismatch = pixelmatch(img_a, img_b, img_diff, includeAA=True)

            if mismatch > 0:
                print(f"❌ Diferencias en {img_name}: {mismatch} píxeles distintos.")
                img_diff.save(ruta_diff)
            else:
                print(f"✅ {img_name} es 100% idéntica.")

        except Exception as e:
            print(f"❌ Error al comparar {img_name}: {e}")

    print("\n¡Proceso de comparación terminado!\n")

def generar_reporte_evidencias(lista_sites, ruta_plantilla, carpeta_base="base", carpeta_actual="actual", carpeta_diff="diff", archivo_salida="Evidencias_Sites.docx"):
    print(f"Cargando plantilla desde: {ruta_plantilla}")
    
    try:
        doc = Document(ruta_plantilla)
    except Exception as e:
        print(f"❌ Error al abrir la plantilla 'plantilla.docx'. Asegúrate de que existe en la misma carpeta que el script: {e}")
        return
    
    # --- REEMPLAZO DE FECHA ---
    fecha_hoy = datetime.datetime.now().strftime("%d/%m/%Y")
    etiqueta = "{{FECHA}}"
    
    # Buscamos la etiqueta en todos los párrafos de la plantilla para poner la fecha actual
    for parrafo in doc.paragraphs:
        if etiqueta in parrafo.text:
            for run in parrafo.runs:
                if etiqueta in run.text:
                    run.text = run.text.replace(etiqueta, fecha_hoy)
    
    # Empezar en una página limpia después del texto estático de la plantilla
    doc.add_page_break()
    
    # Título para la sección generada dinámicamente
    doc.add_heading('Validaciones de los Sites', level=1)
    doc.add_paragraph('Se requerirán capturas de pantalla de cada Site, antes y después del despliegue en producción.')
    
    # Iterar sobre cada Site para añadir las imágenes
    for nombre_site, url_site in lista_sites.items():
        doc.add_heading(f'{nombre_site} ({url_site})', level=2)
        
        # Generar el nombre de la imagen basado en la convención de URLs
        nombre_archivo = url_site.replace("https://", "").replace("http://", "").replace("/", "_") + ".png"
        ruta_base = os.path.join(carpeta_base, nombre_archivo)
        ruta_actual = os.path.join(carpeta_actual, nombre_archivo)
        ruta_diff = os.path.join(carpeta_diff, nombre_archivo)
        
        # Bloque: ANTES
        doc.add_heading('ANTES', level=3)
        doc.add_paragraph('CAPTURA PANTALLA HOME')
        if os.path.exists(ruta_base):
            doc.add_picture(ruta_base, width=Inches(6.0))
        else:
            doc.add_paragraph('Imagen base no disponible.')
            
        # Bloque: DESPUÉS
        doc.add_heading('DESPUÉS', level=3)
        doc.add_paragraph('CAPTURA PANTALLA HOME')
        if os.path.exists(ruta_actual):
            doc.add_picture(ruta_actual, width=Inches(6.0))
        else:
            doc.add_paragraph('Imagen actual no disponible.')
            
        # Bloque: DIFERENCIAS
        doc.add_heading('DIFERENCIAS', level=3)
        doc.add_paragraph('CAPTURA PANTALLA DIFERENCIAS')
        if os.path.exists(ruta_diff):
            doc.add_picture(ruta_diff, width=Inches(6.0))
        else:
            doc.add_paragraph('No se encontraron diferencias (imágenes idénticas) o la captura no está disponible.')
            
        doc.add_page_break()
        
    doc.save(archivo_salida)
    print(f"✅ Reporte generado con éxito: {archivo_salida}")

if __name__ == "__main__":
    # Calcular la ruta de la carpeta donde se encuentra este script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 1. Leer el fichero urls.txt y montar el diccionario SITES
    ruta_urls = os.path.join(script_dir, "urls.txt")
    SITES = {}
    
    if os.path.exists(ruta_urls):
        with open(ruta_urls, 'r', encoding='utf-8') as f:
            for linea in f:
                linea = linea.strip()
                # Ignoramos líneas vacías
                if linea:
                    # Nos aseguramos de que tenga la coma para separar Título y URL
                    if ',' in linea:
                        titulo, url = linea.split(',', 1)
                        SITES[titulo.strip()] = url.strip()
                    else:
                        print(f"⚠️ Línea ignorada (le falta la coma): {linea}")
    else:
        print(f"❌ Error: No se encontró el fichero '{ruta_urls}'.")
        exit(1)

    if not SITES:
        print("⚠️ No hay URLs válidas para procesar en urls.txt.")
        exit(1)

    # 2. Ejecutar la comparación visual de imágenes
    comparar_carpetas()
    
    # 3. Preparar la generación del Word
    ruta_de_la_plantilla = os.path.join(script_dir, "plantilla.docx")
    
    fecha_archivo = datetime.datetime.now().strftime("%d-%m-%Y")
    nombre_archivo = f"Evidencias Sites correctos pase {fecha_archivo}.docx"
    ruta_salida = os.path.join(script_dir, nombre_archivo)
    
    generar_reporte_evidencias(
        lista_sites=SITES, 
        ruta_plantilla=ruta_de_la_plantilla, 
        archivo_salida=ruta_salida
    )