from rest_framework import serializers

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


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"


class ManufacturerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Manufacturer
        fields = "__all__"


class BranchPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = BranchPhoto
        fields = "__all__"


class PharmacyBranchSerializer(serializers.ModelSerializer):
    photos = BranchPhotoSerializer(many=True, read_only=True)

    class Meta:
        model = PharmacyBranch
        fields = "__all__"


class MedicineSerializer(serializers.ModelSerializer):
    category_name = serializers.SerializerMethodField()
    manufacturer_name = serializers.SerializerMethodField()

    def get_category_name(self, obj):
        return obj.category.name if obj.category else ""

    def get_manufacturer_name(self, obj):
        return obj.manufacturer.name if obj.manufacturer else ""

    class Meta:
        model = Medicine
        fields = "__all__"


class ProfileSerializer(serializers.ModelSerializer):
    username = serializers.SerializerMethodField()
    email = serializers.SerializerMethodField()
    date_joined = serializers.SerializerMethodField()
    branch_name = serializers.SerializerMethodField()
    branch_address = serializers.SerializerMethodField()

    def get_username(self, obj):
        return obj.user.username if obj.user else ""

    def get_email(self, obj):
        return obj.user.email if obj.user else ""

    def get_date_joined(self, obj):
        return obj.user.date_joined if obj.user else None

    def get_branch_name(self, obj):
        return obj.pharmacy_branch.name if obj.pharmacy_branch else ""

    def get_branch_address(self, obj):
        return obj.pharmacy_branch.address if obj.pharmacy_branch else ""

    class Meta:
        model = Profile
        exclude = ["totp_key"]


class StockSerializer(serializers.ModelSerializer):
    medicine_name = serializers.SerializerMethodField()
    branch_name = serializers.SerializerMethodField()
    branch_address = serializers.SerializerMethodField()

    def get_medicine_name(self, obj):
        return obj.medicine.name if obj.medicine else ""

    def get_branch_name(self, obj):
        return obj.pharmacy_branch.name if obj.pharmacy_branch else ""

    def get_branch_address(self, obj):
        return obj.pharmacy_branch.address if obj.pharmacy_branch else ""

    def validate(self, attrs):
        request = self.context.get("request")
        if request and not request.user.is_superuser and self.instance:
            if "medicine" in attrs and attrs["medicine"] != self.instance.medicine:
                raise serializers.ValidationError("Фармацевт может менять только количество и цену.")
            if (
                "pharmacy_branch" in attrs
                and attrs["pharmacy_branch"] != self.instance.pharmacy_branch
            ):
                raise serializers.ValidationError("Фармацевт может менять только количество и цену.")
        return attrs

    class Meta:
        model = Stock
        fields = "__all__"


class SaleItemSerializer(serializers.ModelSerializer):
    medicine_name = serializers.SerializerMethodField()

    def get_medicine_name(self, obj):
        return obj.medicine.name if obj.medicine else ""

    class Meta:
        model = SaleItem
        fields = "__all__"


class SaleSerializer(serializers.ModelSerializer):
    sale_items = SaleItemSerializer(source="items", many=True, read_only=True)
    username = serializers.SerializerMethodField()
    branch_name = serializers.SerializerMethodField()
    branch_address = serializers.SerializerMethodField()
    total_price = serializers.SerializerMethodField()

    def get_username(self, obj):
        return obj.user.username if obj.user else ""

    def get_branch_name(self, obj):
        return obj.pharmacy_branch.name if obj.pharmacy_branch else ""

    def get_branch_address(self, obj):
        return obj.pharmacy_branch.address if obj.pharmacy_branch else ""

    def get_total_price(self, obj):
        return sum(item.quantity * item.price for item in obj.items.all())

    def create(self, validated_data):
        if "request" in self.context:
            request = self.context["request"]
            if not request.user.is_superuser or not validated_data.get("user"):
                validated_data["user"] = request.user
        return super().create(validated_data)

    class Meta:
        model = Sale
        fields = "__all__"
