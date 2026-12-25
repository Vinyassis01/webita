from django.utils import timezone

def ativar_promocao(request, produto_id):
    # Lógica de segurança da loja aqui...
    Produto.objects.filter(id=produto_id, loja=sua_loja).update(
        preco_oferta=novo_valor,
        em_promocao=True,
        fim_promocao=timezone.now() + timedelta(days=3)
    )



class ProdutoManager(models.Manager):
    def ativos(self):
        # Retorna produtos onde a promoção ainda é válida ou não existe
        # Se a data expirou, ele trata o produto como preço normal automaticamente
        return self.get_queryset().all()

# Na sua View de Lista (Home):
# produtos = Produto.objects.filter(em_promocao=True, fim_promocao__gte=timezone.now())


# exemplo para verificar ou agendar uma promocao 
from datetime import timedelta
from django.utils import timezone

def agendar_promocao(request, produto_id):
    # Logica de segurança da loja aqui
    produto = Produto.objects.get(id=produto_id, loja=request.user.loja)
    produto.preco_promocional = 10.90
    produto.em_promocao = True
    produto.data_fim_promocao = timezone.now() + timedelta(days=3)
    produto.save()


# implentar uma view com logica semelhante !!!
   
    """
    vai ser uma logica nas views !!!!

    class ProdutoManager(models.Manager):
    def em_oferta(self, loja_nome=None):
        # Começamos com o filtro básico de promoção
        queryset = self.filter(em_promocao=True, preco_promocional__isnull=False)        
        # Se uma loja for passada, filtramos o queryset existente
        if loja_nome:
            queryset = queryset.filter(loja__nome__icontains=loja_nome)
            
        return queryset """
