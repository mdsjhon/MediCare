from time import perf_counter
from statistics import mean
from django.test import Client
from django.contrib.auth.models import User
from django.test.utils import override_settings
from django.urls import reverse


@override_settings(
    ALLOWED_HOSTS=['testserver', 'localhost', '127.0.0.1']
)
def executar():
    usuario = User.objects.filter(
        is_superuser=True,
        is_active=True
    ).first()

    if not usuario:
        print('Administrador não encontrado.')
        return

    cliente = Client()
    cliente.force_login(usuario)

    testes = [
        ('Dashboard', 'home', {}),
        ('Lista de pacientes', 'pacientes', {}),
        ('Pesquisa de pacientes', 'pacientes', {'busca': 'Teste'}),
        ('Lista de médicos', 'medicos', {}),
        ('Pesquisa de médicos', 'medicos', {'busca': 'Teste'}),
        ('Carregamento da agenda', 'agenda', {}),
        ('Pesquisa na agenda', 'agenda', {'busca': 'Teste'}),
        ('Filtro da agenda', 'agenda', {'status': 'agendada'}),
        ('Auditoria', 'auditoria', {}),
    ]

    print('\nMEDICARE - TESTE DE DESEMPENHO')
    print('=' * 65)

    aprovados = 0

    for nome, rota, parametros in testes:
        tempos = []
        codigos = []

        for _ in range(10):
            inicio = perf_counter()

            resposta = cliente.get(
                reverse(rota),
                parametros
            )

            duracao = perf_counter() - inicio

            tempos.append(duracao)
            codigos.append(resposta.status_code)

        media = mean(tempos)
        maior = max(tempos)
        menor = min(tempos)

        status_validos = all(
            codigo == 200 for codigo in codigos
        )

        aprovado = maior <= 2 and status_validos

        resultado = (
            'APROVADO' if aprovado else 'REPROVADO'
        )

        if aprovado:
            aprovados += 1

        print(f'\n{nome}')
        print(f'Menor tempo: {menor:.4f} segundos')
        print(f'Tempo médio: {media:.4f} segundos')
        print(f'Maior tempo: {maior:.4f} segundos')
        print(f'HTTP: {sorted(set(codigos))}')
        print(f'Resultado: {resultado}')

    print('\n' + '=' * 65)
    print(f'Testes aprovados: {aprovados}/{len(testes)}')
    print(f'Total de requisições: {len(testes) * 10}')