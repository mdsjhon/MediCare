from django.contrib import admin
from django.urls import path
from django.contrib.auth.views import LoginView
from core import views, usuarios_views, recepcao_views
from core import auditoria_views, desempenho_views
from core import disponibilidade_views
from core.permissoes import permitir, proteger_registro
from core.models import Consulta, Prontuario, Exame, Pagamento


gestao = permitir('administrador', 'recepcao')
administrador = permitir('administrador')


urlpatterns = [
    path('admin/', admin.site.urls),

    path(
        'health/',
        disponibilidade_views.health_check,
        name='health_check'
    ),

    path(
        'login/',
        LoginView.as_view(
            template_name='login.html',
            redirect_authenticated_user=True
        ),
        name='login'
    ),

    path('logout/', usuarios_views.sair,
         name='logout'),

    path('', usuarios_views.painel,
         name='home'),

    path('pacientes/', desempenho_views.pacientes,
         name='pacientes'),

    path('pacientes/cadastrar/', recepcao_views.cadastrar_paciente,
         name='cadastrar_paciente'),

    path('pacientes/editar/<int:id>/', recepcao_views.editar_paciente,
         name='editar_paciente'),

    path('pacientes/excluir/<int:id>/', administrador(views.excluir_paciente),
         name='excluir_paciente'),

    path('medicos/', desempenho_views.medicos,
         name='medicos'),

    path('medicos/cadastrar/', gestao(views.cadastrar_medico),
         name='cadastrar_medico'),

    path('medicos/editar/<int:id>/', gestao(views.editar_medico),
         name='editar_medico'),

    path('medicos/excluir/<int:id>/', administrador(views.excluir_medico),
         name='excluir_medico'),

    path('agenda/', desempenho_views.agenda,
         name='agenda'),

    path('agenda/agendar/', recepcao_views.agendar_consulta,
         name='agendar_consulta'),

    path('agenda/remarcar/<int:id>/', recepcao_views.remarcar_consulta,
         name='remarcar_consulta'),

    path('agenda/cancelar/<int:id>/', recepcao_views.cancelar_consulta,
         name='cancelar_consulta'),

    path('prontuarios/', administrador(views.prontuarios),
         name='prontuarios'),

    path(
        'agenda/atender/<int:id>/',
        proteger_registro(
            views.atender_consulta,
            Consulta,
            campo_medico='medico_id'
        ),
        name='atender_consulta'
    ),

    path(
        'prontuarios/visualizar/<int:id>/',
        proteger_registro(
            views.visualizar_prontuario,
            Prontuario,
            campo_medico='consulta__medico_id',
            campo_paciente='consulta__paciente_id'
        ),
        name='visualizar_prontuario'
    ),

    path(
        'pacientes/historico/<int:id>/',
        administrador(views.historico_paciente),
        name='historico_paciente'
    ),

    path('exames/', administrador(views.exames),
         name='exames'),

    path(
        'exames/cadastrar/',
        administrador(views.cadastrar_exame),
        name='cadastrar_exame'
    ),

    path(
        'exames/medico/cadastrar/',
        permitir('medico')(views.cadastrar_exame_medico),
        name='cadastrar_exame_medico'
    ),

    path(
        'exames/editar/<int:id>/',
        proteger_registro(
            views.editar_exame_seguro,
            Exame,
            campo_medico='medico_id'
        ),
        name='editar_exame'
    ),

    path(
        'exames/visualizar/<int:id>/',
        proteger_registro(
            views.visualizar_exame,
            Exame,
            campo_medico='medico_id',
            campo_paciente='paciente_id'
        ),
        name='visualizar_exame'
    ),

    path(
        'exames/baixar/<int:id>/',
        proteger_registro(
            views.baixar_exame,
            Exame,
            campo_medico='medico_id',
            campo_paciente='paciente_id'
        ),
        name='baixar_exame'
    ),

    path('financeiro/', gestao(views.financeiro),
         name='financeiro'),

    path('financeiro/cadastrar/', gestao(views.cadastrar_pagamento),
         name='cadastrar_pagamento'),

    path('financeiro/editar/<int:id>/', gestao(views.editar_pagamento),
         name='editar_pagamento'),

    path(
        'financeiro/recibo/<int:id>/',
        proteger_registro(
            views.recibo_pagamento,
            Pagamento,
            campo_paciente='consulta__paciente_id',
            recepcao=True
        ),
        name='recibo_pagamento'
    ),

    path('usuarios/', usuarios_views.usuarios,
         name='usuarios'),

    path('usuarios/cadastrar/', usuarios_views.cadastrar_usuario,
         name='cadastrar_usuario'),

    path(
        'usuarios/status/<int:id>/',
        usuarios_views.alterar_status_usuario,
        name='alterar_status_usuario'
    ),

    path('auditoria/', auditoria_views.auditoria,
         name='auditoria'),
]