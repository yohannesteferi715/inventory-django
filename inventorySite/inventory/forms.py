from django import forms
from .models import InvenotryItem,Category
from django.contrib.auth.models import User 
from django.contrib.auth.forms import UserCreationForm
class UserRegisterForm(UserCreationForm):
    
    email=forms.EmailField()
    class Meta:
        model=User
        fields=['username','email','password1','password2']
class InvenotryItemForm(forms.ModelForm):
    category = forms.ModelChoiceField(queryset=Category.objects.all(), initial=0)

    
    class Meta:
        model=InvenotryItem
        fields=['name','quantity','category','low_stock_threshold']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Item name'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Quantity', 'min': '0'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'low_stock_threshold': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Low stock alert threshold', 'min': '0'}),
        }
