from django.db import models
from produtos.models import Loja,Produto

class Usuarios(models.Model):
	# nome do usuario
	nome = models.CharField(max_length = 12,null=False,blank=False,)
	permissao_level = models.IntegerField()
	senha = models.CharField(max_length = 8)
	loja = models.ForeignKey(Loja, on_delete=models.CASCADE, related_name='usuarios', null=True, blank=True)

class Produtos_Admin(models.Model):
    destaque = models.BooleanField(default=False)
    promoção = models.BooleanField(default=False)
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE, related_name='produtos_admin')
    preço_promocional = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    class Meta:
        verbose_name = 'Produto Admin'
        verbose_name_plural = 'Produtos Admin' 