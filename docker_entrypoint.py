import os
import sys
import subprocess

from pathlib import Path
from cryptography.fernet import Fernet
from django.core.management.utils import get_random_secret_key


BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = Path(
    os.environ.get(
        'MEDICARE_DATA_DIR',
        str(BASE_DIR / 'dados')
    )
)

DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)

(DATA_DIR / 'media').mkdir(
    parents=True,
    exist_ok=True
)

os.environ['MEDICARE_DATA_DIR'] = str(DATA_DIR)


def preparar_chave(variavel, nome, gerador):
    valor = os.environ.get(variavel)

    if valor:
        return

    arquivo = DATA_DIR / nome

    if not arquivo.exists():
        with arquivo.open('x', encoding='utf-8') as destino:
            destino.write(gerador())

        arquivo.chmod(0o600)

    os.environ[variavel] = arquivo.read_text(
        encoding='utf-8'
    ).strip()


preparar_chave(
    'DJANGO_SECRET_KEY',
    '.django_secret_key',
    get_random_secret_key
)

preparar_chave(
    'MEDICARE_KEY',
    '.medicare_key',
    lambda: Fernet.generate_key().decode('utf-8')
)

print(
    'MediCare: preparando ambiente...',
    flush=True
)

subprocess.run(
    [
        sys.executable,
        'manage.py',
        'migrate',
        '--noinput'
    ],
    check=True
)

subprocess.run(
    [
        sys.executable,
        'manage.py',
        'check'
    ],
    check=True
)

print(
    'MediCare: ambiente preparado com sucesso.',
    flush=True
)

if len(sys.argv) > 1:
    os.execvp(
        sys.argv[1],
        sys.argv[1:]
    )