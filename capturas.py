import os
from playwright.sync_api import sync_playwright

def tomar_capturas(archivo_txt, carpeta_salida):
    if not os.path.exists(carpeta_salida):
        os.makedirs(carpeta_salida)

    try:
        with open(archivo_txt, 'r', encoding='utf-8') as f:
            urls = [linea.strip() for linea in f if linea.strip()]
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo '{archivo_txt}'")
        return

    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)
        contexto = navegador.new_context(viewport={'width': 1920, 'height': 1080})
        pagina = contexto.new_page()

        print(f"Se encontraron {len(urls)} URLs. Empezando capturas...\n")

        for url in urls:
            if not url.startswith('http'):
                url_completa = 'https://' + url
            else:
                url_completa = url

            nombre_archivo = url_completa.replace('https://', '').replace('http://', '').replace('/', '_').replace('?', '_') + '.png'
            ruta_guardado = os.path.join(carpeta_salida, nombre_archivo)

            try:
                print(f"Capturando: {url_completa} ...")
                pagina.goto(url_completa, timeout=30000)
                
                # Esperamos un poco para que el banner cargue
                pagina.wait_for_timeout(2000)
                
                banner_cerrado = False

                # --- OPCIÓN A: Buscar por la CLASE EXACTA que me has dado ---
                # En CSS, las clases se indican con un punto delante y sin espacios entre ellas
                selector_clase = "button.btn.btn--black.aceptar-cookies"
                boton_clase = pagina.locator(selector_clase)

                if boton_clase.count() > 0 and boton_clase.first.is_visible():
                    try:
                        boton_clase.first.click(timeout=2000)
                        print("  -> Banner aceptado (usando la clase exacta)")
                        pagina.wait_for_timeout(1500) # Esperar a que la animación desaparezca
                        banner_cerrado = True
                    except Exception as e:
                        pass
                
                # --- OPCIÓN B: Fallback (por si hay webs en la lista que no tienen esa clase) ---
                if not banner_cerrado:
                    textos_cookies = ["Aceptar", "Aceptar todo", "Aceptar cookies", "Accept"]
                    for texto in textos_cookies:
                        try:
                            boton_texto = pagina.get_by_text(texto, exact=True)
                            if boton_texto.count() > 0 and boton_texto.first.is_visible():
                                boton_texto.first.click(timeout=2000)
                                print(f"  -> Banner aceptado (por texto: '{texto}')")
                                pagina.wait_for_timeout(1500)
                                break
                        except Exception:
                            continue
                
                # Tomamos la captura
                pagina.screenshot(path=ruta_guardado, full_page=True)
                print(f"✅ Guardado en: {ruta_guardado}")
                
            except Exception as e:
                print(f"❌ Error al capturar {url_completa}: {e}")

        navegador.close()
        print("\n¡Proceso terminado!")

if __name__ == "__main__":
    ARCHIVO_URLS = 'urls.txt'
    CARPETA_DESTINO = 'screenshots'
    
    tomar_capturas(ARCHIVO_URLS, CARPETA_DESTINO)