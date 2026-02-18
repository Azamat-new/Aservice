"""
Populate the database with realistic demo data.
Run:  python manage.py seed
"""
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random

from core.models import (
    User, Profile, Category, Service, ExecutorService,
    Order, ChatMessage, Review, Transaction,
)

CATEGORIES = [
    ('Сантехника', 'santehnika', 'pipette'),
    ('Электрика', 'elektrika', 'zap'),
    ('Уборка', 'uborka', 'sparkles'),
    ('Ремонт квартир', 'remont-kvartir', 'paintbrush'),
    ('Грузоперевозки', 'gruzoperevozki', 'truck'),
    ('Компьютерная помощь', 'kompyuternaya-pomoshch', 'monitor'),
    ('Красота и здоровье', 'krasota-zdorovye', 'heart'),
    ('Мелкий бытовой ремонт', 'melkiy-remont', 'wrench'),
]

SERVICES = {
    'santehnika': [
        ('Замена смесителя', 'Демонтаж старого и установка нового смесителя с проверкой на протечки.', 1500),
        ('Устранение засора', 'Прочистка канализационных труб механическим или гидродинамическим способом.', 2000),
        ('Установка унитаза', 'Полный монтаж унитаза, включая подключение к водоснабжению и канализации.', 3500),
        ('Замена труб', 'Замена старых металлических труб на современные полипропиленовые.', 5000),
    ],
    'elektrika': [
        ('Замена розетки', 'Демонтаж старой и установка новой розетки с проверкой контактов.', 800),
        ('Установка люстры', 'Сборка и подвес люстры, подключение к электросети.', 1200),
        ('Прокладка кабеля', 'Штробление стен и прокладка электрического кабеля до 10 метров.', 3000),
        ('Замена электрощитка', 'Полная замена электрического щитка с установкой автоматов.', 6000),
    ],
    'uborka': [
        ('Генеральная уборка', 'Комплексная уборка всей квартиры: мытьё полов, окон, санузла, кухни.', 4000),
        ('Уборка после ремонта', 'Удаление строительной пыли, мытьё всех поверхностей.', 5500),
        ('Мытьё окон', 'Мытьё оконных стёкол, рам и подоконников с двух сторон.', 1500),
        ('Химчистка мебели', 'Глубокая чистка обивки диванов и кресел профессиональным оборудованием.', 3000),
    ],
    'remont-kvartir': [
        ('Поклейка обоев', 'Подготовка стен и поклейка обоев любого типа. Цена за м².', 400),
        ('Укладка ламината', 'Укладка ламината с подложкой. Цена за м².', 500),
        ('Штукатурка стен', 'Выравнивание стен штукатуркой по маякам. Цена за м².', 600),
        ('Укладка плитки', 'Укладка напольной или настенной плитки с затиркой. Цена за м².', 900),
    ],
    'gruzoperevozki': [
        ('Квартирный переезд', 'Перевозка вещей из одной квартиры в другую, включая погрузку/разгрузку.', 5000),
        ('Перевозка мебели', 'Транспортировка крупногабаритной мебели с грузчиками.', 3500),
        ('Доставка из магазина', 'Доставка покупок из строительных и мебельных магазинов.', 2000),
    ],
    'kompyuternaya-pomoshch': [
        ('Настройка компьютера', 'Установка ОС, драйверов, необходимого ПО.', 2000),
        ('Удаление вирусов', 'Полная проверка и очистка системы от вредоносного ПО.', 1500),
        ('Ремонт ноутбука', 'Диагностика и ремонт ноутбуков любых производителей.', 3000),
        ('Настройка Wi-Fi', 'Установка и настройка роутера, расширение зоны покрытия.', 1000),
    ],
    'krasota-zdorovye': [
        ('Маникюр', 'Классический или аппаратный маникюр с покрытием.', 1500),
        ('Стрижка на дому', 'Мужская или женская стрижка у вас дома.', 1200),
        ('Массаж', 'Классический расслабляющий массаж, 60 минут.', 2500),
    ],
    'melkiy-remont': [
        ('Сборка мебели', 'Сборка мебели из IKEA и других производителей по инструкции.', 1500),
        ('Навеска полок', 'Сверление и установка полок, зеркал, карнизов.', 800),
        ('Ремонт двери', 'Регулировка, замена петель, замка или доводчика.', 1200),
        ('Установка карниза', 'Монтаж карниза для штор с выравниванием.', 1000),
    ],
}

EXECUTORS = [
    {
        'username': 'ivan_master',
        'email': 'ivan@example.com',
        'first_name': 'Иван',
        'last_name': 'Петров',
        'bio': 'Мастер-сантехник с опытом работы более 10 лет. Выполняю любые сантехнические работы быстро и качественно. Гарантия на все виды работ.',
        'services': ['santehnika', 'melkiy-remont'],
    },
    {
        'username': 'aleksei_elektrik',
        'email': 'aleksei@example.com',
        'first_name': 'Алексей',
        'last_name': 'Сидоров',
        'bio': 'Дипломированный электрик. Работаю со всеми видами электромонтажа. Быстрый выезд по городу.',
        'services': ['elektrika', 'kompyuternaya-pomoshch'],
    },
    {
        'username': 'maria_clean',
        'email': 'maria@example.com',
        'first_name': 'Мария',
        'last_name': 'Козлова',
        'bio': 'Профессиональная уборка квартир и офисов. Использую только безопасные моющие средства. Работаю аккуратно и без следа.',
        'services': ['uborka'],
    },
    {
        'username': 'dmitry_remont',
        'email': 'dmitry@example.com',
        'first_name': 'Дмитрий',
        'last_name': 'Волков',
        'bio': 'Бригадир ремонтной бригады. Полный цикл отделочных работ — от черновой до чистовой. Фото портфолио по запросу.',
        'services': ['remont-kvartir', 'melkiy-remont', 'santehnika'],
    },
    {
        'username': 'sergei_gruz',
        'email': 'sergei@example.com',
        'first_name': 'Сергей',
        'last_name': 'Новиков',
        'bio': 'Грузоперевозки по городу и области. Газель и грузчики. Бережно отношусь к вещам клиентов.',
        'services': ['gruzoperevozki'],
    },
    {
        'username': 'olga_beauty',
        'email': 'olga@example.com',
        'first_name': 'Ольга',
        'last_name': 'Смирнова',
        'bio': 'Мастер маникюра и парикмахер-стилист. Выезжаю на дом. Стерильные инструменты, премиальные материалы.',
        'services': ['krasota-zdorovye'],
    },
    {
        'username': 'nikita_it',
        'email': 'nikita@example.com',
        'first_name': 'Никита',
        'last_name': 'Фёдоров',
        'bio': 'Системный администратор и IT-специалист. Решаю любые проблемы с компьютерами, ноутбуками и сетями.',
        'services': ['kompyuternaya-pomoshch'],
    },
]

CUSTOMERS = [
    {'username': 'anna_k', 'email': 'anna@example.com', 'first_name': 'Анна', 'last_name': 'Кузнецова'},
    {'username': 'pavel_m', 'email': 'pavel@example.com', 'first_name': 'Павел', 'last_name': 'Морозов'},
    {'username': 'elena_s', 'email': 'elena@example.com', 'first_name': 'Елена', 'last_name': 'Соколова'},
    {'username': 'artem_v', 'email': 'artem@example.com', 'first_name': 'Артём', 'last_name': 'Виноградов'},
]

CHAT_DIALOGUES = [
    [
        (True, 'Здравствуйте! Хотела бы уточнить по срокам — когда сможете подъехать?'),
        (False, 'Добрый день! Могу завтра после 14:00, вам удобно?'),
        (True, 'Да, отлично! Адрес скину когда подтвердите.'),
        (False, 'Подтверждаю, буду завтра в 14:30. Инструменты все свои.'),
        (True, 'Спасибо, жду!'),
    ],
    [
        (True, 'Добрый день! Подскажите, у вас есть опыт работы с ламинатом Quick-Step?'),
        (False, 'Здравствуйте! Да, укладывал его неоднократно. Отличный материал.'),
        (True, 'Площадь комнаты — примерно 18 м². Сколько по времени займёт?'),
        (False, 'За один день уложу. С подложкой и плинтусами — может чуть больше.'),
        (True, 'Хорошо, давайте договоримся на субботу.'),
        (False, 'Договорились! Подготовьте пожалуйста помещение — чтобы пол был чистый.'),
    ],
    [
        (True, 'Здравствуйте, нужна генеральная уборка двухкомнатной квартиры.'),
        (False, 'Добрый день! Какая площадь квартиры?'),
        (True, 'Примерно 55 м².'),
        (False, 'Понятно, управлюсь за 4-5 часов. Все средства привезу с собой.'),
        (True, 'А окна входят в стоимость?'),
        (False, 'Нет, мытьё окон считается отдельно. Но могу сделать со скидкой в комплексе.'),
        (True, 'Давайте тогда с окнами. Когда можно?'),
        (False, 'В среду свободна весь день.'),
    ],
    [
        (True, 'Привет! Компьютер тормозит, можете посмотреть?'),
        (False, 'Здравствуйте! Конечно, а что именно — долго загружается или вообще зависает?'),
        (True, 'Загружается минут пять, а потом ещё браузер еле открывается.'),
        (False, 'Похоже на замусоренную систему или вирусы. Приеду, проведу диагностику — скажу точнее.'),
        (True, 'Ок, давайте!'),
    ],
]

REVIEW_COMMENTS = [
    'Отличный мастер! Всё сделал быстро и качественно. Рекомендую!',
    'Очень доволен работой. Приехал вовремя, всё аккуратно.',
    'Хорошая работа, но немного задержался по времени.',
    'Профессионал своего дела. Буду обращаться ещё!',
    'Всё отлично, спасибо большое!',
    'Работа выполнена на совесть. Чисто и аккуратно.',
    'Рекомендую этого мастера — очень вежливый и компетентный.',
    'Сделал всё как договаривались, без сюрпризов. Спасибо!',
]


class Command(BaseCommand):
    help = 'Seed database with demo data'

    def handle(self, *args, **options):
        self.stdout.write('Создание категорий и услуг...')
        cats = {}
        for title, slug, icon in CATEGORIES:
            cat, _ = Category.objects.get_or_create(slug=slug, defaults={'title': title, 'icon': icon})
            cats[slug] = cat

        services_map = {}
        for cat_slug, svc_list in SERVICES.items():
            for title, desc, price in svc_list:
                svc, _ = Service.objects.get_or_create(
                    title=title,
                    category=cats[cat_slug],
                    defaults={'description': desc, 'base_price': Decimal(price)},
                )
                services_map.setdefault(cat_slug, []).append(svc)

        self.stdout.write('Создание исполнителей...')
        executor_users = []
        for data in EXECUTORS:
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'email': data['email'],
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                },
            )
            if created:
                user.set_password('demo1234')
                user.save()

            profile, _ = Profile.objects.get_or_create(
                user=user,
                defaults={
                    'role': Profile.Role.EXECUTOR,
                    'is_verified': True,
                    'bio': data['bio'],
                    'virtual_balance': Decimal(random.randint(500, 5000)),
                },
            )
            if not profile.is_verified:
                profile.is_verified = True
                profile.bio = data['bio']
                profile.save()

            for cat_slug in data['services']:
                for svc in services_map.get(cat_slug, []):
                    variation = Decimal(random.randint(-20, 30)) / 100 + 1
                    personal_price = (svc.base_price * variation).quantize(Decimal('1'))
                    ExecutorService.objects.get_or_create(
                        executor=user,
                        service=svc,
                        defaults={'personal_price': personal_price},
                    )

            executor_users.append(user)

        self.stdout.write('Создание заказчиков...')
        customer_users = []
        for data in CUSTOMERS:
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'email': data['email'],
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                },
            )
            if created:
                user.set_password('demo1234')
                user.save()

            Profile.objects.get_or_create(
                user=user,
                defaults={
                    'role': Profile.Role.CUSTOMER,
                    'virtual_balance': Decimal(random.randint(5000, 20000)),
                },
            )
            customer_users.append(user)

        self.stdout.write('Создание заказов, чатов, отзывов...')
        now = timezone.now()

        order_configs = [
            (Order.Status.PAID, -30),
            (Order.Status.PAID, -25),
            (Order.Status.PAID, -20),
            (Order.Status.PAID, -14),
            (Order.Status.PAID, -10),
            (Order.Status.COMPLETED, -5),
            (Order.Status.IN_PROGRESS, -3),
            (Order.Status.IN_PROGRESS, -2),
            (Order.Status.PENDING, -1),
            (Order.Status.PENDING, 0),
            (Order.Status.CANCELED, -7),
        ]

        all_es = list(ExecutorService.objects.select_related('executor', 'service'))
        dialogue_idx = 0

        for status, day_offset in order_configs:
            es = random.choice(all_es)
            customer = random.choice(customer_users)
            while customer == es.executor:
                customer = random.choice(customer_users)

            order = Order.objects.create(
                customer=customer,
                executor=es.executor,
                service=es.service,
                price=es.personal_price,
                status=status,
            )
            Order.objects.filter(pk=order.pk).update(
                created_at=now + timedelta(days=day_offset),
            )
            order.refresh_from_db()

            dialogue = CHAT_DIALOGUES[dialogue_idx % len(CHAT_DIALOGUES)]
            dialogue_idx += 1
            msg_time = order.created_at + timedelta(minutes=5)
            for is_customer, text in dialogue:
                sender = customer if is_customer else es.executor
                ChatMessage.objects.create(
                    order=order,
                    sender=sender,
                    text=text,
                    timestamp=msg_time,
                    is_read=True,
                )
                ChatMessage.objects.filter(order=order, text=text).update(timestamp=msg_time)
                msg_time += timedelta(minutes=random.randint(2, 30))

            if status == Order.Status.PAID:
                Transaction.objects.create(
                    order=order,
                    amount=order.price,
                    tx_type=Transaction.TxType.DEBIT,
                )
                Transaction.objects.create(
                    order=order,
                    amount=order.price,
                    tx_type=Transaction.TxType.CREDIT,
                )
                Review.objects.create(
                    order=order,
                    score=random.choice([4, 4, 5, 5, 5, 3]),
                    comment=random.choice(REVIEW_COMMENTS),
                )

        self.stdout.write(self.style.SUCCESS(
            f'\nГотово!\n'
            f'  Категорий: {Category.objects.count()}\n'
            f'  Услуг: {Service.objects.count()}\n'
            f'  Исполнителей: {Profile.objects.filter(role="executor").count()}\n'
            f'  Заказчиков: {Profile.objects.filter(role="customer").count()}\n'
            f'  Услуг исполнителей: {ExecutorService.objects.count()}\n'
            f'  Заказов: {Order.objects.count()}\n'
            f'  Сообщений в чатах: {ChatMessage.objects.count()}\n'
            f'  Отзывов: {Review.objects.count()}\n'
            f'  Транзакций: {Transaction.objects.count()}\n'
            f'\nПароль всех демо-пользователей: demo1234'
        ))
