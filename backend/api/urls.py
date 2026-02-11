from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    # Authentication
    path('auth/register/', views.register, name='register'),
    path('auth/login/', views.CustomTokenObtainPairView.as_view(), name='login'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('auth/profile/', views.get_profile, name='get-profile'),
    path('auth/profile/update/', views.update_profile, name='update-profile'),
    
    # OTP Authentication
    path('auth/send-otp/', views.send_otp, name='send-otp'),
    path('auth/verify-otp/', views.verify_otp, name='verify-otp'),
    path('auth/register-with-otp/', views.register_with_otp, name='register-with-otp'),
    path('auth/login-with-otp/', views.login_with_otp, name='login-with-otp'),
    
    # Products
    path('products/', views.ProductListView.as_view(), name='product-list'),
    path('products/<int:pk>/', views.ProductDetailView.as_view(), name='product-detail'),
    path('products/<int:pk>/reviews/', views.get_reviews, name='product-reviews'),
    path('products/<int:pk>/reviews/add/', views.add_review, name='add-review'),
    
    # Cart
    path('cart/', views.cart_view, name='cart'),
    path('cart/items/<int:item_id>/', views.cart_item_view, name='cart-item'),
    path('cart/clear/', views.clear_cart, name='clear-cart'),
    
    # Orders
    path('orders/', views.get_orders, name='orders'),
    path('orders/<str:order_id>/', views.get_order_detail, name='order-detail'),
    path('orders/create-checkout-session/', views.create_checkout_session, name='create-checkout-session'),
    path('orders/verify-payment/', views.verify_payment, name='verify-payment'),
    
    # Stripe Webhook
    path('webhook/', views.stripe_webhook, name='stripe-webhook'),
    
    # Admin
    path('admin/orders/', views.get_all_orders, name='admin-orders'),
    path('admin/orders/<str:order_id>/update-status/', views.update_order_status, name='update-order-status'),
    path('admin/products/create/', views.admin_create_product, name='admin-create-product'),
    path('admin/products/bulk-create/', views.bulk_create_products, name='admin-bulk-create-products'),
]
