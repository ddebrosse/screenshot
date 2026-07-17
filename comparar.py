import os
from PIL import Image
from pixelmatch.contrib.PIL import pixelmatch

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
                print(f"⚠️ {img_name} tiene diferentes tamaños (Base: {img_a.size}, Actual: {img_b.size}). Redimensionando actual para forzar comparación...")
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

    print("\n¡Proceso de comparación terminado!")

if __name__ == "__main__":
    comparar_carpetas()
