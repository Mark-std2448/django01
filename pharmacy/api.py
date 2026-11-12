
from django.contrib.auth import authenticate, login as django_login, logout as django_logout
from django.contrib.auth.models import User
from django.db.models import Avg, Count, DecimalField, F, Q, Sum
from rest_framework import mixins, pagination, serializers
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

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
from pharmacy.permissions import IsAdminOrReadOnly, PharmacistOrAdmin
from pharmacy.serializers import (
    BranchPhotoSerializer,
    CategorySerializer,
    ManufacturerSerializer,
    MedicineSerializer,
    PharmacyBranchSerializer,
    ProfileSerializer,
    SaleItemSerializer,
    SaleSerializer,
    StockSerializer,
)


class PagePagination(pagination.PageNumberPagination):
    page_size = 12
    page_size_query_param = "page_size"


class CategoryViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Category.objects.all().order_by("id")
    serializer_class = CategorySerializer
    pagination_class = PagePagination
    permission_classes = [IsAdminOrReadOnly]



class ManufacturerViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Manufacturer.objects.all().order_by("id")
    serializer_class = ManufacturerSerializer
    pagination_class = PagePagination
    permission_classes = [IsAdminOrReadOnly]



class MedicineViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Medicine.objects.select_related("category", "manufacturer").order_by("id")
    serializer_class = MedicineSerializer
    pagination_class = PagePagination
    permission_classes = [IsAdminOrReadOnly]



class PharmacyBranchViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = PharmacyBranch.objects.prefetch_related("photos").order_by("id")
    serializer_class = PharmacyBranchSerializer
    pagination_class = PagePagination
    permission_classes = [IsAdminOrReadOnly]



class BranchPhotoViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = BranchPhoto.objects.select_related("pharmacy_branch").order_by("id")
    serializer_class = BranchPhotoSerializer
    pagination_class = PagePagination
    permission_classes = [IsAdminOrReadOnly]



class ProfileViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Profile.objects.select_related("user", "pharmacy_branch").order_by("id")
    serializer_class = ProfileSerializer
    pagination_class = PagePagination
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser:
            user_id = self.request.query_params.get("user")
            if user_id and user_id.isdigit():
                qs = qs.filter(user_id=int(user_id))
        else:
            qs = qs.filter(user=self.request.user)

        username = self.request.query_params.get("username")
        role = self.request.query_params.get("role")
        phone = self.request.query_params.get("phone")
        pharmacy_branch = self.request.query_params.get("pharmacy_branch")

        if username:
            qs = qs.filter(user__username__icontains=username)
        if role:
            qs = qs.filter(role=role)
        if phone:
            qs = qs.filter(phone__icontains=phone)
        if pharmacy_branch:
            qs = qs.filter(pharmacy_branch_id=pharmacy_branch)
        return qs



class StockViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Stock.objects.select_related("medicine", "pharmacy_branch").order_by("id")
    serializer_class = StockSerializer
    pagination_class = PagePagination
    permission_classes = [IsAdminOrReadOnly]

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [PharmacistOrAdmin()()]
        return super().get_permissions()



class SaleViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = (
        Sale.objects.select_related("user", "pharmacy_branch")
        .prefetch_related("items__medicine")
        .order_by("-id")
    )
    serializer_class = SaleSerializer
    pagination_class = PagePagination
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser:
            user_id = self.request.query_params.get("user")
            if user_id and user_id.isdigit():
                qs = qs.filter(user_id=int(user_id))
        else:
            qs = qs.filter(user=self.request.user)

        sale_id = self.request.query_params.get("id")
        username = self.request.query_params.get("username")
        pharmacy_branch = self.request.query_params.get("pharmacy_branch")
        sale_date = self.request.query_params.get("date")

        if sale_id:
            qs = qs.filter(id=sale_id)
        if username:
            qs = qs.filter(user__username__icontains=username)
        if pharmacy_branch:
            qs = qs.filter(pharmacy_branch_id=pharmacy_branch)
        if sale_date:
            qs = qs.filter(date__date=sale_date)
        return qs



class SaleItemViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = SaleItem.objects.select_related("sale", "medicine").order_by("id")
    serializer_class = SaleItemSerializer
    pagination_class = PagePagination
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser:
            user_id = self.request.query_params.get("user")
            if user_id and user_id.isdigit():
                qs = qs.filter(sale__user_id=int(user_id))
        else:
            qs = qs.filter(sale__user=self.request.user)

        sale = self.request.query_params.get("sale")
        medicine_name = self.request.query_params.get("medicine_name")
        quantity = self.request.query_params.get("quantity")
        price = self.request.query_params.get("price")

        if sale:
            qs = qs.filter(sale_id=sale)
        if medicine_name:
            qs = qs.filter(medicine__name__icontains=medicine_name)
        if quantity:
            qs = qs.filter(quantity=quantity)
        if price:
            qs = qs.filter(price=price)
        return qs



class UserAuthViewSet(GenericViewSet):
    queryset = User.objects.all()

    @action(detail=False, url_path="me", methods=["GET"])
    def get_me(self, request, *args, **kwargs):
        data = {"is_authenticated": request.user.is_authenticated}
        if request.user.is_authenticated:
            profile = getattr(request.user, "profile", None)
            data.update({
                "username": request.user.username,
                "id": request.user.id,
                "role": profile.role if profile else Profile.Role.UNDEFINED,
                "pharmacy_branch": profile.pharmacy_branch_id if profile else None,
                "is_superuser": request.user.is_superuser,
            })
        return Response(data=data)

    @action(detail=False, url_path="users", methods=["GET"])
    def get_users(self, request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_superuser:
            return Response([])
        users = User.objects.all().values("id", "username")
        return Response(list(users))

    @action(detail=False, url_path="logout", methods=["POST"])
    def logout(self, request, *args, **kwargs):
        django_logout(request)
        return Response()

    @action(detail=False, url_path="login", methods=["POST"])
    def login(self, request, *args, **kwargs):
        username = request.data.get("username", "")
        password = request.data.get("password", "")
        success = False
        status_code = 403

        user = authenticate(username=username, password=password)
        if user:
            success = True
            status_code = 200
            django_login(request, user)

        return Response({"success": success}, status=status_code)

    @action(detail=False, url_path="register", methods=["POST"])
    def register(self, request, *args, **kwargs):
        username = request.data.get("username", "").strip()
        password = request.data.get("password", "")

        if not username:
            raise ValidationError({"username": ["Введите логин."]})
        if len(password) < 6:
            raise ValidationError({"password": ["Пароль должен быть не короче 6 символов."]})
        if User.objects.filter(username=username).exists():
            raise ValidationError({"username": ["Логин уже занят."]})

        user = User.objects.create_user(username=username, password=password)
        user.profile.role = Profile.Role.CLIENT
        user.profile.save()

        django_login(request, user)
        return Response({"success": True}, status=201)
