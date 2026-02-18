import json

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Avg, Q
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .decorators import role_required, verified_executor_required
from .forms import (
    RegisterForm, LoginForm, ProfileEditForm, ReviewForm,
    ChatMessageForm, TopUpForm,
)
from .models import (
    Profile, Category, Service, ExecutorService,
    Order, ChatMessage, Review, Transaction,
)

User = get_user_model()


# ─────────────────────── Home ───────────────────────

def home(request):
    categories = Category.objects.all()[:6]
    return render(request, 'core/home.html', {'categories': categories})


# ─────────────────────── Auth ───────────────────────

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(
                user=user,
                role=form.cleaned_data['role'],
                passport_scan=form.cleaned_data.get('passport_scan') or '',
            )
            login(request, user)
            messages.success(request, 'Добро пожаловать в Aservice!')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})


class CustomLoginView(LoginView):
    form_class = LoginForm
    template_name = 'registration/login.html'


class CustomLogoutView(LogoutView):
    next_page = '/'


# ─────────────────────── Profile ───────────────────────

def profile_detail(request, pk):
    profile_user = get_object_or_404(User, pk=pk)
    try:
        profile = profile_user.profile
    except Profile.DoesNotExist:
        profile = Profile.objects.create(user=profile_user)

    executor_services = []
    reviews = []
    if profile.role == Profile.Role.EXECUTOR:
        executor_services = ExecutorService.objects.filter(executor=profile_user).select_related('service')
        reviews = Review.objects.filter(order__executor=profile_user).select_related('order')[:10]

    return render(request, 'core/profile_detail.html', {
        'profile_user': profile_user,
        'profile': profile,
        'executor_services': executor_services,
        'reviews': reviews,
    })


@login_required
def profile_edit(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            request.user.first_name = form.cleaned_data['first_name']
            request.user.last_name = form.cleaned_data['last_name']
            request.user.save(update_fields=['first_name', 'last_name'])
            messages.success(request, 'Профиль обновлён.')
            return redirect('profile_detail', pk=request.user.pk)
    else:
        form = ProfileEditForm(
            instance=profile,
            initial={'first_name': request.user.first_name, 'last_name': request.user.last_name},
        )
    return render(request, 'core/profile_edit.html', {'form': form})


# ─────────────────────── Catalog ───────────────────────

def category_list(request):
    categories = Category.objects.all()
    return render(request, 'core/category_list.html', {'categories': categories})


def service_list(request, slug):
    category = get_object_or_404(Category, slug=slug)
    services = category.services.all()
    return render(request, 'core/service_list.html', {
        'category': category,
        'services': services,
    })


def executor_list(request, service_id):
    service = get_object_or_404(Service, pk=service_id)
    qs = ExecutorService.objects.filter(
        service=service,
        executor__profile__role=Profile.Role.EXECUTOR,
        executor__profile__is_verified=True,
    ).select_related('executor', 'executor__profile')

    sort = request.GET.get('sort')
    if sort == 'price_asc':
        qs = qs.order_by('personal_price')
    elif sort == 'price_desc':
        qs = qs.order_by('-personal_price')

    return render(request, 'core/executor_list.html', {
        'service': service,
        'executor_services': qs,
    })


# ─────────────────────── Orders ───────────────────────

@login_required
def create_order(request, executor_service_id):
    es = get_object_or_404(
        ExecutorService.objects.select_related('executor', 'service'),
        pk=executor_service_id,
    )
    if request.user == es.executor:
        messages.error(request, 'Нельзя заказать услугу у самого себя.')
        return redirect('executor_list', service_id=es.service_id)

    order = Order.objects.create(
        customer=request.user,
        executor=es.executor,
        service=es.service,
        price=es.personal_price,
        status=Order.Status.PENDING,
    )
    messages.success(request, f'Заказ #{order.pk} создан. Общайтесь в чате!')
    return redirect('order_detail', pk=order.pk)


@login_required
def order_list(request):
    user = request.user
    qs = Order.objects.filter(Q(customer=user) | Q(executor=user)).select_related(
        'customer', 'executor', 'service',
    )
    status_filter = request.GET.get('status')
    if status_filter:
        qs = qs.filter(status=status_filter)
    return render(request, 'core/order_list.html', {
        'orders': qs,
        'status_choices': Order.Status.choices,
        'current_status': status_filter or '',
    })


@login_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.select_related('customer', 'executor', 'service'),
        pk=pk,
    )
    if request.user not in (order.customer, order.executor) and not request.user.is_staff:
        return render(request, 'core/403.html', status=403)

    has_review = hasattr(order, 'review')
    review_form = None
    if (request.user == order.customer
            and order.status == Order.Status.PAID
            and not has_review):
        review_form = ReviewForm()

    return render(request, 'core/order_detail.html', {
        'order': order,
        'review_form': review_form,
        'has_review': has_review,
    })


@login_required
@require_POST
def order_action(request, pk, action):
    order = get_object_or_404(Order, pk=pk)

    if action == 'accept' and request.user == order.executor and order.status == Order.Status.PENDING:
        order.status = Order.Status.IN_PROGRESS
        order.save(update_fields=['status', 'updated_at'])
        messages.success(request, 'Заказ принят в работу.')

    elif action == 'complete' and request.user == order.executor and order.status == Order.Status.IN_PROGRESS:
        order.status = Order.Status.COMPLETED
        order.save(update_fields=['status', 'updated_at'])
        messages.success(request, 'Заказ отмечен как выполненный.')

    elif action == 'pay' and request.user == order.customer and order.status == Order.Status.COMPLETED:
        if order.pay():
            messages.success(request, 'Оплата прошла успешно!')
        else:
            messages.error(request, 'Недостаточно средств на балансе.')

    elif action == 'cancel' and order.status in (Order.Status.PENDING, Order.Status.IN_PROGRESS):
        if request.user in (order.customer, order.executor):
            order.status = Order.Status.CANCELED
            order.save(update_fields=['status', 'updated_at'])
            messages.info(request, 'Заказ отменён.')

    else:
        messages.error(request, 'Действие недоступно.')

    return redirect('order_detail', pk=order.pk)


@login_required
@require_POST
def order_review(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.user != order.customer or order.status != Order.Status.PAID:
        messages.error(request, 'Нельзя оставить отзыв.')
        return redirect('order_detail', pk=pk)
    if hasattr(order, 'review'):
        messages.warning(request, 'Отзыв уже оставлен.')
        return redirect('order_detail', pk=pk)

    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.order = order
        review.save()
        messages.success(request, 'Спасибо за отзыв!')
    return redirect('order_detail', pk=pk)


# ─────────────────────── Chat (AJAX) ───────────────────────

@login_required
def chat_messages(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    if request.user not in (order.customer, order.executor):
        return JsonResponse({'error': 'Нет доступа'}, status=403)

    if request.method == 'GET':
        after = request.GET.get('after', 0)
        msgs = order.messages.filter(pk__gt=after).select_related('sender')
        # Mark messages from the other party as read
        msgs.exclude(sender=request.user).filter(is_read=False).update(is_read=True)
        data = [
            {
                'id': m.pk,
                'sender': m.sender.get_full_name() or m.sender.username,
                'sender_id': m.sender_id,
                'text': m.text,
                'file': m.file.url if m.file else None,
                'timestamp': m.timestamp.strftime('%H:%M'),
                'is_mine': m.sender_id == request.user.pk,
            }
            for m in msgs
        ]
        return JsonResponse({'messages': data})

    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        file = request.FILES.get('file')
        if not text and not file:
            return JsonResponse({'error': 'Пустое сообщение'}, status=400)
        msg = ChatMessage.objects.create(
            order=order,
            sender=request.user,
            text=text,
            file=file or '',
        )
        return JsonResponse({
            'id': msg.pk,
            'sender': msg.sender.get_full_name() or msg.sender.username,
            'sender_id': msg.sender_id,
            'text': msg.text,
            'file': msg.file.url if msg.file else None,
            'timestamp': msg.timestamp.strftime('%H:%M'),
            'is_mine': True,
        })


# ─────────────────────── Balance ───────────────────────

@login_required
def topup_balance(request):
    if request.method == 'POST':
        form = TopUpForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            profile = request.user.profile
            profile.virtual_balance += amount
            profile.save(update_fields=['virtual_balance'])
            Transaction.objects.create(amount=amount, tx_type=Transaction.TxType.TOPUP)
            messages.success(request, f'Баланс пополнен на {amount} ₽')
            return redirect('topup_balance')
    else:
        form = TopUpForm()
    return render(request, 'core/topup.html', {'form': form})
