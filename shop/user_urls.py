from django.urls import path
from . import user_views

urlpatterns = [
    path('register/', user_views.register_view, name='register'),
    # path('login/', user_views.login_view, name='login'),
    path('home/', user_views.user_home, name='user_home'),
    path('user_home/', user_views.user_home, name='user_home'),
    path('user_products/', user_views.user_products, name='user_products'),
    path('products/', user_views.user_products, name='user_products'),
    path('add_to_cart/<int:product_id>/', user_views.add_to_cart, name='add_to_cart'),
    path('cart/', user_views.view_cart, name='view_cart'),
    path('update-cart/<int:cart_id>/', user_views.update_cart, name='update_cart'),
    path('remove-from-cart/<int:cart_id>/', user_views.remove_from_cart, name='remove_from_cart'),
    
   path('place-order/<int:product_id>/', user_views.place_order, name='place_order'),
   path('user_details/<int:product_id>/<int:quantity>/', user_views.user_details, name='user_details'),
   path('user_details_cart/', user_views.user_details_cart, name='user_details_cart'),

    path('confirm_order/', user_views.confirm_order, name="confirm_order"),

   path('order_confirmed/', user_views.order_confirmed, name='order_confirmed'),
   path('view_orders/', user_views.view_orders, name='view_orders'),



]
