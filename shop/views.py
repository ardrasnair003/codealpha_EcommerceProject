from django.shortcuts import render, redirect
from django.shortcuts import  get_object_or_404

from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .forms import ProductForm
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from .models import OrderDetils, OrderItem  # correct import

from .models import Register  # your custom user table if exists


def index(request):
    return render(request, 'Shop/home.html')

def login_view(request):
    if request.method == "POST":
        email_or_username = request.POST.get("email")
        password = request.POST.get("password")

        # Try Django admin authentication
        user = authenticate(username=email_or_username, password=password)
        if user is not None:
            login(request, user)
            if user.is_superuser:
                return redirect("admin_dashboard")
            else:
                return redirect("user_home")

        # Normal user login
        try:
            user_data = Register.objects.get(email=email_or_username)
            if user_data.password == password:  # plain text
                request.session["user_id"] = user_data.id
                return redirect("user_home")
            else:
                messages.error(request, "Invalid username or password.")
        except Register.DoesNotExist:
            messages.error(request, "Invalid username or password.")
        return redirect("login")

    return render(request, "shop/login.html")

# ✅ User home page
def user_home(request):
    if not request.user.is_authenticated:
        return redirect("login")
    return render(request, "user_home.html")

# ✅ Admin home page
def admin_dashboard(request):
    if not request.user.is_authenticated or not request.user.is_superuser:
        return redirect("login")
    return render(request, "shop/admin_dashboard.html")

# def admin_add_product(request):
#     if request.method == 'POST':
#         form = ProductForm(request.POST, request.FILES)
#         if form.is_valid():
#             form.save()
#             messages.success(request, 'Product added successfully!')
#             return redirect('admin_add_product')
#         else:
#             messages.error(request, 'Please correct the errors below.')
#     else:
#         form = ProductForm()
#     return render(request, 'Shop/admin_add_product.html', {'form': form})
@login_required
def order_list_view(request):
    if request.user.is_superuser:
        orders = OrderItem.objects.select_related('order', 'product', 'order__user').all().order_by('-id')
    else:
        user_id = request.session.get('user_id')
        user = get_object_or_404(Register, id=user_id)
        orders = OrderItem.objects.select_related('order', 'product').filter(order__user=user).order_by('-id')
    
    return render(request, 'Shop/order_list.html', {'orders': orders})