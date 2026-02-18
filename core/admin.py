from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html

from .models import (
    User, Profile, Category, Service, ExecutorService,
    Order, ChatMessage, Review, Transaction,
)


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    readonly_fields = ('virtual_balance',)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)
    list_display = ('username', 'email', 'get_role', 'get_verified', 'is_active')
    list_filter = ('profile__role', 'profile__is_verified', 'is_active')

    @admin.display(description='Роль')
    def get_role(self, obj):
        try:
            return obj.profile.get_role_display()
        except Profile.DoesNotExist:
            return '—'

    @admin.display(description='Верифицирован', boolean=True)
    def get_verified(self, obj):
        try:
            return obj.profile.is_verified
        except Profile.DoesNotExist:
            return False


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'is_verified', 'virtual_balance', 'passport_preview')
    list_filter = ('role', 'is_verified')
    list_editable = ('is_verified',)
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('passport_preview_large',)

    @admin.display(description='Паспорт')
    def passport_preview(self, obj):
        if obj.passport_scan:
            return format_html('<img src="{}" height="40" />', obj.passport_scan.url)
        return '—'

    @admin.display(description='Скан паспорта')
    def passport_preview_large(self, obj):
        if obj.passport_scan:
            return format_html('<img src="{}" style="max-width:400px" />', obj.passport_scan.url)
        return 'Не загружен'


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug', 'icon')
    prepopulated_fields = {'slug': ('title',)}


class ExecutorServiceInline(admin.TabularInline):
    model = ExecutorService
    extra = 0


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'base_price')
    list_filter = ('category',)
    search_fields = ('title',)
    inlines = (ExecutorServiceInline,)


@admin.register(ExecutorService)
class ExecutorServiceAdmin(admin.ModelAdmin):
    list_display = ('executor', 'service', 'personal_price')
    list_filter = ('service__category',)


class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0
    readonly_fields = ('sender', 'text', 'file', 'timestamp')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'customer', 'executor', 'status', 'price', 'created_at')
    list_filter = ('status',)
    search_fields = ('customer__username', 'executor__username')
    inlines = (ChatMessageInline,)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('order', 'score', 'created_at')
    list_filter = ('score',)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'order', 'tx_type', 'amount', 'timestamp')
    list_filter = ('tx_type',)
