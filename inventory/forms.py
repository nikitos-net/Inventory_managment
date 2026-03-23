from django import forms
from .models import Product, Inventory, User, InventoryMovement, SupportRequest
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

class InventoryForm(forms.ModelForm):
    class Meta:
        model = Inventory
        fields = ['product', 'quantity_on_hand', 'reorder_level', 'last_counted_at']

class InventoryMovementForm(forms.ModelForm):
    class Meta:
        model = InventoryMovement
        fields = ['inventory_item', 'movement_type', 'quantity_change', 'notes']
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'sku', 'category', 'unit_of_measure', 'image', 'document']

class UserSignupForm(UserCreationForm):
    role = forms.ChoiceField(
        choices=User.Role.choices,
        initial=User.Role.EMPLOYEE,
        label="Роль"
    )

    class Meta:
        model = User
        fields = ['username', 'role', 'email', 'password1', 'password2']

class UserLoginForm(AuthenticationForm):
    username = forms.CharField(label='Имя пользователя')
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)

class SupportRequestForm(forms.ModelForm):
    class Meta:
        model = SupportRequest
        fields = ['subject', 'message']
        widgets = {
            'subject': forms.TextInput(attrs={'placeholder': 'Тема сообщения'}),
            'message': forms.Textarea(attrs={
                'placeholder': 'Опишите вашу проблему или вопрос'
            }),
        }