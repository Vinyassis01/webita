from django.contrib.admin import ListFilter
from django.shortcuts import render, redirect, get_object_or_404
from produtos.models import Loja, Produto
from .models import Usuarios, Produtos_Admin
from django.views.generic import ListView, View
from .forms import CustomLoginForm, ToggleDestaqueForm, TogglePromocaoForm, SetPrecoPromocionalForm, AplicarPromocaoPrecoForm, AdminLojaLoginForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.db.models import Q


class AdminView(ListView):
    model = Produto
    template_name = 'admin_lojas/base.html'
    context_object_name = 'produtos_admin'

    def get_queryset(self):
        nome = self.request.GET.get('nome')
        if nome:
            queryset = Produto.objects.filter(nome__icontains=nome)
            return queryset
        return Produto.objects.all()


class AdminHomeView(ListView):
    model = Produto
    template_name = 'admin_lojas/produtos.html'
    context_object_name = 'produtos'
    paginate_by = 20

    def get_queryset(self):
        queryset = Produto.objects.prefetch_related('produtos_admin').all()
        
        # Filtrar pela loja do usuário logado
        loja_id = self.request.session.get('loja_id')
        if loja_id:
            queryset = queryset.filter(loja_id=loja_id)
        
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(nome__icontains=search) | Q(loja__nome__icontains=search)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search'] = self.request.GET.get('search', '')
        # Adicionar info da loja logada ao contexto
        loja_id = self.request.session.get('loja_id')
        if loja_id:
            try:
                context['loja_atual'] = Loja.objects.get(id=loja_id)
            except Loja.DoesNotExist:
                pass
        return context


def logout_view(request):
    request.session.flush()
    return redirect('admin_login')


def admin_loja_login(request):
    """View de login que verifica usuário, loja e senha, e redireciona para home_admin filtrando pela loja."""
    if 'usuario_id' in request.session and 'loja_id' in request.session:
        return redirect('home_admin')

    if request.method == 'POST':
        form = AdminLojaLoginForm(request.POST)
        if form.is_valid():
            nome_digitado = form.cleaned_data.get('nome')
            loja_selecionada = form.cleaned_data.get('loja')
            senha_digitada = form.cleaned_data.get('senha')

            usuario = Usuarios.objects.filter(
                nome=nome_digitado, 
                senha=senha_digitada, 
                loja=loja_selecionada
            ).first()

            if usuario is not None:
                request.session['usuario_id'] = usuario.id
                request.session['usuario_nome'] = usuario.nome
                request.session['permissao_level'] = usuario.permissao_level
                request.session['loja_id'] = loja_selecionada.id
                request.session['loja_nome'] = loja_selecionada.nome
                return redirect('home_admin')
            else:
                form.add_error(None, "Usuário, loja ou senha incorretos.")
    else:
        form = AdminLojaLoginForm()

    return render(request, 'admin_lojas/admin_loja_login.html', {'form': form})


class DashboardAdminView(ListView):
    model = Usuarios
    template_name = 'busca_usuarios.html'
    context_object_name = 'usuarios_encontrados'

    def get_queryset(self):
        queryset = super().get_queryset()
        nome_parametro = self.request.GET.get('nome_busca')
        if nome_parametro:
            queryset = queryset.filter(nome__icontains=nome_parametro)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['valor_pesquisado'] = self.request.GET.get('nome_busca', '')
        return context


class ProdutosAdminListView(ListView):
    model = Produto
    template_name = 'admin_lojas/produtos.html'
    context_object_name = 'produtos'
    paginate_by = 20

    def get_queryset(self):
        queryset = Produto.objects.prefetch_related('produtos_admin').all()
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(nome__icontains=search) | Q(loja__nome__icontains=search)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search'] = self.request.GET.get('search', '')
        return context


class ToggleDestaqueView(View):
    def get(self, request, produto_id):
        produto = get_object_or_404(Produto, id=produto_id)
        admin_obj, created = Produtos_Admin.objects.get_or_create(produto_id=produto_id)
        return render(request, 'admin_lojas/toggle_destaque.html', {
            'produto': produto,
            'admin_obj': admin_obj,
        })

    def post(self, request, produto_id):
        form = ToggleDestaqueForm(request.POST)
        if form.is_valid():
            admin_obj, created = Produtos_Admin.objects.get_or_create(produto_id=produto_id)
            admin_obj.destaque = not admin_obj.destaque
            admin_obj.save(update_fields=['destaque'])
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'destaque': admin_obj.destaque})
        return redirect('admin_produtos')


class TogglePromocaoView(View):
    def get(self, request, produto_id):
        produto = get_object_or_404(Produto, id=produto_id)
        admin_obj, created = Produtos_Admin.objects.get_or_create(produto_id=produto_id)
        return render(request, 'admin_lojas/toggle_promocao.html', {
            'produto': produto,
            'admin_obj': admin_obj,
        })

    def post(self, request, produto_id):
        form = TogglePromocaoForm(request.POST)
        if form.is_valid():
            admin_obj, created = Produtos_Admin.objects.get_or_create(produto_id=produto_id)
            admin_obj.promoção = not admin_obj.promoção
            admin_obj.save(update_fields=['promoção'])
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'promocao': admin_obj.promoção})
        return redirect('admin_produtos')


class SetPrecoPromocionalView(View):
    def get(self, request, produto_id):
        produto = get_object_or_404(Produto, id=produto_id)
        admin_obj, created = Produtos_Admin.objects.get_or_create(produto_id=produto_id)
        return render(request, 'admin_lojas/set_preco_promocional.html', {
            'produto': produto,
            'admin_obj': admin_obj,
        })

    def post(self, request, produto_id):
        form = SetPrecoPromocionalForm(request.POST)
        if form.is_valid():
            admin_obj, created = Produtos_Admin.objects.get_or_create(produto_id=produto_id)
            preco = form.cleaned_data['preco_promocional']
            admin_obj.preço_promocional = preco
            admin_obj.save(update_fields=['preço_promocional'])
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'preco_promocional': str(admin_obj.preço_promocional)})
        return redirect('admin_produtos')


class AplicarPromocaoPrecoView(View):
    def get(self, request, produto_id):
        produto = get_object_or_404(Produto, id=produto_id)
        admin_obj = get_object_or_404(Produtos_Admin, produto_id=produto_id)
        return render(request, 'admin_lojas/aplicar_promocao.html', {
            'produto': produto,
            'admin_obj': admin_obj,
        })

    def post(self, request, produto_id):
        form = AplicarPromocaoPrecoForm(request.POST)
        if form.is_valid():
            admin_obj = get_object_or_404(Produtos_Admin, produto_id=produto_id)
            produto = admin_obj.produto
            if admin_obj.preço_promocional is not None:
                produto.preco = admin_obj.preço_promocional
                produto.save(update_fields=['preco'])
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'preco': str(produto.preco), 'aplicado': True})
        return redirect('admin_produtos')


class PromocoesAdminView(ListView):
    model = Produtos_Admin
    template_name = 'admin_lojas/promoções.html'
    context_object_name = 'promocoes'

    def get_queryset(self):
        return Produtos_Admin.objects.select_related('produto', 'produto__loja').filter(promoção=True)


class VendasAdminView(ListView):
    model = Loja
    template_name = 'admin_lojas/vendas.html'
    context_object_name = 'admin-vendas'

    def get_queryset(self):
        return super().get_queryset()


class UsuariosAdminView(ListView):
    model = Usuarios
    template_name = 'admin_lojas/usuarios.html'
    context_object_name = 'admin-usuarios'

    def get_queryset(self):
        return Usuarios.objects.select_related('loja').all()


def login_view(request):
    if 'usuario_id' in request.session:
        return redirecionar_por_permissao(request.session.get('permissao_level'))

    if request.method == 'POST':
        form = CustomLoginForm(request.POST)
        if form.is_valid():
            nome_digitado = form.cleaned_data.get('nome')
            senha_digitada = form.cleaned_data.get('senha')

            usuario = Usuarios.objects.filter(nome=nome_digitado, senha=senha_digitada).first()

            if usuario is not None:
                request.session['usuario_id'] = usuario.id
                request.session['usuario_nome'] = usuario.nome
                request.session['permissao_level'] = usuario.permissao_level
                return redirecionar_por_permissao(usuario.permissao_level)
            else:
                form.add_error(None, "Usuário ou senha incorretos.")
    else:
        form = CustomLoginForm()

    return render(request, 'admin_lojas/login.html', {'form': form})


def redirecionar_por_permissao(level):
    if level == 1:
        return redirect('home_admin')
    elif level == 2:
        return redirect('home_admin')
    elif level == 3:
        return redirect('home_admin')
    return redirect('login')


def admin_level_1_view(request):
    if 'usuario_id' not in request.session or request.session.get('permissao_level') != 1:
        return redirect('login')
    return render(request, 'admin_level_1.html')