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

