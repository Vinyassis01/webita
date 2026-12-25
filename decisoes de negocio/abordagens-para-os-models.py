class Loja(models.Model):
    nome = models.CharField(max_length=100)
    setor = models.CharField(max_length=50) # Ex: Mercado, Padaria
    secao = models.CharField(max_length=50) # Ex: Hortifruti, Padaria Central

class Produto(models.Model):
    loja = models.ForeignKey(Loja, on_delete=models.CASCADE, related_name='produtos')
    nome = models.CharField(max_length=200)
    preco = models.DecimalField(max_digits=10, decimal_places=2)
    # Aqui você filtraria facilmente por setor da loja se precisar

# opcao para manter a seguranca e uma loja nao alterar o preco de outra
# O 'request.user.loja' identifica a loja do usuário logado automaticamente
produto = Produto.objects.filter(id=id_enviado, loja=request.user.loja).first()

if not produto:
    # Se o produto não pertence a essa loja, ele nem "existe" para essa operação
    raise PermissionDenied 

 # definir um metodo para filtrar os produtos em promocao ?
    @property
    def preco_atual(self):
        """Retorna o preço correto baseado na validade da promoção"""
        if self.em_promocao and self.data_fim_promocao:
            if timezone.now() <= self.data_fim_promocao:
                return self.preco_promocional
        return self.preco

    def save(self, *args, **kwargs):
        """Garante integridade: se não está em promoção, limpa os campos"""
        if not self.em_promocao:
            self.preco_promocional = None
            self.data_fim_promocao = None
        super().save(*args, **kwargs)