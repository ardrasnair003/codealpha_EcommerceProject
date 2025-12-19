from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib.auth import login, authenticate
from django.contrib.auth.models import User

from django.contrib import messages
from django import forms
from .models import Register
from django.contrib.auth.hashers import make_password
from django.contrib.auth.hashers import check_password
from .models import Product
from .models import Product, Cart, UserDetails,Order, OrderItem





class RegisterForm(forms.ModelForm):
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm password'})
    )

    class Meta:
        model = Register
        fields = ['username', 'email', 'mobile', 'address', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter username'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter email'}),
            'mobile': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter mobile number'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter address', 'rows': 3}),
            'password': forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter password'}),
        }


    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match")
        return cleaned_data
    
def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            
            # 1️⃣ Create a Django User (auth_user table)
            django_user = User.objects.create_user(
                username=data['username'],
                email=data['email'],
                password=data['password']  # password will be hashed automatically
            )
            
            # 2️⃣ Save in your custom Register model (optional, for extra fields)
            user = form.save(commit=False)
            user.password = data['password']  # store plain password if needed
            user.save()
            
            messages.success(request, "Registration successful! Please log in.")
            return redirect('login')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = RegisterForm()
    
    return render(request, 'Shop/register.html', {'form': form})


# def login_view(request):
#     if request.method == 'POST':
#         email = request.POST.get('email').strip().lower()
#         password = request.POST.get('password').strip()

#         try:
#             # Find user by email
#             user = Register.objects.get(email=email)

#             # Compare password (assuming plain-text password for now)
#             if user.password == password:
#                 # Store session data
#                 request.session['user_id'] = user.id
#                 request.session['username'] = user.username

#                 messages.success(request, f"Welcome back, {user.username}! 👋")
#                 return redirect('user_home')
#             else:
#                 messages.error(request, "❌ Invalid email or password.")
#         except Register.DoesNotExist:
#             messages.error(request, "❌ Invalid email or password.")

#     return render(request, 'Shop/login.html')



@login_required
def user_home(request):
    # Get current user from session
    user_id = request.session.get('user_id')
    user = get_object_or_404(Register, id=user_id)

    # Only fetch orders for this user
    orders = OrderItem.objects.select_related('order', 'product').filter(order__user=user).order_by('-id')

    return render(request, 'Shop/user_home.html', {'orders': orders})


# def user_home(request):
#     username = request.session.get('username', None)
#     return render(request, 'Shop/home.html', {'username': username})

# --- Display all products to customers ---
def user_products(request):
    products = Product.objects.all()
    return render(request, 'Shop/user_products.html', {'products': products})

@login_required
def add_to_cart(request, product_id):
    user_id = request.session.get('user_id')
    user = get_object_or_404(Register, id=user_id)
    
    product = get_object_or_404(Product, id=product_id)
    
    if product.stock <= 0:
        messages.warning(request, f"'{product.name}' is out of stock!")
        return redirect('user_products')  # your product listing page

    cart_item, created = Cart.objects.get_or_create(user=user, product=product)
    if not created:
        if cart_item.quantity + 1 > product.stock:
            messages.warning(request, f"Only {product.stock} items available for '{product.name}'.")
        else:
            cart_item.quantity += 1
            cart_item.save()
    else:
        cart_item.quantity = 1
        cart_item.save()

    return redirect('view_cart')


# --- Add to Cart  ---
# @login_required
# def add_to_cart(request, product_id):
#     # Get logged-in custom user
#     user_id = request.session.get('user_id')  # Assuming you store user ID in session
#     if not user_id:
#         messages.error(request, "You must be logged in to add items to the cart.")
#         return redirect('login')

#     user = get_object_or_404(Register, id=user_id)  # Use Register, not User
#     product = get_object_or_404(Product, id=product_id)

#     # Check if already in cart
#     cart_item, created = Cart.objects.get_or_create(user=user, product=product)
#     if not created:
#         if cart_item.quantity + 1 > product.stock:
#             messages.warning(request, f"Only {product.stock} items available for '{product.name}'.")
#         else:
#             cart_item.quantity += 1
#             cart_item.save()
#     else:
#         cart_item.quantity = 1
#         cart_item.save()

#     return redirect('view_cart')
@login_required
def view_cart(request):
    user_id = request.session.get('user_id')
    user = get_object_or_404(Register, id=user_id)

    cart_items = Cart.objects.filter(user=user)

    # Adjust quantity if exceeds stock
    for item in cart_items:
        if item.quantity > item.product.stock:
            messages.warning(
                request,
                f"Only {item.product.stock} items available for '{item.product.name}'. Quantity adjusted."
            )
            item.quantity = item.product.stock
            item.save()

    total = sum(item.subtotal for item in cart_items)
    return render(request, 'Shop/cart.html', {'cart_items': cart_items, 'total': total})


@login_required
def update_cart(request, cart_id):
    if request.method == 'POST':
        user_id = request.session.get('user_id')
        user = get_object_or_404(Register, id=user_id)

        cart_item = get_object_or_404(Cart, id=cart_id, user=user)
        qty = int(request.POST.get('quantity', 1))

        if qty > cart_item.product.stock:
            qty = cart_item.product.stock

        cart_item.quantity = qty
        cart_item.save()

        total = sum(item.subtotal for item in Cart.objects.filter(user=user))

        return JsonResponse({
            'subtotal': cart_item.subtotal,
            'total': total
        })

@login_required
def remove_from_cart(request, cart_id):
    user_id = request.session.get('user_id')
    user = get_object_or_404(Register, id=user_id)

    item = get_object_or_404(Cart, id=cart_id, user=user)
    item.delete()
    return redirect('view_cart')


 #--- Place Order ---
def place_order(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))

        # Check stock availability
        if quantity > product.stock:
            messages.error(request, f"Only {product.stock} items available in stock.")
            return redirect('add_to_cart', product_id=product.id)

        # Redirect to user details page
        return redirect('user_details', product_id=product.id, quantity=quantity)

    return redirect('user_products')


def user_details(request, product_id, quantity):
    if 'user_id' not in request.session:
        messages.error(request, "Please login first.")
        return redirect('login')

    product = get_object_or_404(Product, id=product_id)
    user = get_object_or_404(Register, id=request.session['user_id'])
    total = product.price * int(quantity)
     

    return render(request, 'Shop/order_details.html', {
        'product': product,
        'quantity': quantity,
        'total': total,
        'user': user,
    })
    
    
@login_required
def user_details_cart(request):
    if 'user_id' not in request.session:
        messages.error(request, "Please login first.")
        return redirect('login')

    user = get_object_or_404(Register, id=request.session['user_id'])
    cart_items = Cart.objects.filter(user_id=request.session['user_id'])
    total = sum(item.subtotal for item in cart_items)

    return render(request, 'Shop/user_details.html', {
        'cart_items': cart_items,
        'total': total,
        'user': user,
    })
    
@login_required
def confirm_order(request):
    if request.method == 'POST':
        
        # Get session Register user
        user_id = request.session.get('user_id')
        user = get_object_or_404(Register, id=user_id)

        # Get cart items
        cart_items = Cart.objects.filter(user=user)

        print("DEBUG: CART ITEMS FOUND =", cart_items.count())

        if not cart_items.exists():
            print("DEBUG: CART EMPTY")
            messages.error(request, "Your cart is empty.")
            return redirect('view_cart')

        # Create order
        order = Order.objects.create(
            user=user,
            total=sum(item.subtotal for item in cart_items),
            address=request.POST.get('address'),
            district=request.POST.get('district'),
            pincode=request.POST.get('pincode'),
            state=request.POST.get('state'),
            location=request.POST.get('location'),
            payment_method=request.POST.get('payment_method')
        )

        # Process each item
        for item in cart_items:

            print("DEBUG: Processing cart item:", item.product.name)
            print("  Current DB Stock:", item.product.stock)
            print("  Quantity Ordered:", item.quantity)

            product = Product.objects.get(id=item.product.id)

            before = product.stock
            product.stock = product.stock - item.quantity
            product.save()

            print("  Stock BEFORE:", before)
            print("  Stock AFTER:", product.stock)

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=item.quantity,
                total_price=item.subtotal
            )

        # Clear cart
        cart_items.delete()
        print("DEBUG: CART CLEARED")

        messages.success(request, "Order placed successfully!")
        return redirect('order_confirmed')

    return redirect('view_cart')




# # Step 2: Place final order (save details and reduce stock)
# @login_required
# def confirm_order(request):
#     if request.method == 'POST':
#         # Get the logged-in Django User
#         auth_user = request.user  

#         # Find the corresponding Register user
#         try:
#             user = Register.objects.get(username=auth_user.username)
#         except Register.DoesNotExist:
#             messages.error(request, "User not found in Register table.")
#             return redirect('view_cart')

#         # Get other form data
#         address = request.POST.get('address')
#         district = request.POST.get('district')
#         pincode = request.POST.get('pincode')
#         state = request.POST.get('state')
#         location = request.POST.get('location')
#         payment_method = request.POST.get('payment_method')

#         # Calculate total from cart
#         cart_items = Cart.objects.filter(user=auth_user)
#         total = sum(item.subtotal for item in cart_items)

#         # Create order
#         order = Order.objects.create(
#             user=user,  # <-- your Register instance
#             total=total,
#             address=address,
#             district=district,
#             pincode=pincode,
#             state=state,
#             location=location,
#             payment_method=payment_method
#         )

#         # Optionally clear cart
#         cart_items.delete()

#         return redirect('order_confirmed')

#     return redirect('view_cart')


def order_confirmed(request):
    return render(request, 'Shop/order_confirmed.html')


@login_required
def view_orders(request):
    user = Register.objects.get(username=request.user.username)
    orders = Order.objects.filter(user=user).order_by('-created_at')
    return render(request, 'Shop/view_orders.html', {'orders': orders})
