from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from .models import Perfil


def obter_perfil(usuario):
    if not usuario.is_authenticated:
        return None

    if usuario.is_superuser:
        return 'administrador'

    perfil = Perfil.objects.filter(
        usuario=usuario
    ).first()

    return perfil.tipo if perfil else None


def permitir(*tipos):
    def decorator(funcao):
        @login_required
        @wraps(funcao)
        def wrapper(request, *args, **kwargs):
            tipo = obter_perfil(request.user)

            if tipo not in tipos:
                raise PermissionDenied

            return funcao(request, *args, **kwargs)

        return wrapper

    return decorator


def proteger_registro(
    funcao,
    modelo,
    campo_medico=None,
    campo_paciente=None,
    recepcao=False
):
    @login_required
    @wraps(funcao)
    def wrapper(request, id, *args, **kwargs):
        tipo = obter_perfil(request.user)

        if tipo == 'administrador':
            return funcao(request, id, *args, **kwargs)

        if tipo == 'recepcao' and recepcao:
            return funcao(request, id, *args, **kwargs)

        perfil = Perfil.objects.filter(
            usuario=request.user
        ).first()

        if not perfil:
            raise PermissionDenied

        if tipo == 'medico' and campo_medico:
            if not perfil.medico_id:
                raise PermissionDenied

            get_object_or_404(
                modelo,
                pk=id,
                **{campo_medico: perfil.medico_id}
            )

            return funcao(request, id, *args, **kwargs)

        if tipo == 'paciente' and campo_paciente:
            if not perfil.paciente_id:
                raise PermissionDenied

            get_object_or_404(
                modelo,
                pk=id,
                **{campo_paciente: perfil.paciente_id}
            )

            return funcao(request, id, *args, **kwargs)

        raise PermissionDenied

    return wrapper