from django.db import models
 
# Create your models here. 
# tabela loja padrao para todos os setores
class Loja(models.Model):
    nome = models.CharField(max_length=100)
    setor = models.CharField(max_length=50) # Mercado, Padaria

class Produto(models.Model):
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE, related_name='produtos')
    nome = models.CharField(max_length=200)
    unidade = models.CharField(max_length=25,default='unidade',)
    # preco normal (sem promocao)
    preco = models.DecimalField(max_digits=10, decimal_places=2)
