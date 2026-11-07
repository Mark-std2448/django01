from rest_framework import mixins
from rest_framework.viewsets import GenericViewSet
from django.contrib.auth import authenticate, login as django_login, logout as django_logout
from django.contrib.auth.models import User
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from pharmacy.permissions import IsAdminOrReadOnly, PharmacistOrAdmin

from pharmacy.models import BranchPhoto, Category, Manufacturer, Medicine, PharmacyBranch, Profile, Sale, SaleItem, Stock
from pharmacy.serializers import BranchPhotoSerializer, CategorySerializer, ManufacturerSerializer, MedicineSerializer, PharmacyBranchSerializer, ProfileSerializer, SaleItemSerializer, SaleSerializer, StockSerializer

class CategoryViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]

class ManufacturerViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Manufacturer.objects.all()
    serializer_class = ManufacturerSerializer
    permission_classes = [IsAdminOrReadOnly]

class MedicineViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Medicine.objects.all()
    serializer_class = MedicineSerializer
    permission_classes = [IsAdminOrReadOnly]

class PharmacyBranchViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = PharmacyBranch.objects.all()
    serializer_class = PharmacyBranchSerializer
    permission_classes = [IsAdminOrReadOnly]

class StockViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Stock.objects.all()
    serializer_class = StockSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_permissions(self):
        if self.action in ("update", "partial_update"):
            return [PharmacistOrAdmin()]
        return super().get_permissions()

class SaleViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Sale.objects.all()
    serializer_class = SaleSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_superuser:
            return qs.filter(user=self.request.user)
        user_id = self.request.query_params.get("user")
        if user_id and user_id.isdigit():
            qs = qs.filter(user_id=int(user_id))
        return qs

class SaleItemViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = SaleItem.objects.all()
    serializer_class = SaleItemSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_superuser:
            return qs.filter(sale__user=self.request.user)
        return qs

class ProfileViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        qs = super().get_queryset()
        if not self.request.user.is_superuser:
            return qs.filter(user=self.request.user)
        return qs

class BranchPhotoViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    queryset = BranchPhoto.objects.all()
    serializer_class = BranchPhotoSerializer
    permission_classes = [IsAdminOrReadOnly]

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
        return Response(list(User.objects.all().values("id", "username")))

    @action(detail=False, url_path="logout", methods=["POST"])
    def logout(self, request, *args, **kwargs):
        django_logout(request)
        return Response()

    @action(detail=False, url_path="login", methods=["POST"])
    def login(self, request, *args, **kwargs):
        user = authenticate(
            username=request.data.get("username", ""),
            password=request.data.get("password", ""),
        )
        if user:
            django_login(request, user)
            return Response({"success": True}, status=200)
        return Response({"success": False}, status=403)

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
