"""
URL configuration for webita project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from produtos.views import LojaView, SetorView, PovoarBancoAPIView ,HomeView
from produtos.views import  ProdutoView
from admin_lojas.views import (
    AdminView, login_view, AdminHomeView, logout_view,
    DashboardAdminView, PromocoesAdminView,
    VendasAdminView, UsuariosAdminView,
    ProdutosAdminListView, ToggleDestaqueView, TogglePromocaoView,
    SetPrecoPromocionalView, AplicarPromocaoPrecoView,
    admin_loja_login
)

app_name = 'painel_admin' # Namespace do seu app


urlpatterns = [
    path('admin/', admin.site.urls),
    path('lojas/', LojaView.as_view(), name='lojas'),
    path('', HomeView.as_view(), name='home'),
    path('loja-admin/', AdminHomeView.as_view(), name='home_admin'),
    path('admin-login/', admin_loja_login, name='admin_login'),
    path('setores/', SetorView.as_view(), name='setores'),
    path('admin_dashboard/', DashboardAdminView.as_view(), name='admin_dashboard'),
    path('admin_produtos/', ProdutosAdminListView.as_view(), name='admin_produtos'),
    path('admin_produtos/<int:produto_id>/toggle-destaque/', ToggleDestaqueView.as_view(), name='toggle_destaque'),
    path('admin_produtos/<int:produto_id>/toggle-promocao/', TogglePromocaoView.as_view(), name='toggle_promocao'),
    path('admin_produtos/<int:produto_id>/set-preco-promocional/', SetPrecoPromocionalView.as_view(), name='set_preco_promocional'),
    path('admin_produtos/<int:produto_id>/aplicar-promocao/', AplicarPromocaoPrecoView.as_view(), name='aplicar_promocao'),
    path('admin_promocoes/', PromocoesAdminView.as_view(), name='admin_promoções'),
    path('admin_vendas/', VendasAdminView.as_view(), name='admin_vendas'),
    path('admin_usuarios/', UsuariosAdminView.as_view(), name='admin_usuarios'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('produtos/', ProdutoView.as_view(), name='produtos'),
    path('api/povoar/', PovoarBancoAPIView.as_view(), name='api_povoar'),
]
