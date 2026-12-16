import time

import pyotp
from django.contrib.auth.models import User
from django.test import TestCase
from model_bakery import baker
from rest_framework.test import APIClient

from pharmacy.models import (
    BranchPhoto,
    Category,
    Manufacturer,
    Medicine,
    PharmacyBranch,
    Profile,
    Sale,
    SaleItem,
    Stock,
)


def activate_totp(client):
    session = client.session
    session["totp_activated"] = True
    session["totp_timeout"] = time.time() + 300
    session.save()


# 1. Категории
class CategoryViewSetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(baker.make(User, is_superuser=True))

    def test_get_list(self):
        category = baker.make(Category)
        r = self.client.get("/api/categories/")
        data = r.json()["results"]
        assert r.status_code == 200
        assert len(data) == 1
        assert data[0]["id"] == category.id
        assert data[0]["name"] == category.name

    def test_create(self):
        activate_totp(self.client)
        r = self.client.post("/api/categories/", {"name": "Обезболивающие"})
        assert r.status_code == 201
        new_id = r.json()["id"]
        assert Category.objects.count() == 1
        assert Category.objects.filter(id=new_id).first().name == "Обезболивающие"

    def test_update(self):
        activate_totp(self.client)
        category = baker.make(Category, name="Старое")
        r = self.client.put(f"/api/categories/{category.id}/", {"name": "Новое"})
        assert r.status_code == 200
        category.refresh_from_db()
        assert category.name == "Новое"

    def test_delete(self):
        activate_totp(self.client)
        categories = baker.make(Category, _quantity=5)
        to_delete = categories[2].id
        r = self.client.delete(f"/api/categories/{to_delete}/")
        assert r.status_code == 204
        data = self.client.get("/api/categories/").json()["results"]
        assert len(data) == 4
        assert to_delete not in [i["id"] for i in data]


# 2. Производители
class ManufacturerViewSetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(baker.make(User, is_superuser=True))

    def test_get_list(self):
        baker.make(Manufacturer, _quantity=2)
        r = self.client.get("/api/manufacturers/")
        assert r.status_code == 200
        assert len(r.json()["results"]) == 2

    def test_create(self):
        activate_totp(self.client)
        r = self.client.post("/api/manufacturers/", {"name": "Bayer", "country": "Германия"})
        assert r.status_code == 201
        assert Manufacturer.objects.count() == 1

    def test_update(self):
        activate_totp(self.client)
        item = baker.make(Manufacturer, name="Old", country="RU")
        r = self.client.put(f"/api/manufacturers/{item.id}/", {"name": "New", "country": "DE"})
        assert r.status_code == 200
        item.refresh_from_db()
        assert item.name == "New"
        assert item.country == "DE"

    def test_delete(self):
        activate_totp(self.client)
        item = baker.make(Manufacturer)
        r = self.client.delete(f"/api/manufacturers/{item.id}/")
        assert r.status_code == 204
        assert Manufacturer.objects.count() == 0


# 3. Препараты
class MedicineViewSetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(baker.make(User, is_superuser=True))

    def test_get_list(self):
        baker.make(Medicine, _quantity=3)
        r = self.client.get("/api/medicines/")
        assert r.status_code == 200
        assert len(r.json()["results"]) == 3

    def test_create(self):
        activate_totp(self.client)
        cat = baker.make(Category)
        man = baker.make(Manufacturer)
        r = self.client.post(
            "/api/medicines/",
            {"name": "Аспирин", "category": cat.id, "manufacturer": man.id},
        )
        assert r.status_code == 201
        assert Medicine.objects.count() == 1

    def test_update(self):
        activate_totp(self.client)
        cat = baker.make(Category)
        man = baker.make(Manufacturer)
        med = baker.make(Medicine, name="Старое", category=cat)
        r = self.client.put(
            f"/api/medicines/{med.id}/",
            {"name": "Обновленное", "category": cat.id, "manufacturer": man.id},
        )
        assert r.status_code == 200
        med.refresh_from_db()
        assert med.name == "Обновленное"

    def test_delete(self):
        activate_totp(self.client)
        med = baker.make(Medicine)
        r = self.client.delete(f"/api/medicines/{med.id}/")
        assert r.status_code == 204
        assert Medicine.objects.count() == 0


# 4. Филиалы
class PharmacyBranchViewSetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(baker.make(User, is_superuser=True))

    def test_get_list(self):
        baker.make(PharmacyBranch, _quantity=2)
        r = self.client.get("/api/branches/")
        assert r.status_code == 200
        assert len(r.json()["results"]) == 2

    def test_create(self):
        activate_totp(self.client)
        r = self.client.post(
            "/api/branches/", {"name": "Аптека №1", "address": "ул. Ленина, 10"}
        )
        assert r.status_code == 201
        assert PharmacyBranch.objects.count() == 1

    def test_update(self):
        activate_totp(self.client)
        branch = baker.make(PharmacyBranch, name="Старая", address="Старый")
        r = self.client.put(
            f"/api/branches/{branch.id}/", {"name": "Новая", "address": "Новый"}
        )
        assert r.status_code == 200
        branch.refresh_from_db()
        assert branch.name == "Новая"
        assert branch.address == "Новый"

    def test_delete(self):
        activate_totp(self.client)
        branch = baker.make(PharmacyBranch)
        r = self.client.delete(f"/api/branches/{branch.id}/")
        assert r.status_code == 204
        assert PharmacyBranch.objects.count() == 0


# 5. Фотографии филиалов
class BranchPhotoViewSetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(baker.make(User, is_superuser=True))

    def test_get_list(self):
        branch = baker.make(PharmacyBranch)
        baker.make(BranchPhoto, pharmacy_branch=branch, _quantity=2)
        r = self.client.get("/api/branch-photos/", {"pharmacy_branch": branch.id})
        assert r.status_code == 200
        assert len(r.json()["results"]) == 2

    def test_update(self):
        activate_totp(self.client)
        photo = baker.make(BranchPhoto)
        other_branch = baker.make(PharmacyBranch)
        r = self.client.patch(
            f"/api/branch-photos/{photo.id}/",
            {"pharmacy_branch": other_branch.id},
            format="json",
        )
        assert r.status_code == 200
        photo.refresh_from_db()
        assert photo.pharmacy_branch_id == other_branch.id

    def test_delete(self):
        activate_totp(self.client)
        photo = baker.make(BranchPhoto)
        r = self.client.delete(f"/api/branch-photos/{photo.id}/")
        assert r.status_code == 204
        assert BranchPhoto.objects.count() == 0


# 6. Профили
class ProfileViewSetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(baker.make(User, is_superuser=True))

    def test_get_list(self):
        baker.make(User, _quantity=2)
        r = self.client.get("/api/profiles/")
        assert r.status_code == 200
        assert r.json()["count"] >= 3

    def test_create(self):
        activate_totp(self.client)
        user = baker.make(User)
        user.profile.delete()
        branch = baker.make(PharmacyBranch)
        r = self.client.post(
            "/api/profiles/",
            {
                "user": user.id,
                "role": Profile.Role.PHARMACIST,
                "pharmacy_branch": branch.id,
                "phone": "+79990001122",
            },
        )
        assert r.status_code == 201
        assert Profile.objects.filter(user=user).exists()

    def test_update(self):
        activate_totp(self.client)
        user = baker.make(User)
        profile = user.profile
        r = self.client.put(
            f"/api/profiles/{profile.id}/",
            {"user": user.id, "role": profile.role, "phone": "222"},
        )
        assert r.status_code == 200
        profile.refresh_from_db()
        assert profile.phone == "222"

    def test_delete(self):
        activate_totp(self.client)
        user = baker.make(User)
        profile = user.profile
        r = self.client.delete(f"/api/profiles/{profile.id}/")
        assert r.status_code == 204
        assert not Profile.objects.filter(id=profile.id).exists()


# 7. Склад
class StockViewSetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(baker.make(User, is_superuser=True))

    def test_get_list(self):
        baker.make(Stock, _quantity=2)
        r = self.client.get("/api/stocks/")
        assert r.status_code == 200
        assert len(r.json()["results"]) == 2

    def test_create(self):
        activate_totp(self.client)
        med = baker.make(Medicine)
        branch = baker.make(PharmacyBranch)
        r = self.client.post(
            "/api/stocks/",
            {
                "medicine": med.id,
                "pharmacy_branch": branch.id,
                "quantity": 50,
                "price": "250.00",
            },
        )
        assert r.status_code == 201
        assert Stock.objects.count() == 1

    def test_update_and_totp(self):
        stock = baker.make(Stock, quantity=10, price="100.00")
        url = f"/api/stocks/{stock.id}/"
        payload = {"quantity": 100, "price": "300.00"}

        assert self.client.patch(url, payload, format="json").status_code == 403

        r_qr = self.client.post("/api/profile/refresh-totp/")
        assert r_qr.status_code == 200
        totp = pyotp.parse_uri(r_qr.json()["url"])

        r_bad = self.client.post("/api/profile/validate-totp/", {"key": "wrong"})
        assert r_bad.json()["status"] == "restricted"

        r_ok = self.client.post("/api/profile/validate-totp/", {"key": totp.now()})
        assert r_ok.json()["status"] == "ok"

        me = self.client.get("/api/profile/me/").json()
        assert me["totp_activated"] is True

        r_upd = self.client.patch(url, payload, format="json")
        assert r_upd.status_code == 200
        stock.refresh_from_db()
        assert stock.quantity == 100
        assert str(stock.price) == "300.00"

        session = self.client.session
        session["totp_timeout"] = time.time() - 10
        session.save()
        assert self.client.patch(url, {"quantity": 5}, format="json").status_code == 403

    def test_delete(self):
        activate_totp(self.client)
        stock = baker.make(Stock)
        r = self.client.delete(f"/api/stocks/{stock.id}/")
        assert r.status_code == 204
        assert Stock.objects.count() == 0


# 8. Чеки
class SaleViewSetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(baker.make(User, is_superuser=True))

    def test_get_list(self):
        baker.make(Sale, _quantity=2)
        r = self.client.get("/api/sales/")
        assert r.status_code == 200
        assert len(r.json()["results"]) == 2

    def test_create(self):
        activate_totp(self.client)
        user = baker.make(User)
        branch = baker.make(PharmacyBranch)
        r = self.client.post("/api/sales/", {"user": user.id, "pharmacy_branch": branch.id})
        assert r.status_code == 201
        assert Sale.objects.count() == 1

    def test_update(self):
        activate_totp(self.client)
        sale = baker.make(Sale)
        user = baker.make(User)
        branch = baker.make(PharmacyBranch)
        r = self.client.put(
            f"/api/sales/{sale.id}/", {"user": user.id, "pharmacy_branch": branch.id}
        )
        assert r.status_code == 200
        sale.refresh_from_db()
        assert sale.user == user
        assert sale.pharmacy_branch == branch

    def test_delete(self):
        activate_totp(self.client)
        sale = baker.make(Sale)
        r = self.client.delete(f"/api/sales/{sale.id}/")
        assert r.status_code == 204
        assert Sale.objects.count() == 0


# 9. Позиции чеков
class SaleItemViewSetTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.client.force_authenticate(baker.make(User, is_superuser=True))

    def test_get_list(self):
        baker.make(SaleItem, _quantity=2)
        r = self.client.get("/api/sale-items/")
        assert r.status_code == 200
        assert len(r.json()["results"]) == 2

    def test_create(self):
        activate_totp(self.client)
        sale = baker.make(Sale)
        med = baker.make(Medicine)
        r = self.client.post(
            "/api/sale-items/",
            {"sale": sale.id, "medicine": med.id, "quantity": 5, "price": "99.90"},
        )
        assert r.status_code == 201
        assert SaleItem.objects.count() == 1

    def test_update(self):
        activate_totp(self.client)
        item = baker.make(SaleItem, quantity=1, price="10.00")
        sale = baker.make(Sale)
        med = baker.make(Medicine)
        r = self.client.put(
            f"/api/sale-items/{item.id}/",
            {"sale": sale.id, "medicine": med.id, "quantity": 10, "price": "55.00"},
        )
        assert r.status_code == 200
        item.refresh_from_db()
        assert item.quantity == 10
        assert str(item.price) == "55.00"

    def test_delete(self):
        activate_totp(self.client)
        item = baker.make(SaleItem)
        r = self.client.delete(f"/api/sale-items/{item.id}/")
        assert r.status_code == 204
        assert SaleItem.objects.count() == 0


# 10. Доступ, касса, статистика, Excel и регистрация
class PharmacyLogicTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = baker.make(User)
        self.other = baker.make(User)
        self.admin = baker.make(User, is_superuser=True)

    def test_anonymous_forbidden(self):
        assert self.client.get("/api/medicines/").status_code == 403
        assert self.client.get("/api/sales/").status_code == 403

    def test_user_sees_only_own_sales_and_superuser_filters(self):
        own_sale = baker.make(Sale, user=self.user)
        other_sale = baker.make(Sale, user=self.other)

        self.client.force_authenticate(self.user)
        r = self.client.get("/api/sales/")
        assert [i["id"] for i in r.json()["results"]] == [own_sale.id]

        self.client.force_authenticate(self.admin)
        r_all = self.client.get("/api/sales/")
        assert r_all.json()["count"] == 2

        r_filtered = self.client.get("/api/sales/", {"user": self.other.id})
        assert [i["id"] for i in r_filtered.json()["results"]] == [other_sale.id]

    def test_pharmacist_stock_permissions(self):
        pharmacist = baker.make(User)
        pharmacist.profile.role = Profile.Role.PHARMACIST
        pharmacist.profile.save()
        stock = baker.make(Stock, quantity=10, price="150.00")
        other_med = baker.make(Medicine)
        url = f"/api/stocks/{stock.id}/"

        self.client.force_authenticate(pharmacist)
        assert self.client.patch(url, {"quantity": 20}, format="json").status_code == 403

        activate_totp(self.client)
        assert self.client.delete(url).status_code == 403
        assert self.client.patch(url, {"medicine": other_med.id}, format="json").status_code == 400

        r = self.client.patch(url, {"quantity": 25, "price": "199.50"}, format="json")
        assert r.status_code == 200
        stock.refresh_from_db()
        assert stock.quantity == 25
        assert str(stock.price) == "199.50"

    def test_checkout_ok_and_out_of_stock(self):
        branch = baker.make(PharmacyBranch)
        med1 = baker.make(Medicine)
        med2 = baker.make(Medicine)
        stock1 = baker.make(Stock, pharmacy_branch=branch, medicine=med1, quantity=5, price="120.00")
        baker.make(Stock, pharmacy_branch=branch, medicine=med2, quantity=0, price="80.00")

        self.client.force_authenticate(self.user)

        r_bad = self.client.post(
            "/api/sales/checkout/",
            {
                "pharmacy_branch": branch.id,
                "items": [{"medicine": med1.id, "quantity": 2}, {"medicine": med2.id, "quantity": 1}],
            },
            format="json",
        )
        assert r_bad.status_code == 400
        stock1.refresh_from_db()
        assert stock1.quantity == 5
        assert Sale.objects.count() == 0

        r_ok = self.client.post(
            "/api/sales/checkout/",
            {
                "pharmacy_branch": branch.id,
                "items": [{"medicine": med1.id, "quantity": 1}, {"medicine": med1.id, "quantity": 2}],
            },
            format="json",
        )
        assert r_ok.status_code == 201
        stock1.refresh_from_db()
        assert stock1.quantity == 2
        sale = Sale.objects.get(id=r_ok.json()["id"])
        assert sale.user_id == self.user.id
        assert sale.items.get().quantity == 3

    def test_excel_and_stats(self):
        self.client.force_authenticate(self.user)
        assert self.client.get("/api/sales/generate-excel/").status_code == 403

        self.client.force_authenticate(self.admin)
        r_excel = self.client.get("/api/sales/generate-excel/")
        assert r_excel.status_code == 200
        assert ".xlsx" in r_excel["Content-Disposition"]

        for ep in [
            "categories", "manufacturers", "medicines", "branches",
            "branch-photos", "profiles", "stocks", "sales", "sale-items",
        ]:
            r = self.client.get(f"/api/{ep}/stats/")
            assert r.status_code == 200
            assert "total" in r.json()

    def test_register_creates_client(self):
        r = self.client.post(
            "/api/profile/register/",
            {"username": "pharmacy_client", "password": "secret123"},
            format="json",
        )
        assert r.status_code == 201
        user = User.objects.get(username="pharmacy_client")
        assert user.profile.role == Profile.Role.CLIENT
        assert not user.is_superuser
