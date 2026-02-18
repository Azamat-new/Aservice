from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # Catalog
    path('categories/', views.category_list, name='category_list'),
    path('categories/<slug:slug>/', views.service_list, name='service_list'),
    path('service/<int:service_id>/executors/', views.executor_list, name='executor_list'),

    # Orders
    path('order/create/<int:executor_service_id>/', views.create_order, name='create_order'),
    path('orders/', views.order_list, name='order_list'),
    path('order/<int:pk>/', views.order_detail, name='order_detail'),
    path('order/<int:pk>/<str:action>/', views.order_action, name='order_action'),
    path('order/<int:pk>/review/', views.order_review, name='order_review'),

    # Chat
    path('order/<int:order_id>/messages/', views.chat_messages, name='chat_messages'),

    # Profile
    path('profile/<int:pk>/', views.profile_detail, name='profile_detail'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),

    # Balance
    path('balance/', views.topup_balance, name='topup_balance'),
]
