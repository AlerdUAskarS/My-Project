from django.contrib import admin
from .models import Product
from django import forms

admin.site.register(Product)

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'price', 'description', 'image']