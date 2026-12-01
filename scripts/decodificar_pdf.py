"""python scripts/decodificar_pdf.py resposta.json [saida.pdf]"""
import base64
import json
from pathlib import Path
import sys


def main():
    response = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    if response.get('mime') != 'application/pdf':
        raise ValueError('MIME não é application/pdf')
    content = base64.b64decode(response['conteudo_base64'], validate=True)
    if not content.startswith(b'%PDF-'):
        raise ValueError('Conteúdo não é PDF')
    # Caminho de saída é explícito; não usa nome arbitrário recebido da API.
    output = Path(sys.argv[2] if len(sys.argv) > 2 else 'avaliacao.pdf')
    output.write_bytes(content)
    print(f'PDF salvo em {output}')


if __name__ == '__main__':
    main()
