# inventory/views.py
from django.shortcuts import render, get_object_or_404, redirect
from .models import Inventory, ProductCategory, Product, Profile, InventoryMovement, SupportRequest, User
from django.db.models import F 
from .forms import InventoryForm, ProductForm, UserSignupForm, UserLoginForm, InventoryMovementForm, SupportRequestForm
from django.views import generic, View
from django.urls import reverse_lazy
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.core.mail import send_mail
from .tasks import send_telegram_message
from .notification_client import notification_client  # ← ДОБАВЛЕНО: импорт клиента уведомлений
from .fastapi_client import fastapi_client

def index(request):
    inventory_list = Inventory.objects.select_related('product').all()

    #Сортировка
    sort_param = request.GET.get('sort', 'product__name')
    
    sort_key = sort_param
    if sort_key.startswith('-'):
        sort_direction = '-'
        sort_field = sort_key[1:]
    else:
        sort_direction = ''
        sort_field = sort_key

    allowed_sort_fields = ['product__name', 'quantity_on_hand']
    
    if sort_field not in allowed_sort_fields:
        sort_field = 'product__name'
        sort_key = sort_field

    final_sort_key = f"{sort_direction}{sort_field}"

    #Фильтер
    filter_param = request.GET.get('filter')
    if filter_param:
        try:
            #ProductCategory.objects.get(id=filter_param)
            inventory_list = inventory_list.filter(product__category_id=filter_param)
        except:
            pass
    #Поиск
    search_field_param = request.GET.get('search_field')
    search_param = request.GET.get('q')

    if not search_param:
        search_param = ''

    if search_param != '':
        if search_field_param == 'SKU':
            inventory_list = inventory_list.filter(product__sku__icontains=search_param)
        elif search_field_param == 'name':
            inventory_list = inventory_list.filter(product__name__icontains=search_param)

    inventory_list = inventory_list.order_by(final_sort_key)

    #Пагинатор
    paginator = Paginator(inventory_list, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'search_param': search_param,
        'search_field_param': search_field_param,
        'inventory_list': page_obj,
        'current_sort_param': final_sort_key,
        'current_filter_param': filter_param,
        'categories': ProductCategory.objects.all()
    }

    return render(request, 'inventory/index.html', context)


def movements(request):
    movements_list = InventoryMovement.objects.all()
    return render(request, "movements/index.html", {"movements_list": movements_list})


def unprocessed_movements(request):
    movements_list = InventoryMovement.processed.all()
    return render(request, "movements/index.html", {"movements_list": movements_list})

@login_required
def my_movements(request):
    movements_list = InventoryMovement.objects.all()
    movements_list = movements_list.filter(user=request.user)
    return render(request, "movements/movements_my.html", {"movements_list": movements_list})

class InventoryMovementCreateView(SuccessMessageMixin, LoginRequiredMixin, generic.CreateView):
    model = InventoryMovement
    form_class = InventoryMovementForm
    template_name = 'movements/movement_create.html'
    success_message = "Движение успешно создано!"
    success_url = reverse_lazy('movements')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form) 
    
class ApplyMovementView(LoginRequiredMixin, View):
    def post(self, request, pk):

        movement = get_object_or_404(InventoryMovement, pk=pk)
        
        if movement.user != request.user:
            messages.error(request, "У вас нет прав для применения этого движения.")
            return redirect('movements')
        
        try:
            if movement.is_processed:
                messages.warning(request, "Это движение уже было применено ранее.")
            else:
                movement.apply_movements()
                messages.success(request, 
                    f"Движение '{movement.inventory_item.product.name}' успешно применено!")
        except Exception as e:
            messages.error(request, f"Ошибка при применении движения: {e}")
        
        return redirect('movements')

def product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    context = {
        'product' : product,
        }
    return render(request, 'product/index.html', context)

@login_required
def create_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Продукт успешно создан!')
            return redirect('add_inventory')
    else:
        form = ProductForm()
    return render(request, 'product/create_product.html', {'form': form})

@login_required
def add_inventory(request):
    if request.method == 'POST':
        form = InventoryForm(request.POST)
        if form.is_valid():
            inventory = form.save()
            messages.success(request, 'Товар добавлен в инвентарь!')
            return redirect('product', pk=inventory.product.id)
    else:
        form = InventoryForm()

    return render(request, 'product/add_inventory.html', {'form': form})

class ProductDeleteView(generic.DeleteView, LoginRequiredMixin):
    model = Product
    success_url = reverse_lazy('index')
    template_name = 'product/delete_product.html'

class ProductUpdateView(SuccessMessageMixin, generic.UpdateView, LoginRequiredMixin):
    model = Product
    fields = '__all__'
    template_name = 'product/update_product.html'
    success_message = "Данные продукта \"%(name)s\" были успешно обновлены!"
    def get_success_url(self):
        return reverse_lazy('product', kwargs={'pk': self.object.pk})

class UserProfileUpdate(SuccessMessageMixin, generic.UpdateView, LoginRequiredMixin):
    model = Profile
    fields = ['bio', 'avatar']
    template_name = 'user/edit_profile.html'
    success_message = "Ваш профиль успешно обновлен!"   
    success_url = reverse_lazy('home')
    def form_valid(self, form):
        return super().form_valid(form)
    def get_object(self):
        profile, created = Profile.objects.get_or_create(user=self.request.user)
        return profile

def user_signup(request):
    if request.method == "POST":
        form = UserSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            print(f"Пользователь {user.username} создан успешно!")
            
            # Телеграм уведомления
#            try:
#                send_telegram_message.delay(user.id)
#                print(f"Задача отправки в телеграм создана для пользователя {user.id}")
#            except Exception as e:
#                print(f"Ошибка отправки в телеграм: {e}")
            
            # Отправка события в FastAPI
            try:
                print(f"Отправка события в FastAPI для пользователя {user.username}")
                role = "user"
                if user.role == User.Role.ADMIN:
                    role = "admin"
                success = fastapi_client.send_event(
                    user.email,
                    role,
                    event_type="user_registered",
                    user_payload={
                        "username": user.username
                    }
                )
                
                if success:
                    print(f"Событие отправлено в FastAPI")
                else:
                    print(f"Событие не отправлено в FastAPI, но регистрация продолжается")
                    
            except Exception as e:
                print(f"Ошибка отправки события в FastAPI: {e}")
            
            # Микросервис уведомлений - БЕЗОПАСНАЯ ВЕРСИЯ
#            if user.email:
#                try:
#                    print(f"Попытка отправить email на {user.email}")
#                    success = notification_client.send_notification(
#                        to_email=user.email,
#                        template_key="welcome",
#                        payload={"username": user.username}
#                    )
#                    if success:
#                        print(f"Уведомление отправлено в микросервис")
#                    else:
#                        print(f"Уведомление не отправлено, но регистрация продолжается")
#                except Exception as e:
#                    print(f"Критическая ошибка отправки уведомления: {e}")
#            else:
#                print("У пользователя нет email, пропускаем отправку")
            
            messages.success(request, 'Регистрация завершена успешно! Теперь войдите!')
            return redirect("login")
        else:
            print(f"Ошибки формы: {form.errors}")
    else:
        form = UserSignupForm()
    return render(request, "user/signup.html", {"form": form})

def user_login(request):
    if request.method == "POST":
        form = UserLoginForm(data=request.POST or None)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, 'Вход выполнен успешно!')
                return redirect('home')
    else:
        form = UserLoginForm()
    return render(request, "user/login.html", {"form": form})

@login_required
def user_logout(request):
    logout(request)
    messages.success(request, 'Выход выполнен успешно!')
    return redirect('home')

def home(request):
    return render(request, 'user/home.html')

class CreateSupportRequestView(LoginRequiredMixin, generic.CreateView):
    model = SupportRequest
    form_class = SupportRequestForm
    template_name = 'support/create_request.html'
    success_url = reverse_lazy('my_requests')
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

class MySupportRequestsView(LoginRequiredMixin, generic.ListView):
    model = SupportRequest
    template_name = 'support/my_requests.html'
    context_object_name = 'requests'
    
    def get_queryset(self):
        return SupportRequest.objects.filter(user=self.request.user)

class AllSupportRequestsView(LoginRequiredMixin, generic.ListView):
    model = SupportRequest
    template_name = 'support/all_requests.html'
    context_object_name = 'requests'
    
    def get_queryset(self):
        if self.request.user.role == 'admin':
            return SupportRequest.objects.all()
        return SupportRequest.objects.none()

class RespondToRequestView(LoginRequiredMixin, generic.UpdateView):
    model = SupportRequest
    fields = ['status', 'admin_response']
    template_name = 'support/respond_request.html'
    success_url = reverse_lazy('all_requests')
    
    def get_queryset(self):
        if self.request.user.role == 'admin':
            return SupportRequest.objects.all()
        return SupportRequest.objects.none()
    
    def form_valid(self, form):
        if form.cleaned_data.get('admin_response'):
            send_mail(
                f'Ответ на вашу заявку: {self.object.subject}',
                form.cleaned_data['admin_response'],
                'support@example.com',
                [self.object.user.email],
            )
        return super().form_valid(form)