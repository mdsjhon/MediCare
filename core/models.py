from django.db import models
from .campos import CampoCriptografado


class Paciente(models.Model):
    nome = models.CharField(max_length=150)
    cpf = models.CharField(max_length=14, unique=True)
    data_nascimento = models.DateField()
    telefone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    endereco = models.CharField(max_length=255, blank=True)
    alergias = CampoCriptografado(blank=True)
    historico_medico = CampoCriptografado(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nome


class Medico(models.Model):
    nome = models.CharField(max_length=150)
    crm = models.CharField(max_length=20, unique=True)
    especialidade = models.CharField(max_length=100)
    telefone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    horario_inicio = models.TimeField()
    horario_fim = models.TimeField()
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nome


class Consulta(models.Model):
    STATUS = [
        ('agendada', 'Agendada'),
        ('realizada', 'Realizada'),
        ('cancelada', 'Cancelada'),
    ]

    paciente = models.ForeignKey(
        Paciente,
        on_delete=models.PROTECT
    )

    medico = models.ForeignKey(
        Medico,
        on_delete=models.PROTECT
    )

    data = models.DateField()
    horario = models.TimeField()

    status = models.CharField(
        max_length=20,
        choices=STATUS,
        default='agendada'
    )

    observacoes = CampoCriptografado(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.paciente} - {self.medico} - {self.data}'


class Prontuario(models.Model):
    consulta = models.OneToOneField(
        Consulta,
        on_delete=models.PROTECT
    )

    anamnese = CampoCriptografado()
    diagnostico = CampoCriptografado()
    prescricao = CampoCriptografado(blank=True)
    evolucao = CampoCriptografado(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Prontuário - {self.consulta.paciente.nome}'


class Exame(models.Model):
    STATUS = [
        ('solicitado', 'Solicitado'),
        ('realizado', 'Realizado'),
    ]

    paciente = models.ForeignKey(
        Paciente,
        on_delete=models.PROTECT
    )

    medico = models.ForeignKey(
        Medico,
        on_delete=models.PROTECT
    )

    nome = models.CharField(max_length=150)
    data = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=STATUS,
        default='solicitado'
    )

    resultado = CampoCriptografado(blank=True)

    arquivo = models.FileField(
        upload_to='exames/',
        blank=True
    )

    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.nome} - {self.paciente.nome}'


class Pagamento(models.Model):
    FORMAS_PAGAMENTO = [
        ('pix', 'Pix'),
        ('dinheiro', 'Dinheiro'),
        ('credito', 'Cartão de crédito'),
        ('debito', 'Cartão de débito'),
    ]

    STATUS = [
        ('pendente', 'Pendente'),
        ('pago', 'Pago'),
    ]

    consulta = models.OneToOneField(
        Consulta,
        on_delete=models.PROTECT
    )

    valor = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    forma_pagamento = models.CharField(
        max_length=20,
        choices=FORMAS_PAGAMENTO,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS,
        default='pendente'
    )

    data_pagamento = models.DateField(
        null=True,
        blank=True
    )

    observacoes = CampoCriptografado(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(valor__gt=0),
                name='pagamento_valor_positivo'
            )
        ]

    def __str__(self):
        return f'{self.consulta.paciente.nome} - R$ {self.valor}'


class Perfil(models.Model):
    TIPOS = [
        ('administrador', 'Administrador'),
        ('medico', 'Médico'),
        ('recepcao', 'Recepcionista'),
        ('paciente', 'Paciente'),
    ]

    usuario = models.OneToOneField(
        'auth.User',
        on_delete=models.CASCADE
    )

    tipo = models.CharField(
        max_length=20,
        choices=TIPOS
    )

    medico = models.OneToOneField(
        Medico,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    paciente = models.OneToOneField(
        Paciente,
        on_delete=models.PROTECT,
        null=True,
        blank=True
    )

    def __str__(self):
        return f'{self.usuario.username} - {self.get_tipo_display()}'


class LogAuditoria(models.Model):
    usuario = models.CharField(max_length=150)
    perfil = models.CharField(max_length=30)
    acao = models.CharField(max_length=150)
    metodo = models.CharField(max_length=10)
    rota = models.CharField(max_length=255)
    status_http = models.PositiveIntegerField()
    ip = models.GenericIPAddressField(null=True, blank=True)
    data_hora = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-data_hora']
        verbose_name = 'Log de auditoria'
        verbose_name_plural = 'Logs de auditoria'

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValueError('Logs não podem ser alterados.')

        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError('Logs não podem ser excluídos.')

    def __str__(self):
        return f'{self.usuario} - {self.acao} - {self.data_hora}'