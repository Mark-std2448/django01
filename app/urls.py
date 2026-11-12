from debug_toolbar.toolbar import debug_toolbar_urls
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from pharmacy.api import (
    BranchPhotoViewSet,
    CategoryViewSet,
    ManufacturerViewSet,
    MedicineViewSet,
    PharmacyBranchViewSet,
    ProfileViewSet,
    SaleItemViewSet,
    SaleViewSet,
    StockViewSet,
    UserAuthViewSet,
)
from pharmacy.views import ShowMedicinesView

router = DefaultRouter()
router.register("profile", UserAuthViewSet, basename="profile")
router.register("categories", CategoryViewSet, basename="categories")
router.register("medicines", MedicineViewSet, basename="medicines")
router.register("manufacturers", ManufacturerViewSet, basename="manufacturers")
router.register("branches", PharmacyBranchViewSet, basename="branches")
router.register("branch-photos", BranchPhotoViewSet, basename="branch-photos")
router.register("profiles", ProfileViewSet, basename="profiles")
router.register("stocks", StockViewSet, basename="stocks")
router.register("sales", SaleViewSet, basename="sales")
router.register("sale-items", SaleItemViewSet, basename="sale-items")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", ShowMedicinesView.as_view()),
    path("api/", include(router.urls)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT) \
  + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT) \
  + debug_toolbar_urls()
