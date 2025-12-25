from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import Product, Shipment

class OrderCreateForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, label="Quantité")
    customer_name = forms.CharField(max_length=120, label="Votre nom")
    customer_phone = forms.CharField(max_length=40, label="Téléphone")

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "description", "price", "stock", "image"]

class ShipmentForm(forms.ModelForm):
    class Meta:
        model = Shipment
        fields = ["name", "image", "unit_price", "quantity"]

class StaffLoginForm(AuthenticationForm):
    username = forms.CharField(label="Nom d’utilisateur")
    password = forms.CharField(label="Mot de passe", widget=forms.PasswordInput)
