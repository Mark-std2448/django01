import random
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from faker import Faker

from pharmacy.models import (
    Category,
    Manufacturer,
    Medicine,
    PharmacyBranch,
    Profile,
    Sale,
    SaleItem,
    Stock,
)

CATEGORY_NAMES = [
    "Обезболивающие",
    "Антибиотики",
    "Витамины",
    "Противовирусные",
    "От простуды",
    "Антигистаминные",
    "Для пищеварения",
    "Кардиология",
    "Антисептики",
    "Капли для глаз и носа",
]

MEDICINE_NAMES = [
    "Ибупрофен", "Нурофен", "Парацетамол", "Анальгин", "Амоксиклав",
    "Азитромицин", "Витамин D3", "Компливит", "Магний B6", "Арбидол",
    "Ингавирин", "Терафлю", "Колдрекс", "Цетрин", "Зодак",
    "Мезим", "Омез", "Смекта", "Кардиомагнил", "Мирамистин",
    "Хлоргексидин", "Снуп", "Тизин", "Аквалор",
]

DOSAGES = ["100 мг", "200 мг", "400 мг", "500 мг", "10 шт.", "20 шт.", "30 шт.", "50 мл", "100 мл"]

MANUFACTURERS = [
    ("Bayer", "Германия"),
    ("Фармстандарт", "Россия"),
    ("Тева", "Израиль"),
    ("KRKA", "Словения"),
    ("Sanofi", "Франция"),
    ("Биннофарм", "Россия"),
    ("Novartis", "Швейцария"),
    ("Вертекс", "Россия"),
    ("Gedeon Richter", "Венгрия"),
    ("Озон Фармацевтика", "Россия"),
    ("Berlin-Chemie", "Германия"),
    ("Эвалар", "Россия"),
]


class Command(BaseCommand):
    def handle(self, *args, **options):
        fake = Faker(["ru_RU"])

        branches = list(PharmacyBranch.objects.all())
        if not branches:
            for i in range(15):
                branches.append(
                    PharmacyBranch.objects.create(
                        name=f"Аптека №{i + 1}",
                        address=fake.street_address(),
                    )
                )

        manufacturers = list(Manufacturer.objects.all())
        if not manufacturers:
            for name, country in MANUFACTURERS:
                manufacturers.append(Manufacturer.objects.create(name=name, country=country))

        categories = list(Category.objects.all())
        if not categories:
            for name in CATEGORY_NAMES:
                categories.append(Category.objects.create(name=name))

        pharmacists = list(User.objects.filter(profile__role=Profile.Role.PHARMACIST))
        if len(pharmacists) < 10:
            for i in range(50):
                username = f"user_{fake.unique.random_int(1000, 99999)}"
                user = User.objects.create_user(username=username, password="123")
                user.profile.phone = fake.phone_number()
                if i % 5 == 0:
                    user.profile.role = Profile.Role.PHARMACIST
                    user.profile.pharmacy_branch = random.choice(branches)
                    pharmacists.append(user)
                else:
                    user.profile.role = Profile.Role.CLIENT
                user.profile.save()

        medicines = []
        for _ in range(1000):
            medicines.append(
                Medicine.objects.create(
                    name=f"{random.choice(MEDICINE_NAMES)} {random.choice(DOSAGES)}",
                    category=random.choice(categories),
                    manufacturer=random.choice(manufacturers),
                )
            )

        stocks = []
        for _ in range(1000):
            stocks.append(
                Stock.objects.create(
                    medicine=random.choice(medicines),
                    pharmacy_branch=random.choice(branches),
                    quantity=random.randint(0, 120),
                    price=Decimal(random.randint(50, 2500)),
                )
            )

        for _ in range(1000):
            staff = random.choice(pharmacists)
            branch = staff.profile.pharmacy_branch or random.choice(branches)
            sale = Sale.objects.create(user=staff, pharmacy_branch=branch)
            for _ in range(random.randint(1, 3)):
                stock = random.choice(stocks)
                SaleItem.objects.create(
                    sale=sale,
                    medicine=stock.medicine,
                    quantity=random.randint(1, 4),
                    price=stock.price,
                )

        print("Данные успешно сгенерированы")
