from django import forms
from produtos.models import Loja

class CustomLoginForm(forms.Form):
    nome = forms.CharField(
        max_length=12, 
        widget=forms.TextInput(attrs={'placeholder': 'Nome do usuário'})
    )
    senha = forms.CharField(
        max_length=8, 
        widget=forms.PasswordInput(attrs={'placeholder': 'Senha'})
    )

class AdminLojaLoginForm(forms.Form):
    """Formulário de login com seleção de loja para o painel admin."""
    nome = forms.CharField(
        max_length=12,
        widget=forms.TextInput(attrs={'placeholder': 'Nome do usuário', 'class': 'form-input'})
    )
    loja = forms.ModelChoiceField(
        queryset=Loja.objects.all(),
        empty_label="Selecione a loja",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    senha = forms.CharField(
        max_length=8,
        widget=forms.PasswordInput(attrs={'placeholder': 'Senha', 'class': 'form-input'})
    )

class ToggleDestaqueForm(forms.Form):
    """Form for toggling product destaque (highlight)."""
    produto_id = forms.IntegerField(widget=forms.HiddenInput())

class TogglePromocaoForm(forms.Form):
    """Form for toggling product promotion status."""
    produto_id = forms.IntegerField(widget=forms.HiddenInput())

class SetPrecoPromocionalForm(forms.Form):
    """Form for setting a promotional price for a product."""
    produto_id = forms.IntegerField(widget=forms.HiddenInput())
    preco_promocional = forms.DecimalField(
        label="Preço Promocional (R$)",
        widget=forms.NumberInput(attrs={'step': '0.01', 'min': '0'}),
        decimal_places=2,
        max_digits=10
    )

class AplicarPromocaoPrecoForm(forms.Form):
    """Form for applying the promotional price to the product."""
    produto_id = forms.IntegerField(widget=forms.HiddenInput())