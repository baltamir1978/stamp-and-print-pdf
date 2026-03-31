"""
stamp_and_print_pdf.py
Uso: python stamp_and_print_pdf.py <archivo.pdf>
     python stamp_and_print_pdf.py  (procesa todos los PDFs de la carpeta actual)

- Añade en la parte superior de CADA hoja:
    COPIA ACORDE AL ORIGINAL - Impreso: DD/MM/YYYY HH:MM:SS usuario
  donde fecha/hora = ejecución y usuario = sesión Windows activa.
- Guarda la copia como <nombre>_COPIA.pdf
- Imprime directamente en la impresora predeterminada de Windows (sin visor externo).
"""

import sys
import os
import glob
import subprocess
from datetime import datetime
import getpass

# ── Dependencias ──────────────────────────────────────────────────────────────
def ensure_package(pkg, import_name=None):
    import_name = import_name or pkg
    try:
        __import__(import_name)
    except ImportError:
        print(f"Instalando {pkg}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])

ensure_package("pymupdf", "fitz")
ensure_package("pywin32", "win32print")
ensure_package("Pillow", "PIL")

import fitz
import win32print
import win32ui
import win32con
from PIL import Image

# ── Configuración del sello ───────────────────────────────────────────────────
FONT_SIZE  = 9
FONT_COLOR = (0, 0, 0)
X_POS      = 35
Y_POS      = 20
# ─────────────────────────────────────────────────────────────────────────────


def get_stamp_text():
    now  = datetime.now().strftime("%m/%d/%Y %H:%M:%S")
    user = getpass.getuser()
    return f"TRUE COPY - Printed on: {now} {user}"


def stamp_pdf(input_path: str) -> str:
    stamp = get_stamp_text()
    doc   = fitz.open(input_path)
    for page in doc:
        page.insert_text(
            (X_POS, Y_POS),
            stamp,
            fontsize=FONT_SIZE,
            color=FONT_COLOR,
            fontname="helv",
        )
    base, ext = os.path.splitext(input_path)
    output_path = base + "_COPIA" + ext
    doc.save(output_path)
    doc.close()
    print(f"  [OK] Copia guardada: {output_path}")
    return output_path


def print_pdf(pdf_path: str):
    printer_name = win32print.GetDefaultPrinter()
    print(f"  [INFO] Impresora: {printer_name}")

    doc    = fitz.open(pdf_path)
    hdc    = win32ui.CreateDC()
    hdc.CreatePrinterDC(printer_name)
    dpi_x  = hdc.GetDeviceCaps(win32con.LOGPIXELSX)
    dpi_y  = hdc.GetDeviceCaps(win32con.LOGPIXELSY)
    page_w = hdc.GetDeviceCaps(win32con.HORZRES)
    page_h = hdc.GetDeviceCaps(win32con.VERTRES)

    base_dir  = os.path.dirname(os.path.abspath(pdf_path))
    tmp_bmps  = []

    # ── Renderiza todas las páginas a BMP antes de abrir el documento ─────────
    for page_num, page in enumerate(doc):
        mat = fitz.Matrix(dpi_x / 72, dpi_y / 72)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        img = img.resize((page_w, page_h), Image.LANCZOS)
        tmp_bmp = os.path.join(base_dir, f"_tmp_p{page_num}.bmp")
        img.save(tmp_bmp, format="BMP")
        tmp_bmps.append((tmp_bmp, pix.width, pix.height))

    doc.close()

    # ── Envía todas las páginas a la impresora ────────────────────────────────
    hdc.StartDoc(os.path.basename(pdf_path))

    for page_num, (tmp_bmp, orig_w, orig_h) in enumerate(tmp_bmps):
        bmp = win32ui.CreateBitmap()
        with open(tmp_bmp, "rb") as f:
            bmp.LoadBitmapFile(f)

        mem_dc = hdc.CreateCompatibleDC()
        mem_dc.SelectObject(bmp)

        hdc.StartPage()
        hdc.StretchBlt((0, 0), (page_w, page_h),
                       mem_dc, (0, 0), (orig_w, orig_h),
                       win32con.SRCCOPY)
        hdc.EndPage()

        mem_dc.DeleteDC()
        del bmp
        print(f"  [OK] Página {page_num + 1} enviada")

    hdc.EndDoc()
    hdc.DeleteDC()

    # ── Borra BMPs temporales una vez cerrado el contexto de impresión ────────
    for tmp_bmp, _, _ in tmp_bmps:
        try:
            os.remove(tmp_bmp)
        except Exception:
            pass

    print(f"  [OK] Impresión completada: {printer_name}")


def process(pdf_path: str):
    print(f"\nProcesando: {pdf_path}")
    copy_path = stamp_pdf(pdf_path)
    print_pdf(copy_path)


if __name__ == "__main__":
    try:
        if len(sys.argv) > 1:
            targets = sys.argv[1:]
        else:
            targets = [f for f in glob.glob("*.pdf") if not f.endswith("_COPIA.pdf")]
            if not targets:
                print("No se encontraron PDFs en la carpeta actual.")
                input("\nPulsa ENTER para cerrar...")
                sys.exit(0)

        for t in targets:
            if not os.path.isfile(t):
                print(f"  [ERROR] No encontrado: {t}")
                continue
            process(t)

        print("\nFin del proceso.")
    except Exception as e:
        import traceback
        print("\n=== ERROR ===")
        traceback.print_exc()

