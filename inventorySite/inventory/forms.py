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
        fields=['name','quantity','category']
