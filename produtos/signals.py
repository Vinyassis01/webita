import os
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Loja


@receiver(post_save, sender=Loja)
def criar_pastas_loja(sender, instance, created, **kwargs):
    if not created:
        return

    base_logos = '/home/vinycius/webita/static/imagens/lojas/logos'
    base_produtos = '/home/vinycius/webita/static/imagens/lojas/produtos'

    os.makedirs(os.path.join(base_logos, instance.setor, instance.nome), exist_ok=True)
    os.makedirs(os.path.join(base_produtos, instance.setor, instance.nome), exist_ok=True)
