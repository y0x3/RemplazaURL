from bs4 import BeautifulSoup
import re
import os

def extraer_nombre_pdf(href):
    """Extrae el nombre del archivo PDF de un href"""
    match = re.search(r'([^/]+\.pdf)$', href, re.IGNORECASE)
    if match:
        return match.group(1)
    return None

def normalizar_nombre_pdf(nombre):
    """Normaliza el nombre del PDF reemplazando espacios, paréntesis y comas por guiones"""
    nombre = nombre.replace(' ', '-')
    nombre = nombre.replace('(', '-')
    nombre = nombre.replace(')', '-')
    nombre = nombre.replace(',', '-')
    return nombre

def buscar_href_en_correcto(nombre_pdf, soup_correcto):
    """Busca el href completo de un PDF en el archivo correcto"""
    nombre_normalizado = normalizar_nombre_pdf(nombre_pdf).lower()
    
    enlaces = soup_correcto.find_all('a', href=True)
    for enlace in enlaces:
        href = enlace['href']
        nombre_en_href = extraer_nombre_pdf(href)
        
        if nombre_en_href:
            if nombre_normalizado == nombre_en_href.lower():
                return href
        
        if nombre_normalizado in href.lower():
            return href
    
    return None

def escapar_para_regex(texto):
    """Escapa caracteres especiales para usar en regex"""
    return re.escape(texto)

def corregir_hrefs(archivo_incorrecto, archivo_correcto, archivo_salida='incorrecto_corregido.html'):
    """Función principal que corrige los hrefs"""
    
    # Leer archivos HTML
    with open(archivo_incorrecto, 'r', encoding='utf-8') as f:
        contenido_incorrecto = f.read()
    
    with open(archivo_correcto, 'r', encoding='utf-8') as f:
        contenido_correcto = f.read()
    
    soup_incorrecto = BeautifulSoup(contenido_incorrecto, 'lxml')
    soup_correcto = BeautifulSoup(contenido_correcto, 'lxml')
    
    pdfs_no_encontrados = []
    reemplazos = []
    cambios_realizados = {
        'sin_pdf': 0,
        'con_pdf_encontrado': 0,
        'con_pdf_no_encontrado': 0
    }
    
    enlaces = soup_incorrecto.find_all('a', href=True)
    
    print(f"\n{'='*60}")
    print(f"PROCESANDO ARCHIVO: {archivo_incorrecto}")
    print(f"{'='*60}")
    print(f"\nTotal de enlaces <a> con href encontrados: {len(enlaces)}\n")
    
    for enlace in enlaces:
        href_original = str(enlace['href'])
        href_nuevo = None
        
        if href_original.lower().endswith('.pdf'):
            nombre_pdf = extraer_nombre_pdf(href_original)
            
            if nombre_pdf:
                href_correcto = buscar_href_en_correcto(nombre_pdf, soup_correcto)
                
                if href_correcto:
                    href_nuevo = href_correcto
                    cambios_realizados['con_pdf_encontrado'] += 1
                    print(f"✓ PDF encontrado: {nombre_pdf}")
                    print(f"  Viejo: {href_original}")
                    print(f"  Nuevo: {href_nuevo}\n")
                else:
                    pdfs_no_encontrados.append({
                        'nombre': nombre_pdf,
                        'href_original': href_original
                    })
                    cambios_realizados['con_pdf_no_encontrado'] += 1
                    print(f"✗ PDF NO encontrado: {nombre_pdf}")
                    print(f"  Href original: {href_original}\n")
        else:
            # No termina en .pdf, reemplazar con URL de respaldo
            href_nuevo = 'https://www.empresa.com/respaldo'
            cambios_realizados['sin_pdf'] += 1
            print(f"→ Sin .pdf - Reemplazado por URL de nómina")
            print(f"  Viejo: {href_original}")
            print(f"  Nuevo: {href_nuevo}\n")
        
        # Agregar a lista de reemplazos si hay cambio
        if href_nuevo and href_nuevo != href_original:
            reemplazos.append((href_original, href_nuevo))
    
    # Aplicar reemplazos en el contenido HTML original
    contenido_modificado = contenido_incorrecto
    for href_viejo, href_nuevo in reemplazos:
        # Buscar y reemplazar href="viejo" por href="nuevo"
        patron = rf'href\s*=\s*["\']({escapar_para_regex(href_viejo)})["\']'
        reemplazo = f'href="{href_nuevo}"'
        contenido_modificado = re.sub(patron, reemplazo, contenido_modificado)
    
    # Guardar archivo corregido manteniendo estructura original
    with open(archivo_salida, 'w', encoding='utf-8') as f:
        f.write(contenido_modificado)
    
    # Guardar PDFs no encontrados en archivo
    if pdfs_no_encontrados:
        with open('pdfs_no_encontrados.txt', 'w', encoding='utf-8') as f:
            f.write("PDFs NO ENCONTRADOS EN ARCHIVO CORRECTO\n")
            f.write("="*60 + "\n\n")
            for i, pdf in enumerate(pdfs_no_encontrados, 1):
                f.write(f"{i}. Nombre: {pdf['nombre']}\n")
                f.write(f"   Href original: {pdf['href_original']}\n\n")
    
    # Resumen
    print(f"\n{'='*60}")
    print("RESUMEN DE CAMBIOS")
    print(f"{'='*60}")
    print(f"Enlaces sin .pdf (reemplazados con URL de nómina): {cambios_realizados['sin_pdf']}")
    print(f"PDFs encontrados y corregidos: {cambios_realizados['con_pdf_encontrado']}")
    print(f"PDFs NO encontrados: {cambios_realizados['con_pdf_no_encontrado']}")
    print(f"\nArchivo corregido guardado como: {archivo_salida}")
    
    if pdfs_no_encontrados:
        print(f"PDFs no encontrados guardados en: pdfs_no_encontrados.txt")
    
    print(f"{'='*60}\n")

if __name__ == "__main__":
    # Nombres de archivos
    archivo_incorrecto = 'incorrecto_ejemplo.html'
    archivo_correcto = 'correcto_ejemplo.html'
    
    # Verificar que los archivos existen
    if not os.path.exists(archivo_incorrecto):
        print(f"ERROR: No se encontró el archivo '{archivo_incorrecto}'")
        exit(1)
    
    if not os.path.exists(archivo_correcto):
        print(f"ERROR: No se encontró el archivo '{archivo_correcto}'")
        exit(1)
    
    # Ejecutar corrección
    corregir_hrefs(archivo_incorrecto, archivo_correcto)