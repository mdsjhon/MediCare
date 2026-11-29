from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import logout
from django.core.exceptions import PermissionDenied
from django.views.decorators.http import require_POST
from django.db import IntegrityError
from .models import Consulta, Prontuario, Exame, Pagamento, Perfil
from .usuarios_forms import UsuarioForm
from .permissoes import obter_perfil, permitir
from . import views


@login_required
def painel(request):
    tipo = obter_perfil(request.user)

    if tipo in ['administrador', 'recepcao']:
        return views.home(request)

    perfil = get_object_or_404(
        Perfil,
        usuario=request.user
    )

    consultas = Consulta.objects.none()
    prontuarios = Prontuario.objects.none()
    exames = Exame.objects.none()
    pagamentos = Pagamento.objects.none()

    if tipo == 'medico' and perfil.medico_id:
        consultas = Consulta.objects.filter(
            medico_id=perfil.medico_id
        )

        prontuarios = Prontuario.objects.filter(
            consulta__medico_id=perfil.medico_id
        )

        exames = Exame.objects.filter(
            medico_id=perfil.medico_id
        )

    elif tipo == 'paciente' and perfil.paciente_id:
        consultas = Consulta.objects.filter(
            paciente_id=perfil.paciente_id
        )

        prontuarios = Prontuario.objects.filter(
            consulta__paciente_id=perfil.paciente_id
        )

        exames = Exame.objects.filter(
            paciente_id=perfil.paciente_id
        )

        pagamentos = Pagamento.objects.filter(
            consulta__paciente_id=perfil.paciente_id,
            status='pago'
        )

    else:
        raise PermissionDenied

    return render(request, 'portal.html', {
        'tipo': tipo,
        'consultas': consultas.order_by('-data', '-horario'),
        'prontuarios': prontuarios.order_by('-criado_em'),
        'exames': exames.order_by('-data'),
        'pagamentos': pagamentos.order_by('-data_pagamento')
    })


@permitir('administrador')
def usuarios(request):
    lista = User.objects.select_related(
        'perfil'
    ).order_by('username')

    return render(request, 'usuarios.html', {
        'usuarios': lista
    })


@permitir('administrador')
def cadastrar_usuario(request):
    if request.method == 'POST':
        form = UsuarioForm(request.POST)

        if form.is_valid():
            try:
                form.save()
                return redirect('usuarios')

            except IntegrityError:
                form.add_error(
                    None,
                    'Usuário ou vínculo já cadastrado.'
                )
    else:
        form = UsuarioForm()

    return render(request, 'cadastrar_usuario.html', {
        'form': form
    })


@permitir('administrador')
@require_POST
def alterar_status_usuario(request, id):
    usuario = get_object_or_404(User, id=id)

    if usuario.id == request.user.id:
        raise PermissionDenied

    if usuario.is_superuser:
        raise PermissionDenied

    usuario.is_active = not usuario.is_active
    usuario.save(update_fields=['is_active'])

    return redirect('usuarios')


@login_required
@require_POST
def sair(request):
    logout(request)
    return redirect('login')