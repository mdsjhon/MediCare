from django.db import transaction
from .models import Paciente, Consulta, Prontuario, Exame, Pagamento


@transaction.atomic
def executar():
    modelos = [
        (Paciente, ['alergias', 'historico_medico']),
        (Consulta, ['observacoes']),
        (
            Prontuario,
            [
                'anamnese',
                'diagnostico',
                'prescricao',
                'evolucao'
            ]
        ),
        (Exame, ['resultado']),
        (Pagamento, ['observacoes']),
    ]

    total = 0

    for modelo, campos in modelos:
        quantidade = 0

        for registro in modelo.objects.all().iterator():
            registro.save(update_fields=campos)
            quantidade += 1

        total += quantidade

        print(
            f'{modelo.__name__}: '
            f'{quantidade} registros processados.'
        )

    print(f'Total: {total} registros processados.')
    print('Criptografia concluída com sucesso.')