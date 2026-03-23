from django.test import TestCase, Client
from django.urls import reverse
from django.core.exceptions import ValidationError
from inventory.models import (
    User, Profile, ProductCategory, Product, Inventory, 
    InventoryMovement, SupportRequest
)
from django.utils import timezone

class BaseModelTest(TestCase):
    """Базовый класс для тестов моделей с общими данными"""
    
    def setUp(self):
        # Создаем пользователей
        self.employee_user = User.objects.create_user(
            username='employee',
            password='testpass123',
            role=User.Role.EMPLOYEE
        )
        
        self.admin_user = User.objects.create_user(
            username='admin',
            password='adminpass123',
            role=User.Role.ADMIN
        )
        
        # Создаем категорию
        self.category = ProductCategory.objects.create(
            name='Test Category',
            description='Test Description'
        )
        
        # Создаем продукт
        self.product = Product.objects.create(
            name='Test Product',
            description='Test Description',
            sku='TEST123',
            category=self.category,
            unit_of_measure='шт'
        )
        
        # Создаем инвентарную запись
        self.inventory = Inventory.objects.create(
            product=self.product,
            quantity_on_hand=100,
            reorder_level=10
        )

class UserModelTest(BaseModelTest):
    def test_user_creation(self):
        """Тест создания пользователя"""
        self.assertEqual(self.employee_user.username, 'employee')
        self.assertEqual(self.employee_user.role, User.Role.EMPLOYEE)
        self.assertTrue(self.employee_user.check_password('testpass123'))
        
        self.assertEqual(self.admin_user.username, 'admin')
        self.assertEqual(self.admin_user.role, User.Role.ADMIN)
    
    def test_user_profile_autocreation(self):
        """Тест автоматического создания профиля при создании пользователя"""
        # Проверяем профиль employee
        self.assertTrue(hasattr(self.employee_user, 'profile'))
        self.assertIsInstance(self.employee_user.profile, Profile)
        self.assertEqual(self.employee_user.profile.user, self.employee_user)
        self.assertIsNone(self.employee_user.profile.bio)
        self.assertFalse(bool(self.employee_user.profile.avatar))
        
        # Проверяем профиль admin
        self.assertTrue(hasattr(self.admin_user, 'profile'))
        self.assertEqual(self.admin_user.profile.user, self.admin_user)
        self.assertIsNone(self.employee_user.profile.bio)
        self.assertFalse(bool(self.employee_user.profile.avatar))

class ProductCategoryModelTest(BaseModelTest):
    def test_category_creation(self):
        """Тест создания категории продукта"""
        self.assertEqual(self.category.name, 'Test Category')
        self.assertEqual(self.category.description, 'Test Description')

class ProductModelTest(BaseModelTest):
    def test_product_creation(self):
        """Тест создания продукта"""
        self.assertEqual(self.product.name, 'Test Product')
        self.assertEqual(self.product.sku, 'TEST123')
        self.assertEqual(self.product.category, self.category)
        self.assertEqual(self.product.unit_of_measure, 'шт')

class InventoryModelTest(BaseModelTest):
    def test_inventory_creation(self):
        """Тест создания инвентарной записи"""
        self.assertEqual(self.inventory.product, self.product)
        self.assertEqual(self.inventory.quantity_on_hand, 100)
        self.assertEqual(self.inventory.reorder_level, 10)

class InventoryMovementModelTest(BaseModelTest):
    def test_movement_creation(self):
        """Тест создания движения инвентаря"""
        movement = InventoryMovement.objects.create(
            inventory_item=self.inventory,
            movement_type=InventoryMovement.MovementType.INCOME,
            quantity_change=50,
            user=self.employee_user
        )
        
        self.assertEqual(movement.inventory_item, self.inventory)
        self.assertEqual(movement.movement_type, InventoryMovement.MovementType.INCOME)
        self.assertEqual(movement.quantity_change, 50)
        self.assertEqual(movement.user, self.employee_user)
        self.assertFalse(movement.is_processed)
    
    def test_apply_income_movement(self):
        """Тест применения движения поступления"""
        movement = InventoryMovement.objects.create(
            inventory_item=self.inventory,
            movement_type=InventoryMovement.MovementType.INCOME,
            quantity_change=50,
            user=self.employee_user
        )
        
        initial_quantity = self.inventory.quantity_on_hand
        movement.apply_movements()
        
        self.inventory.refresh_from_db()
        self.assertEqual(self.inventory.quantity_on_hand, initial_quantity + 50)
        self.assertTrue(movement.is_processed)
    
    def test_apply_sale_movement_success(self):
        """Тест успешного применения движения продажи"""
        movement = InventoryMovement.objects.create(
            inventory_item=self.inventory,
            movement_type=InventoryMovement.MovementType.SALE,
            quantity_change=30,
            user=self.employee_user
        )
        
        initial_quantity = self.inventory.quantity_on_hand
        movement.apply_movements()
        
        self.inventory.refresh_from_db()
        self.assertEqual(self.inventory.quantity_on_hand, initial_quantity - 30)
        self.assertTrue(movement.is_processed)
    
    def test_apply_return_movement(self):
        """Тест применения движения возврата"""
        movement = InventoryMovement.objects.create(
            inventory_item=self.inventory,
            movement_type=InventoryMovement.MovementType.RETURN,
            quantity_change=20,
            user=self.employee_user
        )
        
        initial_quantity = self.inventory.quantity_on_hand
        movement.apply_movements()
        
        self.inventory.refresh_from_db()
        self.assertEqual(self.inventory.quantity_on_hand, initial_quantity + 20)
        self.assertTrue(movement.is_processed)
    
    def test_apply_write_off_movement(self):
        """Тест применения движения списания"""
        movement = InventoryMovement.objects.create(
            inventory_item=self.inventory,
            movement_type=InventoryMovement.MovementType.WRITE_OFF,
            quantity_change=10,
            user=self.employee_user
        )
        
        initial_quantity = self.inventory.quantity_on_hand
        movement.apply_movements()
        
        self.inventory.refresh_from_db()
        self.assertEqual(self.inventory.quantity_on_hand, initial_quantity - 10)
        self.assertTrue(movement.is_processed)
    
    def test_apply_sale_movement_insufficient_stock(self):
        """Тест применения движения продажи с недостаточным количеством"""
        movement = InventoryMovement.objects.create(
            inventory_item=self.inventory,
            movement_type=InventoryMovement.MovementType.SALE,
            quantity_change=150,  # Больше чем есть в наличии
            user=self.employee_user
        )
        
        with self.assertRaises(ValidationError):
            movement.apply_movements()
        
        self.inventory.refresh_from_db()
        self.assertFalse(movement.is_processed)
    
    def test_apply_already_processed_movement(self):
        """Тест применения уже обработанного движения"""
        movement = InventoryMovement.objects.create(
            inventory_item=self.inventory,
            movement_type=InventoryMovement.MovementType.INCOME,
            quantity_change=50,
            user=self.employee_user,
            is_processed=True
        )
        
        with self.assertRaises(ValidationError):
            movement.apply_movements()

class SupportRequestModelTest(BaseModelTest):
    def test_support_request_creation(self):
        """Тест создания заявки поддержки"""
        support_request = SupportRequest.objects.create(
            user=self.employee_user,
            subject='Test Subject',
            message='Test Message'
        )
        
        self.assertEqual(support_request.user, self.employee_user)
        self.assertEqual(support_request.subject, 'Test Subject')
        self.assertEqual(support_request.message, 'Test Message')
        self.assertEqual(support_request.status, 'new')
        self.assertEqual(support_request.admin_response, '')
    
    def test_support_request_status_choices(self):
        """Тест различных статусов заявки поддержки"""
        support_request = SupportRequest.objects.create(
            user=self.employee_user,
            subject='Test Subject',
            message='Test Message',
            status='in_progress'
        )
        
        self.assertEqual(support_request.status, 'in_progress')
        
        support_request.status = 'completed'
        support_request.save()
        
        support_request.refresh_from_db()
        self.assertEqual(support_request.status, 'completed')

class ProcessedMovementManagerTest(BaseModelTest):
    """Тесты кастомного менеджера для необработанных движений"""
    
    def test_processed_manager_returns_only_unprocessed(self):
        """Тест кастомного менеджера для необработанных движений"""
        # Создаем обработанное и необработанное движения
        processed_movement = InventoryMovement.objects.create(
            inventory_item=self.inventory,
            movement_type=InventoryMovement.MovementType.INCOME,
            quantity_change=10,
            user=self.employee_user,
            is_processed=True
        )
        
        unprocessed_movement = InventoryMovement.objects.create(
            inventory_item=self.inventory,
            movement_type=InventoryMovement.MovementType.INCOME,
            quantity_change=20,
            user=self.employee_user,
            is_processed=False
        )
        
        # Проверяем стандартный менеджер
        all_movements = InventoryMovement.objects.all()
        self.assertEqual(all_movements.count(), 2)
        
        # Проверяем кастомный менеджер
        unprocessed_movements = InventoryMovement.processed.all()
        self.assertEqual(unprocessed_movements.count(), 1)
        self.assertEqual(unprocessed_movements.first(), unprocessed_movement)
        self.assertFalse(unprocessed_movements.first().is_processed)

class ViewTests(BaseModelTest):
    """Тесты view-функций"""
    
    def setUp(self):
        super().setUp()
        self.client = Client()
    
    def test_public_views_200(self):
        """Тест публичных страниц (код 200)"""
        public_urls = [
            ('index', 'inventory/index.html'),
            ('home', 'user/home.html'),
            ('login', 'user/login.html'),
            ('signup', 'user/signup.html'),
            ('movements', 'movements/index.html'),
        ]
        
        for url_name, template in public_urls:
            with self.subTest(url=url_name):
                response = self.client.get(reverse(url_name))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template)
    
    def test_protected_views_redirect_anonymous(self):
        """Тест редиректа для анонимных пользователей (код 302)"""
        # Тестируем только простые защищенные URL, которые не требуют сложной логики
        simple_protected_urls = [
            'my_movements',
            'movements_create', 
            'create_product',
            'add_inventory',
            'create_support',
            'my_requests',
            'all_requests',
        ]
        
        for url_name in simple_protected_urls:
            with self.subTest(url=url_name):
                response = self.client.get(reverse(url_name))
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.url.startswith('/inventory/login/'))
    
    def test_authenticated_views_200(self):
        """Тест защищенных страниц для авторизованных пользователей (код 200)"""
        self.client.login(username='employee', password='testpass123')
        
        authenticated_urls = [
            ('my_movements', 'movements/movements_my.html'),
            ('movements_create', 'movements/movement_create.html'),
            ('create_product', 'product/create_product.html'),
            ('add_inventory', 'product/add_inventory.html'),
            ('edit_profile', 'user/edit_profile.html'),
            ('create_support', 'support/create_request.html'),
            ('my_requests', 'support/my_requests.html'),
        ]
        
        for url_name, template in authenticated_urls:
            with self.subTest(url=url_name):
                response = self.client.get(reverse(url_name))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template)
