from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Avg


class User(AbstractUser):
    """Custom user — email used as the display identifier."""
    email = models.EmailField('Email', unique=True)

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.get_full_name() or self.username


class Profile(models.Model):
    class Role(models.TextChoices):
        CUSTOMER = 'customer', 'Заказчик'
        EXECUTOR = 'executor', 'Исполнитель'

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    role = models.CharField('Роль', max_length=10, choices=Role.choices, default=Role.CUSTOMER)
    is_verified = models.BooleanField('Верифицирован', default=False)
    passport_scan = models.ImageField(
        'Скан паспорта',
        upload_to='passports/',
        blank=True,
    )
    virtual_balance = models.DecimalField(
        'Виртуальный баланс',
        max_digits=10,
        decimal_places=2,
        default=0,
    )
    bio = models.TextField('О себе', blank=True)
    avatar = models.ImageField('Аватар', upload_to='avatars/', blank=True)

    class Meta:
        verbose_name = 'Профиль'
        verbose_name_plural = 'Профили'

    def __str__(self):
        return f'{self.user} ({self.get_role_display()})'

    @property
    def rating(self):
        if self.role != self.Role.EXECUTOR:
            return None
        avg = Review.objects.filter(
            order__executor=self.user,
        ).aggregate(avg=Avg('score'))['avg']
        return round(avg, 1) if avg else 0


class Category(models.Model):
    title = models.CharField('Название', max_length=200)
    slug = models.SlugField('Slug', unique=True)
    icon = models.CharField('Иконка Lucide (например: wrench, paintbrush, zap)', max_length=50, blank=True)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['title']

    def __str__(self):
        return self.title


class Service(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='services',
        verbose_name='Категория',
    )
    title = models.CharField('Название', max_length=200)
    description = models.TextField('Описание', blank=True)
    base_price = models.DecimalField('Базовая цена', max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = 'Услуга'
        verbose_name_plural = 'Услуги'
        ordering = ['title']

    def __str__(self):
        return self.title


class ExecutorService(models.Model):
    executor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='executor_services',
        verbose_name='Исполнитель',
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name='executor_services',
        verbose_name='Услуга',
    )
    personal_price = models.DecimalField(
        'Личная цена',
        max_digits=10,
        decimal_places=2,
    )

    class Meta:
        verbose_name = 'Услуга исполнителя'
        verbose_name_plural = 'Услуги исполнителей'
        unique_together = ('executor', 'service')

    def __str__(self):
        return f'{self.executor} — {self.service} ({self.personal_price} ₽)'


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Ожидает'
        IN_PROGRESS = 'in_progress', 'В работе'
        COMPLETED = 'completed', 'Выполнен'
        PAID = 'paid', 'Оплачен'
        CANCELED = 'canceled', 'Отменён'

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='customer_orders',
        verbose_name='Заказчик',
    )
    executor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='executor_orders',
        verbose_name='Исполнитель',
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name='Услуга',
    )
    status = models.CharField(
        'Статус',
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    price = models.DecimalField('Цена', max_digits=10, decimal_places=2)
    created_at = models.DateTimeField('Создан', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлён', auto_now=True)

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']

    def __str__(self):
        return f'Заказ #{self.pk} — {self.service} ({self.get_status_display()})'

    def pay(self):
        """Simulate payment: debit customer balance, credit executor, set status."""
        profile = self.customer.profile
        if profile.virtual_balance < self.price:
            return False
        profile.virtual_balance -= self.price
        profile.save(update_fields=['virtual_balance'])

        executor_profile = self.executor.profile
        executor_profile.virtual_balance += self.price
        executor_profile.save(update_fields=['virtual_balance'])

        self.status = self.Status.PAID
        self.save(update_fields=['status', 'updated_at'])

        Transaction.objects.create(order=self, amount=self.price, tx_type=Transaction.TxType.DEBIT)
        Transaction.objects.create(order=self, amount=self.price, tx_type=Transaction.TxType.CREDIT)
        return True


class ChatMessage(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name='Заказ',
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        verbose_name='Отправитель',
    )
    text = models.TextField('Текст', blank=True)
    file = models.FileField('Файл', upload_to='chat_files/', blank=True)
    timestamp = models.DateTimeField('Время', auto_now_add=True)
    is_read = models.BooleanField('Прочитано', default=False)

    class Meta:
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'
        ordering = ['timestamp']

    def __str__(self):
        return f'{self.sender} @ {self.timestamp:%H:%M}'


class Review(models.Model):
    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name='review',
        verbose_name='Заказ',
    )
    score = models.PositiveSmallIntegerField(
        'Оценка',
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    comment = models.TextField('Комментарий', blank=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'

    def __str__(self):
        return f'Отзыв к заказу #{self.order_id} — {self.score}/5'


class Transaction(models.Model):
    class TxType(models.TextChoices):
        DEBIT = 'debit', 'Списание'
        CREDIT = 'credit', 'Зачисление'
        TOPUP = 'topup', 'Пополнение'

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name='Заказ',
        blank=True,
        null=True,
    )
    amount = models.DecimalField('Сумма', max_digits=10, decimal_places=2)
    tx_type = models.CharField('Тип', max_length=10, choices=TxType.choices)
    timestamp = models.DateTimeField('Время', auto_now_add=True)

    class Meta:
        verbose_name = 'Транзакция'
        verbose_name_plural = 'Транзакции'
        ordering = ['-timestamp']

    def __str__(self):
        return f'{self.get_tx_type_display()} {self.amount} ₽'
