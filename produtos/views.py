from django.contrib.admin import ListFilter
from django.shortcuts import render
from produtos.models import Loja, Produto
from django.views.generic import ListView
import json
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views import View
from django.http import JsonResponse
from django.shortcuts import redirect

# view para a home 
# modificar o template da home para mostrar os valores dos itens
class HomeView(ListView):  # ok
    model = Produto
    template_name = 'produtos/home.html'
    context_object_name = 'home'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # 1. Consulta: todos os setores distintos de loja
        setores = Loja.objects.values_list('setor', flat=True).distinct()

        estrutura_setores = []

        for setor in setores:
            # 2. Consulta: 5 lojas aleatórias deste setor
            lojas_setor = Loja.objects.filter(setor=setor).order_by('?')[:5]

            lojas_data = []
            for loja in lojas_setor:
                # 3. Consulta: 5 produtos aleatórios desta loja
                produtos_loja = Produto.objects.filter(loja=loja).order_by('?')[:5]
                lojas_data.append({
                    'loja': loja,
                    'produtos': produtos_loja,
                })

            estrutura_setores.append({
                'setor': setor,
                'lojas': lojas_data,
            })

        context['setores_estrutura'] = estrutura_setores
        context['home'] = estrutura_setores
        return context


# lista as lojas por setores
# base para o nav da home
# implemetar buscas parciais 
class SetorView(ListView):  # ok
    model = Produto
    template_name = 'produtos/setores.html'
    context_object_name = 'setores'

    def get(self, request, *args, **kwargs):
        self.setor = request.GET.get('setor')
        if not self.setor:
            return redirect('home')

        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        queryset = Loja.objects.filter(setor__iexact=self.setor).order_by('setor')
        return queryset


# lista lojas especificas (pesquisa)
# implementar buscas parciais e sem case sensitive
class LojaView(ListView): # ok 
    model = Produto
    template_name = 'produtos/lojas.html'
    context_object_name = 'lojas'

    def get(self, request, *args, **kwargs):
        self.loja = request.GET.get('lojas')
        if not self.loja:
            return redirect('home')
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        queryset = Produto.objects.filter(loja__nome__iexact=self.loja).order_by('nome')
        return queryset


# lista produto especifico
# implementar busca parcial e sem case sensitive
class ProdutoView(ListView):
    model = Produto
    template_name = "produtos/produtos.html"
    context_object_name = "produtos"

    def get (self, request, *args, **kwargs):
        self.nome = request.GET.get('produtos')
        if not self.nome:
            return redirect('home')
        return  super().get(request, *args, **kwargs)

    def get_queryset(self):
        # nome do produto no model Produto
        queryset = Produto.objects.filter(nome__iexact=self.nome)
        return queryset

# view basica so para povoar o DB para teste do MVP
# Isenta a classe inteira da verificação de CSRF para o script externo conseguir postar
@method_decorator(csrf_exempt, name='dispatch')
class PovoarBancoAPIView(View):
    
    def post(self, request, *args, **kwargs):
        try:
            dados = json.loads(request.body)

            # Garante que 'dados' seja uma lista, mesmo se o usuário enviar apenas uma loja fora de uma lista
            if not isinstance(dados, list):
                dados = [dados]
                
            resumo_processamento = []
            
            # Percorre cada loja enviada na lista
            for loja_dados in dados:
                # 1. Cria ou recupera a Loja
                loja, criada = Loja.objects.get_or_create(
                    nome=loja_dados.get('nome_loja'),
                    setor=loja_dados.get('setor_loja')
                )

                produtos_criados = 0
                # 2. Cria os produtos vinculados a esta loja
                for prod_dados in loja_dados.get('produtos', []):
                    Produto.objects.create(
                        loja=loja,
                        nome=prod_dados.get('nome'),
                        unidade=prod_dados.get('unidade', 'unidade'),
                        preco=prod_dados.get('preco'),
                    )
                    produtos_criados += 1
                
                resumo_processamento.append({
                    'loja': loja.nome,
                    'setor': loja.setor,
                    'loja_criada_agora': criada,
                    'produtos_inseridos': produtos_criados
                })

            return JsonResponse({
                'sucesso': True,
                'processado': resumo_processamento
            }, status=201)
            
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            return JsonResponse({'erro': f'Dados inválidos: {str(e)}'}, status=400)


# view para armazenar os itens do carrinho
class CarrinhoView(ListView):
    pass

# view para consultar os itens do carrinho e calcular o total
class PagamentoView(ListView):
    pass

# modifica e insere novos produtos pelo admin da loja
class AdminLojaView():
    pass