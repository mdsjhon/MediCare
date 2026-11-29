from django.shortcuts import render
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Paciente, Medico, Consulta
from .permissoes import permitir, obter_perfil


@permitir('administrador', 'recepcao')
def pacientes(request):
    busca = request.GET.get('busca', '').strip()

    lista = Paciente.objects.all().order_by('nome', 'id')

    if busca:
        lista = lista.filter(
            Q(nome__icontains=busca) |
            Q(cpf__icontains=busca)
        )

    recepcao = obter_perfil(request.user) == 'recepcao'

    lista = lista.values(
        'id',
        'nome',
        'cpf',
        'data_nascimento',
        'telefone',
        'email'
    )

    pagina = Paginator(lista, 15).get_page(
        request.GET.get('pagina')
    )

    template = (
        'pacientes_recepcao.html'
        if recepcao
        else 'pacientes.html'
    )

    return render(request, template, {
        'pacientes': pagina,
        'pagina': pagina,
        'busca': busca
    })


@permitir('administrador', 'recepcao')
def medicos(request):
    busca = request.GET.get('busca', '').strip()

    lista = Medico.objects.all().order_by('nome', 'id')

    if busca:
        lista = lista.filter(
            Q(nome__icontains=busca) |
            Q(crm__icontains=busca) |
            Q(especialidade__icontains=busca)
        )

    pagina = Paginator(lista, 15).get_page(
        request.GET.get('pagina')
    )

    return render(request, 'medicos.html', {
        'medicos': pagina,
        'pagina': pagina,
        'busca': busca
    })


@permitir('administrador', 'recepcao')
def agenda(request):
    busca = request.GET.get('busca', '').strip()
    status = request.GET.get('status', '').strip()

    lista = Consulta.objects.all().order_by(
        'data', 'horario', 'id'
    )

    if busca:
        lista = lista.filter(
            Q(paciente__nome__icontains=busca) |
            Q(medico__nome__icontains=busca)
        )

    if status in ['agendada', 'realizada', 'cancelada']:
        lista = lista.filter(status=status)

    recepcao = obter_perfil(request.user) == 'recepcao'

    lista = lista.values(
        'id',
        'paciente__nome',
        'medico__nome',
        'data',
        'horario',
        'status'
    )

    pagina = Paginator(lista, 15).get_page(
        request.GET.get('pagina')
    )

    template = (
        'agenda_recepcao.html'
        if recepcao
        else 'agenda.html'
    )

    return render(request, template, {
        'consultas': pagina,
        'pagina': pagina,
        'busca': busca,
        'status': status
    })