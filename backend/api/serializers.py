from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Product, Order, OrderItem, Cart, CartItem, 
    UserProfile, OrderTracking, Review, OTP
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = UserProfile
        fields = ['user', 'phone', 'address_line1', 'address_line2', 'city', 'state', 'zip_code', 'country', 'address', 'is_verified', 'created_at', 'updated_at']


class OTPSerializer(serializers.ModelSerializer):
    class Meta:
        model = OTP
        fields = ['email', 'otp_code', 'is_verified', 'created_at', 'expires_at']
        read_only_fields = ['otp_code', 'created_at', 'expires_at']


class SendOTPSerializer(serializers.Serializer):
    """Serializer for sending OTP to email"""
    email = serializers.EmailField()
    full_name = serializers.CharField(max_length=255, required=False)
    phone = serializers.CharField(max_length=20, required=False)

    def validate_email(self, value):
        # Check if user already exists
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered. Please login instead.")
        return value


class VerifyOTPSerializer(serializers.Serializer):
    """Serializer for verifying OTP"""
    email = serializers.EmailField()
    otp_code = serializers.CharField(max_length=6, min_length=6)

    def validate_otp_code(self, value):
        if not value.isdigit():
            raise serializers.ValidationError("OTP must be numeric")
        return value


class OTPLoginSerializer(serializers.Serializer):
    """Serializer for OTP based login"""
    email = serializers.EmailField()
    otp_code = serializers.CharField(max_length=6, min_length=6)


class UserRegisterWithDetailsSerializer(serializers.ModelSerializer):
    """Extended registration with address details"""
    password = serializers.CharField(write_only=True, min_length=6)
    password2 = serializers.CharField(write_only=True, min_length=6)
    phone = serializers.CharField(max_length=20, required=False)
    address_line1 = serializers.CharField(max_length=255, required=False)
    address_line2 = serializers.CharField(max_length=255, required=False)
    city = serializers.CharField(max_length=100, required=False)
    state = serializers.CharField(max_length=100, required=False)
    zip_code = serializers.CharField(max_length=20, required=False)
    country = serializers.CharField(max_length=100, required=False)

    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name', 
            'password', 'password2', 'phone', 'address_line1', 
            'address_line2', 'city', 'state', 'zip_code', 'country'
        ]

    def validate(self, data):
        if data['password'] != data.pop('password2'):
            raise serializers.ValidationError({"password": "Passwords do not match"})
        return data

    def create(self, validated_data):
        # Extract profile data
        profile_data = {
            'phone': validated_data.pop('phone', ''),
            'address_line1': validated_data.pop('address_line1', ''),
            'address_line2': validated_data.pop('address_line2', ''),
            'city': validated_data.pop('city', ''),
            'state': validated_data.pop('state', ''),
            'zip_code': validated_data.pop('zip_code', ''),
            'country': validated_data.pop('country', ''),
        }
        
        # Create user
        user = User.objects.create_user(**validated_data)
        
        # Create profile with address details
        UserProfile.objects.create(user=user, **profile_data)
        
        return user


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    password2 = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2', 'first_name', 'last_name']

    def validate(self, data):
        if data['password'] != data.pop('password2'):
            raise serializers.ValidationError("Passwords do not match")
        return data

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        UserProfile.objects.create(user=user)
        return user


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'price_cents', 'image', 'count_in_stock', 'category', 'rating', 'created_at']
        read_only_fields = ['id', 'created_at']


class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'product', 'user', 'rating', 'title', 'comment', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']


class ProductDetailSerializer(serializers.ModelSerializer):
    reviews = ReviewSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = ['id', 'name', 'description', 'price_cents', 'image', 'count_in_stock', 'category', 'rating', 'reviews', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id', 'quantity', 'total', 'added_at']

    def get_total(self, obj):
        return obj.get_total()


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ['id', 'items', 'total', 'created_at', 'updated_at']

    def get_total(self, obj):
        return obj.get_total()


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    total = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'quantity', 'price_cents', 'total']

    def get_total(self, obj):
        return obj.get_total()


class OrderTrackingSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderTracking
        fields = ['tracking_number', 'carrier', 'status', 'last_update', 'estimated_delivery']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    user = UserSerializer(read_only=True)
    tracking = OrderTrackingSerializer(read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id', 'order_id', 'user', 'email', 'first_name', 'last_name', 
            'phone', 'address', 'city', 'state', 'zip_code', 'country',
            'items', 'subtotal', 'tax_cents', 'shipping_cents', 'total_cents', 
            'status', 'tracking', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'order_id', 'user', 'status', 'created_at', 'updated_at']

    def get_subtotal(self, obj):
        return obj.get_subtotal()


class OrderCreateSerializer(serializers.ModelSerializer):
    items = serializers.ListField(
        child=serializers.DictField(child=serializers.IntegerField()),
        write_only=True
    )

    class Meta:
        model = Order
        fields = [
            'email', 'first_name', 'last_name', 'phone', 'address',
            'city', 'state', 'zip_code', 'country', 'items', 'notes'
        ]

    def create(self, validated_data):
        items_data = validated_data.pop('items', [])
        order = Order.objects.create(**validated_data)
        
        total = 0
        for item_data in items_data:
            product_id = item_data.get('product')
            quantity = item_data.get('quantity', 1)
            try:
                product = Product.objects.get(pk=product_id)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    price_cents=product.price_cents
                )
                total += product.price_cents * quantity
            except Product.DoesNotExist:
                continue
        
        order.total_cents = total
        order.save()
        OrderTracking.objects.create(order=order)
        return order


class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['status', 'notes']
