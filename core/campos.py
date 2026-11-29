from django.db import models
from django.conf import settings
from cryptography.fernet import Fernet


class CampoCriptografado(models.TextField):
    prefixo = 'enc:v1:'

    def criptografar(self, valor):
        if valor is None or valor == '':
            return valor

        fernet = Fernet(settings.MEDICARE_KEY)

        token = fernet.encrypt(
            str(valor).encode('utf-8')
        ).decode('utf-8')

        return self.prefixo + token

    def descriptografar(self, valor):
        if valor is None or valor == '':
            return valor

        if not valor.startswith(self.prefixo):
            return valor

        fernet = Fernet(settings.MEDICARE_KEY)

        token = valor[len(self.prefixo):]

        return fernet.decrypt(
            token.encode('utf-8')
        ).decode('utf-8')

    def from_db_value(self, value, expression, connection):
        return self.descriptografar(value)

    def get_prep_value(self, value):
        value = super().get_prep_value(value)

        return self.criptografar(value)