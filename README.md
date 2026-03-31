# stamp-and-print-pdf

Script Python para sellar y imprimir archivos PDF directamente en la impresora predeterminada de Windows, sin necesidad de abrir ningún visor externo.

## ¿Qué hace?

1. Añade en la parte superior de **cada página** del PDF el texto:
   ```
   TRUE COPY - Printed on: DD/MM/YYYY HH:MM:SS <usuario>
   ```
   donde la fecha/hora corresponde al momento de ejecución y el usuario a la sesión Windows activa.
2. Guarda la copia sellada como `<nombre>_COPIA.pdf` (sin modificar el original).
3. Envía la copia directamente a la impresora predeterminada de Windows.

> **Solo Windows.** Requiere `pywin32` para comunicarse con el subsistema de impresión de Windows.

## Requisitos

```bash
pip install -r requirements.txt
```

Las dependencias que no estén instaladas se instalan automáticamente al ejecutar el script.

## Uso

### Procesar un archivo específico

```bash
python stamp_and_print_pdf.py documento.pdf
```

### Procesar múltiples archivos

```bash
python stamp_and_print_pdf.py doc1.pdf doc2.pdf doc3.pdf
```

### Procesar todos los PDFs de la carpeta actual

```bash
python stamp_and_print_pdf.py
```

Los archivos `_COPIA.pdf` se omiten automáticamente para evitar re-procesar copias ya generadas.

## Salida

Por cada archivo procesado se crea `<nombre>_COPIA.pdf` en el mismo directorio y se imprime en la impresora predeterminada. El script muestra el progreso página a página:

```
Procesando: contrato.pdf
  [OK] Copia guardada: contrato_COPIA.pdf
  [INFO] Impresora: HP LaserJet M404dn
  [OK] Página 1 enviada
  [OK] Página 2 enviada
  [OK] Impresión completada: HP LaserJet M404dn
```

## Configuración

Al inicio del script hay tres constantes para ajustar la posición y estilo del sello:

| Constante    | Por defecto | Descripción                                      |
|--------------|-------------|--------------------------------------------------|
| `FONT_SIZE`  | `9`         | Tamaño de fuente del sello (puntos)              |
| `FONT_COLOR` | `(0, 0, 0)` | Color del texto en RGB normalizado (0–1)         |
| `X_POS`      | `35`        | Posición horizontal del sello (puntos desde borde izquierdo) |
| `Y_POS`      | `20`        | Posición vertical del sello (puntos desde borde superior)    |

## Dependencias

| Paquete    | Para qué se usa                                          |
|------------|----------------------------------------------------------|
| `pymupdf`  | Leer, sellar y renderizar PDFs (importado como `fitz`)   |
| `pywin32`  | Enviar páginas a la impresora mediante la API de Windows |
| `Pillow`   | Procesar las imágenes BMP intermedias para impresión     |
