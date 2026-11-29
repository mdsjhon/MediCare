import csv
import json
import time
import argparse
from pathlib import Path
from datetime import datetime, timezone, timedelta
from urllib.request import urlopen


BASE_DIR = Path(__file__).resolve().parent

FUSO = timezone(timedelta(hours=-3))

URL = 'http://127.0.0.1:8000/health/'

INTERVALO = 10

META = 99.0


def verificar():
    inicio = time.perf_counter()

    try:
        with urlopen(URL, timeout=5) as resposta:
            dados = json.loads(
                resposta.read().decode('utf-8')
            )

            online = (
                resposta.status == 200
                and dados.get('status') == 'online'
                and dados.get('banco_de_dados') == 'online'
            )

    except Exception:
        online = False

    duracao = time.perf_counter() - inicio

    return online, duracao


def registrar(arquivo, agora, online, duracao):
    novo = (
        not arquivo.exists()
        or arquivo.stat().st_size == 0
    )

    with arquivo.open(
        'a',
        newline='',
        encoding='utf-8'
    ) as registro:

        escritor = csv.writer(registro)

        if novo:
            escritor.writerow([
                'data_hora',
                'status',
                'tempo_resposta'
            ])

        escritor.writerow([
            agora.isoformat(),
            'ONLINE' if online else 'OFFLINE',
            round(duracao, 4)
        ])


def relatorio(arquivo):
    if not arquivo.exists():
        print('Nenhuma verificação registrada.')
        return

    with arquivo.open(
        'r',
        newline='',
        encoding='utf-8'
    ) as registro:

        dados = list(csv.DictReader(registro))

    total = len(dados)

    if total == 0:
        print('Nenhuma verificação registrada.')
        return

    online = sum(
        1 for item in dados
        if item['status'] == 'ONLINE'
    )

    offline = total - online

    disponibilidade = online / total * 100

    tempos = [
        float(item['tempo_resposta'])
        for item in dados
        if item['status'] == 'ONLINE'
    ]

    tempo_medio = (
        sum(tempos) / len(tempos)
        if tempos else None
    )

    print('\n' + '=' * 55)
    print('MEDICARE - RELATÓRIO DE DISPONIBILIDADE')
    print('=' * 55)
    print(f'Primeira verificação: {dados[0]["data_hora"]}')
    print(f'Última verificação: {dados[-1]["data_hora"]}')
    print(f'Verificações realizadas: {total}')
    print(f'Verificações online: {online}')
    print(f'Verificações offline: {offline}')
    print(f'Disponibilidade observada: {disponibilidade:.2f}%')

    if tempo_medio is not None:
        print(f'Tempo médio de resposta: {tempo_medio:.4f}s')
    else:
        print('Tempo médio de resposta: indisponível')

    print(f'Meta: {META:.2f}%')

    if disponibilidade >= META:
        print('Resultado da amostra: META ATINGIDA')
    else:
        print('Resultado da amostra: ABAIXO DA META')

    print('=' * 55)


def executar(modo_teste=False):
    nome = (
        'disponibilidade_teste.csv'
        if modo_teste
        else 'disponibilidade.csv'
    )

    arquivo = BASE_DIR / nome

    print('=' * 55)
    print('MEDICARE - MONITOR DE DISPONIBILIDADE')
    print('=' * 55)
    print(f'Endereço: {URL}')
    print(f'Intervalo: {INTERVALO} segundos')
    print('Horário operacional: 07h às 20h')
    print(f'Modo teste: {"SIM" if modo_teste else "NÃO"}')
    print('Pressione Ctrl+C para encerrar.\n')

    try:
        while True:
            inicio_ciclo = time.monotonic()

            agora = datetime.now(FUSO)

            if modo_teste or 7 <= agora.hour < 20:
                online, duracao = verificar()

                registrar(
                    arquivo,
                    agora,
                    online,
                    duracao
                )

                status = (
                    'ONLINE' if online else 'OFFLINE'
                )

                print(
                    f'[{agora.strftime("%d/%m/%Y %H:%M:%S")}] '
                    f'{status} | {duracao:.4f}s',
                    flush=True
                )

            else:
                print(
                    'Fora do horário operacional. Aguardando...',
                    flush=True
                )

            tempo_ciclo = time.monotonic() - inicio_ciclo

            time.sleep(
                max(0, INTERVALO - tempo_ciclo)
            )

    except KeyboardInterrupt:
        print('\nMonitoramento encerrado.')
        relatorio(arquivo)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()

    parser.add_argument(
        '--teste',
        action='store_true'
    )

    parser.add_argument(
        '--relatorio',
        action='store_true'
    )

    argumentos = parser.parse_args()

    arquivo = BASE_DIR / (
        'disponibilidade_teste.csv'
        if argumentos.teste
        else 'disponibilidade.csv'
    )

    if argumentos.relatorio:
        relatorio(arquivo)
    else:
        executar(argumentos.teste)