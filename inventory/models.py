from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from .validators import validate_past_date, validate_more_zero
from django.core.validators import FileExtensionValidator
from django.contrib.auth.models import AbstractUser
from django.db.models.signals import post_save
from django.dispatch import receiver


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'admin', 'Администратор'
        EMPLOYEE = 'employee', 'Сотрудник'

    role = models.CharField(
        max_length=50,
        choices=Role.choices,
        default=Role.EMPLOYEE,
        verbose_name="Роль"
    )
    
    username = models.CharField(
        max_length=255,
        unique=True,
        verbose_name="Имя пользователя"
    )

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

class ProductCategory(models.Model):
    name = models.CharField(max_length=255, verbose_name="Название категории")
    description = models.TextField(blank=True, null=True, verbose_name="Описание")

    def __str__(self):
        return self.name

def product_image_path(instance, filename):
    return f'products/product_{instance.sku}/{filename}'

def product_file_path(instance, filename):
    return f'files/product_{instance.sku}/{filename}'

def user_avatar_path(instance, filename):
    return f'avatars/user_{instance.user.id}/{filename}'


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name="Пользователь"
    )
    bio = models.TextField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name="Биография",
        help_text="Расскажите о себе"
    )
    avatar = models.ImageField(
        upload_to=user_avatar_path,
        verbose_name='Аватар',
        blank=True,
        null=True,
        help_text='Загрузите ваш аватар',
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'gif'])]
    )

    def __str__(self):
        return f"Профиль {self.user.username}"
    
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

class Product(models.Model):
    name = models.CharField(max_length=255, verbose_name="Название товара")
    description = models.TextField(blank=True, null=True, verbose_name="Описание")
    sku = models.CharField(max_length=100, unique=True, verbose_name="Артикул (SKU)")
    category = models.ForeignKey(
        ProductCategory,
        on_delete=models.CASCADE,
        related_name='products',
        verbose_name="Категория"
    )
    unit_of_measure = models.CharField(
        max_length=50,
        verbose_name="Единица измерения",
        help_text="Например: шт, кг, литр"
    )

    image = models.ImageField(
        upload_to=product_image_path,
        verbose_name='Изображение товара',
        blank=True,
        null=True,
    )

    document = models.FileField(
        upload_to=product_file_path,
        verbose_name='Документация',
        blank=True,
        null=True,
        help_text='Загрузите PDF или DOC файл с инструкцией',
        validators=[FileExtensionValidator( ['pdf', 'doc'] ) ]
    )

    def __str__(self):
        return f"{self.name} (SKU: {self.sku})"

class Inventory(models.Model):
    product = models.OneToOneField(
        Product,
        on_delete=models.CASCADE,
        related_name='inventory',
        verbose_name="Товар"
    )
    quantity_on_hand = models.IntegerField(
        default=0,
        verbose_name="Количество на складе",
        help_text="Текущее количество товара",
        validators=[validate_more_zero]
    )
    reorder_level = models.IntegerField(
        blank=True,
        null=True,
        verbose_name="Минимальный уровень для заказа",
        help_text="Уровень, при достижении которого нужно заказать товар",
        validators=[validate_more_zero]
    )
    last_counted_at = models.DateTimeField(
        blank=True,
        null=True,
        validators=[validate_past_date],
        verbose_name="Дата последней инвентаризации"
    )

    def __str__(self):
        return f"{self.product.name}: {self.quantity_on_hand} {self.product.unit_of_measure}"

class ProcessedMovementManager(models.Manager):  
    def get_queryset(self):
        return super().get_queryset().filter(is_processed=False)

class InventoryMovement(models.Model):
    class MovementType(models.TextChoices):
        INCOME = 'поступление', 'Поступление'
        SALE = 'продажа', 'Продажа'
        WRITE_OFF = 'списание', 'Списание'
        RETURN = 'возврат', 'Возврат'

    inventory_item = models.ForeignKey(
        Inventory,
        on_delete=models.CASCADE,
        related_name='movements',
        verbose_name="Позиция инвентаря"
    )
    movement_type = models.CharField(
        max_length=50,
        choices=MovementType.choices,
        verbose_name="Тип движения"
    )
    quantity_change = models.IntegerField(
        verbose_name="Изменение количества",
        validators=[validate_more_zero],
        help_text="Положительное количество ( больше 0)"
    )
    movement_date = models.DateTimeField(
        default=timezone.now,
        validators=[validate_past_date],
        verbose_name="Дата движения"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='inventory_movements',
        verbose_name="Исполнитель"
    )

    is_processed = models.BooleanField(default=False, editable=False, verbose_name="Обработано")

    notes = models.TextField(blank=True, null=True, verbose_name="Примечания")

    def __str__(self):
        return (f"{self.movement_type} - {self.inventory_item.product.name}: "
                f"{self.quantity_change} ({self.movement_date.strftime('%Y-%m-%d %H:%M')})")
    
    objects = models.Manager()

    processed = ProcessedMovementManager()

    def apply_movements(self):
        if(self.is_processed):
            raise ValidationError('Движение "%s" ужепроизведено' % self)
        if self.movement_type in [self.MovementType.INCOME, self.MovementType.RETURN]:
            self.inventory_item.quantity_on_hand += self.quantity_change
            self.inventory_item.last_counted_at = timezone.now()
            self.movement_date = timezone.now()
            self.is_processed = True
            self.save()
            self.inventory_item.save()
        if self.movement_type in [self.MovementType.SALE, self.MovementType.WRITE_OFF]:
            if(self.quantity_change < self.inventory_item.quantity_on_hand):
                self.inventory_item.quantity_on_hand -= self.quantity_change
                self.inventory_item.last_counted_at = timezone.now()
                self.movement_date = timezone.now()
                self.is_processed = True
                self.save()
                self.inventory_item.save()
            else:
                raise ValidationError('Недостаточно товара "%s" на складе. ' \
                'Текущий остаток: %s, ' \
                'попытка списать/продать: %s.' 
                % (self.inventory_item.product.name, self.inventory_item.quantity_on_hand, self.quantity_change))
            
class SupportRequest(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('in_progress', 'В обработке'),
        ('completed', 'Завершена'),
    ]

    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        verbose_name="Пользователь"
    )
    subject = models.CharField(max_length=200, verbose_name="Тема")
    message = models.TextField(verbose_name="Сообщение")
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='new',
        verbose_name="Статус"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    admin_response = models.TextField(blank=True, verbose_name="Ответ администратора")

    def __str__(self):
        return f"Заявка #{self.id} от {self.user.username}"