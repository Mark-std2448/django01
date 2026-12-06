import io
import time

import pyotp
from django.contrib.auth import authenticate, login as django_login, logout as django_logout
from django.contrib.auth.models import User
from django.db.models import Avg, Count, DecimalField, F, Q, Sum
from django.http import FileResponse
from openpyxl import Workbook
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
from pharmacy.permissions import IsAdminOrReadOnly, PharmacistOrAdmin, TotpRequired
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


class TotpWriteMixin:
    def get_permissions(self):
        permissions = super().get_permissions()
        if self.action in ("create", "update", "partial_update", "destroy"):
            permissions.append(TotpRequired())
        return permissions


class CategoryViewSet(
    TotpWriteMixin,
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

    def get_queryset(self):
        qs = super().get_queryset()
        name = self.request.query_params.get("name")
        if name:
            qs = qs.filter(name__icontains=name)
        return qs

    class StatsSerializer(serializers.Serializer):
        total = serializers.IntegerField()
        with_picture = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            total=Count("id"),
            with_picture=Count("id", filter=Q(picture__isnull=False) & ~Q(picture="")),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class ManufacturerViewSet(
    TotpWriteMixin,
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

    def get_queryset(self):
        qs = super().get_queryset()
        name = self.request.query_params.get("name")
        country = self.request.query_params.get("country")
        if name:
            qs = qs.filter(name__icontains=name)
        if country:
            qs = qs.filter(country__icontains=country)
        return qs

    class StatsSerializer(serializers.Serializer):
        total = serializers.IntegerField()
        countries = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            total=Count("id"),
            countries=Count("country", distinct=True, filter=~Q(country="")),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class MedicineViewSet(
    TotpWriteMixin,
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

    def get_queryset(self):
        qs = super().get_queryset()
        name = self.request.query_params.get("name")
        category = self.request.query_params.get("category")
        manufacturer = self.request.query_params.get("manufacturer")
        if name:
            qs = qs.filter(name__icontains=name)
        if category:
            qs = qs.filter(category_id=category)
        if manufacturer:
            qs = qs.filter(manufacturer_id=manufacturer)
        return qs

    class StatsSerializer(serializers.Serializer):
        total = serializers.IntegerField()
        categories = serializers.IntegerField()
        manufacturers = serializers.IntegerField()
        with_picture = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            total=Count("id"),
            categories=Count("category", distinct=True),
            manufacturers=Count("manufacturer", distinct=True),
            with_picture=Count("id", filter=Q(picture__isnull=False) & ~Q(picture="")),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class PharmacyBranchViewSet(
    TotpWriteMixin,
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

    def get_queryset(self):
        qs = super().get_queryset()
        name = self.request.query_params.get("name")
        address = self.request.query_params.get("address")
        if name:
            qs = qs.filter(name__icontains=name)
        if address:
            qs = qs.filter(address__icontains=address)
        return qs

    class StatsSerializer(serializers.Serializer):
        total = serializers.IntegerField()
        with_photos = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            total=Count("id", distinct=True),
            with_photos=Count("id", filter=Q(photos__isnull=False), distinct=True),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class BranchPhotoViewSet(
    TotpWriteMixin,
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

    def get_queryset(self):
        qs = super().get_queryset()
        pharmacy_branch = self.request.query_params.get("pharmacy_branch")
        if pharmacy_branch:
            qs = qs.filter(pharmacy_branch_id=pharmacy_branch)
        return qs

    class StatsSerializer(serializers.Serializer):
        total = serializers.IntegerField()
        branches = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            total=Count("id"),
            branches=Count("pharmacy_branch", distinct=True),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class ProfileViewSet(
    TotpWriteMixin,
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

    class StatsSerializer(serializers.Serializer):
        total = serializers.IntegerField()
        clients = serializers.IntegerField()
        pharmacists = serializers.IntegerField()
        admins = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            total=Count("id"),
            clients=Count("id", filter=Q(role=Profile.Role.CLIENT)),
            pharmacists=Count("id", filter=Q(role=Profile.Role.PHARMACIST)),
            admins=Count("id", filter=Q(role=Profile.Role.ADMIN)),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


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
        if self.action in ("update", "partial_update"):
            return [PharmacistOrAdmin(), TotpRequired()]
        if self.action in ("create", "destroy"):
            return [IsAdminOrReadOnly(), TotpRequired()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset()
        medicine = self.request.query_params.get("medicine")
        medicine_name = self.request.query_params.get("medicine_name")
        pharmacy_branch = self.request.query_params.get("pharmacy_branch")
        quantity = self.request.query_params.get("quantity")
        price = self.request.query_params.get("price")

        if medicine:
            qs = qs.filter(medicine_id=medicine)
        if medicine_name:
            qs = qs.filter(medicine__name__icontains=medicine_name)
        if pharmacy_branch:
            qs = qs.filter(pharmacy_branch_id=pharmacy_branch)
        if quantity:
            qs = qs.filter(quantity=quantity)
        if price:
            qs = qs.filter(price=price)
        return qs

    class StatsSerializer(serializers.Serializer):
        total = serializers.IntegerField()
        total_quantity = serializers.IntegerField()
        average_price = serializers.FloatField(allow_null=True)
        out_of_stock = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            total=Count("id"),
            total_quantity=Sum("quantity", default=0),
            average_price=Avg("price"),
            out_of_stock=Count("id", filter=Q(quantity__lte=0)),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class SaleViewSet(
    TotpWriteMixin,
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

    @action(detail=False, methods=["POST"], permission_classes=[IsAuthenticated])
    def checkout(self, request):
        class ItemInputSerializer(serializers.Serializer):
            medicine = serializers.IntegerField(min_value=1)
            quantity = serializers.IntegerField(min_value=1)

        class InnerSerializer(serializers.Serializer):
            pharmacy_branch = serializers.IntegerField(min_value=1)
            items = ItemInputSerializer(many=True, allow_empty=False)

        serializer = InnerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        branch = PharmacyBranch.objects.filter(
            id=serializer.validated_data["pharmacy_branch"]
        ).first()
        if not branch:
            raise ValidationError({"pharmacy_branch": "Филиал не найден."})

        need = {}
        for item in serializer.validated_data["items"]:
            med_id = item["medicine"]
            need[med_id] = need.get(med_id, 0) + item["quantity"]

        stocks_list = []
        for med_id, qty in need.items():
            stock = (
                Stock.objects.select_related("medicine")
                .filter(pharmacy_branch=branch, medicine_id=med_id)
                .first()
            )
            if not stock:
                raise ValidationError({"items": "Препарат отсутствует в выбранном филиале."})
            if stock.quantity < qty:
                raise ValidationError(
                    {"items": f"Недостаточно препарата на складе: {stock.medicine.name}."}
                )
            stocks_list.append((stock, qty))

        sale = Sale.objects.create(user=request.user, pharmacy_branch=branch)
        for stock, qty in stocks_list:
            stock.quantity -= qty
            stock.save()
            SaleItem.objects.create(
                sale=sale,
                medicine=stock.medicine,
                quantity=qty,
                price=stock.price,
            )

        return Response({"id": sale.id}, status=201)

    class StatsSerializer(serializers.Serializer):
        total = serializers.IntegerField()
        total_items = serializers.IntegerField()
        total_revenue = serializers.FloatField()
        average_total = serializers.FloatField(allow_null=True)

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        sales = self.get_queryset()
        total = sales.aggregate(total=Count("id"))["total"]
        agg = SaleItem.objects.filter(sale__in=sales).aggregate(
            total_items=Sum("quantity", default=0),
            total_revenue=Sum(
                F("quantity") * F("price"),
                output_field=DecimalField(max_digits=12, decimal_places=2),
                default=0,
            ),
        )
        stats = {
            "total": total,
            "total_items": agg["total_items"],
            "total_revenue": agg["total_revenue"],
            "average_total": agg["total_revenue"] / total if total else None,
        }
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

    @action(methods=["GET"], detail=False, url_path="generate-excel")
    def generate_excel(self, request, *args, **kwargs):
        if not request.user.is_superuser:
            raise PermissionDenied()
        wb = Workbook()
        ws = wb.active
        ws.title = "Чеки"
        ws.append(["Номер чека", "Дата", "Пользователь", "Филиал", "Позиций", "Сумма, ₽"])

        for s in self.get_queryset().order_by("id"):
            items = list(s.items.all())
            total_sum = sum(i.quantity * i.price for i in items)
            ws.append([
                s.id,
                s.date.strftime("%Y-%m-%d %H:%M") if s.date else "",
                s.user.username if s.user else "",
                str(s.pharmacy_branch) if s.pharmacy_branch else "",
                sum(i.quantity for i in items),
                total_sum,
            ])

        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return FileResponse(buffer, as_attachment=True, filename="Выгрузка_чеков.xlsx")


class SaleItemViewSet(
    TotpWriteMixin,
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

    class StatsSerializer(serializers.Serializer):
        total = serializers.IntegerField()
        total_quantity = serializers.IntegerField()
        total_revenue = serializers.FloatField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = self.get_queryset().aggregate(
            total=Count("id"),
            total_quantity=Sum("quantity", default=0),
            total_revenue=Sum(
                F("quantity") * F("price"),
                output_field=DecimalField(max_digits=12, decimal_places=2),
                default=0,
            ),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)


class UserAuthViewSet(GenericViewSet):
    queryset = User.objects.all()

    @action(
        detail=False,
        url_path="refresh-totp",
        methods=["POST"],
        permission_classes=[IsAuthenticated],
    )
    def refresh_totp(self, request, *args, **kwargs):
        random_str = pyotp.random_base32()
        request.user.profile.totp_key = random_str
        request.user.profile.save()
        request.session["totp_activated"] = False

        k = pyotp.totp.TOTP(random_str)
        url = k.provisioning_uri(name=request.user.username, issuer_name="Аптека")
        return Response({"url": url})

    @action(
        detail=False,
        url_path="validate-totp",
        methods=["POST"],
        permission_classes=[IsAuthenticated],
    )
    def validate_totp(self, request, *args, **kwargs):
        class InnerSerializer(serializers.Serializer):
            key = serializers.CharField()

        serializer = InnerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        totp_key = request.user.profile.totp_key
        if not totp_key:
            request.session["totp_activated"] = False
            return Response({"status": "restricted"})

        k = pyotp.totp.TOTP(totp_key)
        if k.verify(serializer.validated_data["key"]):
            request.session["totp_activated"] = True
            request.session["totp_timeout"] = time.time() + 300
            return Response({"status": "ok"})

        request.session["totp_activated"] = False
        return Response({"status": "restricted"})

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
                "totp_activated": bool(
                    request.session.get("totp_activated", False)
                    and request.session.get("totp_timeout", 0) > time.time()
                ),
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
