"""Evidências visuais opcionais: pip install -r requirements-dev.txt."""
from pathlib import Path
import pymupdf

for file in Path('docs/evidencias').glob('*.pdf'):
    document = pymupdf.open(file)
    for index, page in enumerate(document):
        output = file.with_name(f'{file.stem}_pagina_{index+1}.png')
        page.get_pixmap(matrix=pymupdf.Matrix(1, 1)).save(str(output))
    print(f'{file.name}: {len(document)} páginas renderizadas')
