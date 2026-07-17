import os
import sys
from playwright.sync_api import sync_playwright
from docx import Document
from docx.shared import Inches

def tomar_capturas(archivo_txt, carpeta_salida):
    # Crear la carpeta de salida si no existe
    if not os.path.exists(carpeta_salida):
        os.makedirs(carpeta_salida)

    # Leer el archivo de URLs
    try:
        with open(archivo_txt, 'r', encoding='utf-8') as f:
            urls = [linea.strip() for linea in f if linea.strip()]
    except FileNotFoundError:
        print(f"❌ Error: No se encontró el archivo '{archivo_txt}'")
        return

    # Inicializar el documento de Word
    doc = Document()
    doc.add_heading(f'Reporte de Capturas - Entorno: {carpeta_salida.upper()}', 0)

    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)
        contexto = navegador.new_context(viewport={'width': 1920, 'height': 1080})
        pagina = contexto.new_page()

        print(f"Buscando en {len(urls)} URLs. Guardando en carpeta: '{carpeta_salida}'...\n")

        for i, url in enumerate(urls):
            url_completa = url if url.startswith('http') else 'https://' + url
            nombre_img = url_completa.replace('https://', '').replace('http://', '').replace('/', '_').replace('?', '_') + '.png'
            ruta_guardado = os.path.join(carpeta_salida, nombre_img)

            try:
                print(f"Capturando: {url_completa} ...")
                pagina.goto(url_completa, timeout=30000)
                pagina.wait_for_timeout(2000) # Espera para carga de banners

                # --- ACEPTAR COOKIES ---
                banner_cerrado = False
                selector_clase = "button.btn.btn--black.aceptar-cookies"
                boton_clase = pagina.locator(selector_clase)

                if boton_clase.count() > 0 and boton_clase.first.is_visible():
                    try:
                        boton_clase.first.click(timeout=2000)
                        print("  -> Banner de cookies aceptado (por clase)")
                        pagina.wait_for_timeout(1500)
                        banner_cerrado = True
                    except Exception:
                        pass

                if not banner_cerrado:
                    for texto in ["Aceptar", "Aceptar todo", "Aceptar cookies", "Accept"]:
                        try:
                            boton_texto = pagina.get_by_text(texto, exact=True)
                            if boton_texto.count() > 0 and boton_texto.first.is_visible():
                                boton_texto.first.click(timeout=2000)
                                print(f"  -> Banner de cookies aceptado (por texto: '{texto}')")
                                pagina.wait_for_timeout(1500)
                                break
                        except Exception:
                            continue

                # --- TOMAR CAPTURA ---
                pagina.screenshot(path=ruta_guardado, full_page=True)
                print(f"✅ Guardado en: {ruta_guardado}")

                # --- AÑADIR AL WORD ---
                doc.add_heading(url_completa, level=1)
                doc.add_picture(ruta_guardado, width=Inches(6))
                if i < len(urls) - 1:
                    doc.add_page_break()

            except Exception as e:
                print(f"❌ Error al capturar {url_completa}: {e}")
                doc.add_heading(url_completa, level=1)
                doc.add_paragraph(f"Error al capturar: {str(e)}")
                if i < len(urls) - 1:
                    doc.add_page_break()

        navegador.close()

        archivo_word = os.path.join(carpeta_salida, 'Reporte.docx')
        doc.save(archivo_word)
        print(f"\n¡Proceso terminado! Word guardado en: {archivo_word}")

if __name__ == "__main__":
    # Si le pasamos un argumento (ej: python capturas.py base), usa ese nombre de carpeta.
    # Si no, usa 'screenshots' por defecto.
    CARPETA_DESTINO = sys.argv[1] if len(sys.argv) > 1 else 'screenshots'
    ARCHIVO_URLS = 'urls.txt'

    tomar_capturas(ARCHIVO_URLS, CARPETA_DESTINO)
