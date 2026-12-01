"""Gera entrega reproduzível sem segredos, venv, caches ou arquivos do macOS."""
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED = {'.venv', 'venv', '__pycache__', '.pytest_cache', '.git', '.agents', '.codex', '.aws', 'dist', 'node_modules', '__MACOSX'}
allowed_roots = {'app', 'database', 'docs', 'postman', 'scripts', 'tests', 'templates_avaliacao', 'enuciados', 'enunciados'}
allowed_files = {'README.md', 'requirements.txt', 'requirements-dev.txt', 'requirements-lock.txt', 'pytest.ini', 'run.py', '.env.example', '.gitignore'}
output = ROOT / 'dist' / 'gestao_avaliacoes_TDE2_AV2.zip'
output.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
    for file in sorted(ROOT.rglob('*')):
        relative = file.relative_to(ROOT)
        if any(part in EXCLUDED or part.startswith('._') for part in relative.parts):
            continue
        if file.name.startswith('.') and file.name not in {'.env.example', '.gitignore'}:
            continue
        if not file.is_file() or file.is_symlink() or file.name in {'.DS_Store', '.env', '.templates.lock'} or file.suffix in {'.pyc','.pyo','.zip'}:
            continue
        if relative.parts[0] in allowed_roots or str(relative) in allowed_files:
            archive.write(file, relative)
with zipfile.ZipFile(output) as archive:
    assert archive.testzip() is None
    assert all('.env' not in Path(name).parts for name in archive.namelist())
print(output)
