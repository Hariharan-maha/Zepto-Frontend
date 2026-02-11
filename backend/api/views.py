import json
import stripe
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from django.utils import timezone

from rest_framework import generics, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from .models import (
    Product, Order, OrderItem, Cart, CartItem, 
    UserProfile, OrderTracking, Review, OTP
)
from .serializers import (
    ProductSerializer, OrderSerializer, OrderItemSerializer,
    UserSerializer, UserRegisterSerializer, UserProfileSerializer,
    CartSerializer, CartItemSerializer, ReviewSerializer,
    ProductDetailSerializer, OrderCreateSerializer, OrderStatusUpdateSerializer,
    OrderTrackingSerializer, SendOTPSerializer, VerifyOTPSerializer,
    OTPLoginSerializer, UserRegisterWithDetailsSerializer
)


# ============ AUTH ENDPOINTS ============

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def get_token(cls, user):
        token = super().get_token(user)
        token['username'] = user.username
        token['email'] = user.email
        return token


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = UserRegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        token_serializer = CustomTokenObtainPairSerializer(data={
            'username': request.data['username'],
            'password': request.data['password']
        })
        if token_serializer.is_valid():
            tokens = token_serializer.validated_data
            return Response({
                'user': UserSerializer(user).data,
                'access': tokens['access'],
                'refresh': tokens['refresh']
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_profile(request):
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    serializer = UserProfileSerializer(profile)
    return Response(serializer.data)


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    serializer = UserProfileSerializer(profile, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ============ OTP ENDPOINTS ============

@api_view(['POST'])
@permission_classes([AllowAny])
def send_otp(request):
    """Send OTP to user email"""
    serializer = SendOTPSerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data['email']
        full_name = serializer.validated_data.get('full_name', email)
        
        try:
            # Create OTP
            otp = OTP.create_otp(email)
            
            # Send email with OTP
            subject = "Your OTP for Registration"
            message = f"""
Hello {full_name},

Your One-Time Password (OTP) for registration is: {otp.otp_code}

This OTP will expire in 10 minutes.

Please do not share this OTP with anyone.

Best regards,
Zepto Team
"""
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            
            return Response({
                'message': 'OTP sent successfully',
                'email': email,
                'expires_in_minutes': 10
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({
                'error': f'Failed to send OTP: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def verify_otp(request):
    """Verify OTP sent to email"""
    serializer = VerifyOTPSerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data['email']
        otp_code = serializer.validated_data['otp_code']
        
        try:
            # Get latest OTP for this email
            otp = OTP.objects.filter(email=email, is_verified=False).latest('created_at')
        except OTP.DoesNotExist:
            return Response({
                'error': 'No valid OTP found for this email'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if OTP is expired
        if otp.is_expired():
            return Response({
                'error': 'OTP has expired. Please request a new one.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check attempts
        if otp.attempts >= 5:
            return Response({
                'error': 'Too many failed attempts. Please request a new OTP.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Verify OTP code
        if otp.otp_code != otp_code:
            otp.attempts += 1
            otp.save()
            return Response({
                'error': 'Invalid OTP code',
                'attempts_remaining': 5 - otp.attempts
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Mark as verified
        otp.is_verified = True
        otp.save()
        
        return Response({
            'message': 'OTP verified successfully',
            'email': email,
            'verified': True
        }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def register_with_otp(request):
    """Register user after OTP verification"""
    serializer = UserRegisterWithDetailsSerializer(data=request.data)
    if serializer.is_valid():
        email = request.data.get('email', serializer.validated_data.get('email'))
        
        # Check if OTP is verified
        try:
            otp = OTP.objects.get(email=email, is_verified=True)
        except OTP.DoesNotExist:
            return Response({
                'error': 'Please verify OTP first'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create user
        user = serializer.save()
        
        # Mark OTP with user and invalidate
        otp.user = user
        otp.save()
        
        # Get tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': 'User registered successfully',
            'user': UserSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_with_otp(request):
    """Login user with OTP (for existing users)"""
    serializer = OTPLoginSerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data['email']
        otp_code = serializer.validated_data['otp_code']
        
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({
                'error': 'User not found. Please register first.'
            }, status=status.HTTP_404_NOT_FOUND)
        
        try:
            otp = OTP.objects.filter(email=email, user=user, is_verified=False).latest('created_at')
        except OTP.DoesNotExist:
            return Response({
                'error': 'No valid OTP found. Please request a new one.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if expired
        if otp.is_expired():
            return Response({
                'error': 'OTP has expired. Please request a new one.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check attempts
        if otp.attempts >= 5:
            return Response({
                'error': 'Too many failed attempts.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Verify code
        if otp.otp_code != otp_code:
            otp.attempts += 1
            otp.save()
            return Response({
                'error': 'Invalid OTP',
                'attempts_remaining': 5 - otp.attempts
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Mark as verified
        otp.is_verified = True
        otp.save()
        
        # Create tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': 'Login successful',
            'user': UserSerializer(user).data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ============ PRODUCT ENDPOINTS ============

class ProductListView(generics.ListCreateAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]
    filterset_fields = ['category']
    search_fields = ['name', 'description']

    def get_queryset(self):
        queryset = Product.objects.all()
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)
        return queryset


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductDetailSerializer
    permission_classes = [AllowAny]


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_review(request, pk):
    product = get_object_or_404(Product, pk=pk)
    existing_review = Review.objects.filter(product=product, user=request.user).first()
    
    if existing_review:
        serializer = ReviewSerializer(existing_review, data=request.data, partial=True)
    else:
        serializer = ReviewSerializer(data=request.data)
    
    if serializer.is_valid():
        serializer.save(product=product, user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_reviews(request, pk):
    product = get_object_or_404(Product, pk=pk)
    reviews = product.reviews.all()
    serializer = ReviewSerializer(reviews, many=True)
    return Response(serializer.data)


# ============ CART ENDPOINTS ============

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def cart_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    
    if request.method == 'GET':
        serializer = CartSerializer(cart)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        product_id = request.data.get('product_id')
        quantity = int(request.data.get('quantity', 1))
        
        try:
            product = Product.objects.get(pk=product_id)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)
        
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity}
        )
        
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        
        serializer = CartSerializer(cart)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def cart_item_view(request, item_id):
    cart = get_object_or_404(Cart, user=request.user)
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
    
    if request.method == 'PUT':
        quantity = int(request.data.get('quantity', 1))
        if quantity <= 0:
            cart_item.delete()
        else:
            cart_item.quantity = quantity
            cart_item.save()
        
        serializer = CartSerializer(cart)
        return Response(serializer.data)
    
    elif request.method == 'DELETE':
        cart_item.delete()
        serializer = CartSerializer(cart)
        return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def clear_cart(request):
    cart = get_object_or_404(Cart, user=request.user)
    cart.items.all().delete()
    serializer = CartSerializer(cart)
    return Response(serializer.data)


# ============ ORDER ENDPOINTS ============

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
def get_order_detail(request, order_id):
    try:
        order = Order.objects.get(order_id=order_id)
        if order.user and order.user != request.user and not request.user.is_staff:
            return Response({'error': 'Unauthorized'}, status=status.HTTP_403_FORBIDDEN)
    except Order.DoesNotExist:
        return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
    
    serializer = OrderSerializer(order)
    return Response(serializer.data)


def send_order_confirmation_email(order):
    """Send order confirmation email to customer"""
    subject = f'Order Confirmation #{order.order_id}'
    html_message = f"""
    <h2>Thank you for your order!</h2>
    <p>Order ID: <strong>{order.order_id}</strong></p>
    <p>Email: <strong>{order.email}</strong></p>
    
    <h3>Shipping Address:</h3>
    <p>
        {order.first_name} {order.last_name}<br>
        {order.address}<br>
        {order.city}, {order.state} {order.zip_code}<br>
        {order.country}
    </p>
    
    <h3>Order Items:</h3>
    <table border="1" cellpadding="10">
        <tr>
            <th>Product</th>
            <th>Quantity</th>
            <th>Price</th>
            <th>Total</th>
        </tr>
    """
    
    for item in order.items.all():
        html_message += f"""
        <tr>
            <td>{item.product.name}</td>
            <td>{item.quantity}</td>
            <td>${item.price_cents / 100:.2f}</td>
            <td>${item.get_total() / 100:.2f}</td>
        </tr>
        """
    
    html_message += f"""
    </table>
    
    <h3>Order Summary:</h3>
    <p>Subtotal: ${order.get_subtotal() / 100:.2f}</p>
    <p>Tax: ${order.tax_cents / 100:.2f}</p>
    <p>Shipping: ${order.shipping_cents / 100:.2f}</p>
    <p><strong>Total: ${order.total_cents / 100:.2f}</strong></p>
    
    <p>We will notify you once your order is shipped!</p>
    """
    
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [order.email],
        html_message=html_message,
        fail_silently=True,
    )


def send_order_shipped_email(order):
    """Send order shipped email to customer"""
    tracking = order.tracking if hasattr(order, 'tracking') else None
    subject = f'Your order #{order.order_id} has been shipped!'
    
    html_message = f"""
    <h2>Your order has been shipped!</h2>
    <p>Order ID: <strong>{order.order_id}</strong></p>
    """
    
    if tracking and tracking.tracking_number:
        html_message += f"""
        <p>Tracking Number: <strong>{tracking.tracking_number}</strong></p>
        <p>Carrier: <strong>{tracking.carrier}</strong></p>
        """
    
    html_message += """
    <p>We'll send you another notification when your order is delivered.</p>
    """
    
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [order.email],
        html_message=html_message,
        fail_silently=True,
    )


def send_order_delivered_email(order):
    """Send order delivered email to customer"""
    subject = f'Your order #{order.order_id} has been delivered!'
    
    html_message = f"""
    <h2>Your order has been delivered!</h2>
    <p>Order ID: <strong>{order.order_id}</strong></p>
    <p>Thank you for shopping with us. We hope you enjoy your purchase!</p>
    <p>Please leave a review to help other customers.</p>
    """
    
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [order.email],
        html_message=html_message,
        fail_silently=True,
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def create_checkout_session(request):
    if request.method != 'POST':
        return Response({'error': 'POST required'}, status=status.HTTP_400_BAD_REQUEST)

    data = request.data
    items = data.get('items', [])
    email = data.get('email')
    first_name = data.get('first_name', '')
    last_name = data.get('last_name', '')
    phone = data.get('phone', '')
    address = data.get('address', '')
    city = data.get('city', '')
    state = data.get('state', '')
    zip_code = data.get('zip_code', '')
    country = data.get('country', '')
    
    success_url = data.get('success_url') or f'{settings.FRONTEND_URL}/order-confirmation'
    cancel_url = data.get('cancel_url') or f'{settings.FRONTEND_URL}/cart'

    if not items:
        return Response({'error': 'No items provided'}, status=status.HTTP_400_BAD_REQUEST)

    stripe.api_key = settings.STRIPE_SECRET_KEY

    # Create order locally
    order = Order.objects.create(
        email=email or 'guest@example.com',
        first_name=first_name,
        last_name=last_name,
        phone=phone,
        address=address,
        city=city,
        state=state,
        zip_code=zip_code,
        country=country,
        user=request.user if request.user.is_authenticated else None
    )
    
    line_items = []
    total = 0
    for it in items:
        pid = it.get('product')
        qty = int(it.get('quantity', 1))
        try:
            product = Product.objects.get(pk=pid)
        except Product.DoesNotExist:
            continue
        
        price = product.price_cents
        OrderItem.objects.create(order=order, product=product, quantity=qty, price_cents=price)
        total += price * qty
        
        line_items.append({
            'price_data': {
                'currency': 'usd',
                'product_data': {'name': product.name, 'description': product.description},
                'unit_amount': price,
            },
            'quantity': qty,
        })

    order.total_cents = total
    order.save()
    OrderTracking.objects.create(order=order)

    try:
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=line_items,
            mode='payment',
            success_url=success_url + f'?session_id={{CHECKOUT_SESSION_ID}}&order_id={order.order_id}',
            cancel_url=cancel_url,
            customer_email=email,
            metadata={'order_id': str(order.id)},
        )
    except Exception as e:
        order.delete()
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    order.stripe_session_id = session.id
    order.save()

    return Response({'sessionId': session.id, 'url': session.url, 'order_id': order.order_id})


@csrf_exempt
@require_http_methods(["POST"])
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE', '')
    endpoint_secret = settings.STRIPE_WEBHOOK_SECRET
    stripe.api_key = settings.STRIPE_SECRET_KEY

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, endpoint_secret) if endpoint_secret else json.loads(payload)
    except Exception as e:
        return HttpResponse(status=400)

    # Handle the checkout.session.completed event
    if event and event.get('type') == 'checkout.session.completed':
        sess = event.get('data', {}).get('object', {})
        session_id = sess.get('id')
        metadata = sess.get('metadata', {})
        order_id = metadata.get('order_id') or None
        if order_id:
            try:
                order = Order.objects.get(id=order_id)
                order.status = 'paid'
                order.save()
                send_order_confirmation_email(order)
            except Order.DoesNotExist:
                pass

    return HttpResponse(status=200)


@api_view(['POST'])
@permission_classes([AllowAny])
def verify_payment(request):
    """Verify payment status after Stripe checkout"""
    session_id = request.data.get('session_id')
    order_id = request.data.get('order_id')
    
    if not session_id or not order_id:
        return Response({'error': 'Missing session_id or order_id'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        order = Order.objects.get(order_id=order_id)
    except Order.DoesNotExist:
        return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
    
    stripe.api_key = settings.STRIPE_SECRET_KEY
    
    try:
        session = stripe.checkout.Session.retrieve(session_id)
        if session.payment_status == 'paid':
            order.status = 'paid'
            order.stripe_session_id = session_id
            order.save()
            send_order_confirmation_email(order)
            
            # Clear user cart if authenticated
            if request.user.is_authenticated:
                cart = Cart.objects.filter(user=request.user).first()
                if cart:
                    cart.items.all().delete()
            
            serializer = OrderSerializer(order)
            return Response(serializer.data)
        else:
            return Response({'status': session.payment_status}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ============ ADMIN ENDPOINTS ============

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_order_status(request, order_id):
    """Update order status (admin only)"""
    if not request.user.is_staff:
        return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        order = Order.objects.get(order_id=order_id)
    except Order.DoesNotExist:
        return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
    
    serializer = OrderStatusUpdateSerializer(order, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        
        # Send email notifications based on status
        if order.status == 'shipped':
            send_order_shipped_email(order)
        elif order.status == 'delivered':
            send_order_delivered_email(order)
        
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_all_orders(request):
    """Get all orders (admin only)"""
    if not request.user.is_staff:
        return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)
    
    orders = Order.objects.all().order_by('-created_at')
    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def admin_create_product(request):
    """Create product (admin only)"""
    if not request.user.is_staff:
        return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)
    
    serializer = ProductSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def bulk_create_products(request):
    """Bulk create products from CSV or JSON (admin only)"""
    if not request.user.is_staff:
        return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)
    
    products_data = request.data.get('products', [])
    created = []
    
    for product_data in products_data:
        serializer = ProductSerializer(data=product_data)
        if serializer.is_valid():
            serializer.save()
            created.append(serializer.data)
    
    return Response({'created': created}, status=status.HTTP_201_CREATED)
