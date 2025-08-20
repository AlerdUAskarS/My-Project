from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import logout, authenticate, login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datetime import datetime, timedelta
from .models import Product, Basket
from .forms import ReviewForm
from django import forms


                    #-----REGISTER/LOGIN/LOGOUT-----#

def home(request):
    products = Product.objects.all().order_by('-created_at')[:10]
    new_threshold = datetime.now() - timedelta(days=3)
    return render(request, 'home.html', {'product': products, 'new_threshold': new_threshold})


def user_logout(request):
    logout(request)
    messages.info(request, "Ви вийшли з акаунту.")
    return redirect('login')

def register_user(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Реєстрація пройшла успішно. Увійдіть в акаунт.")
            return redirect('login')
        else:
            messages.error(request, "Будь ласка, виправте помилки у формі.")
    else:
        form = UserCreationForm()
    return render(request, 'register_user.html', {'form': form})


def register_admin(request):
    SECRET_ADMIN_KEY = 'YOUR_SECRET_ADMIN_KEY'  # заміни на свій ключ

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        secret_key = request.POST.get('secret_key', '')

        if secret_key != SECRET_ADMIN_KEY:
            messages.error(request, "Невірний секретний ключ для реєстрації адміна.")
        elif form.is_valid():
            user = form.save(commit=False)
            user.is_staff = True
            user.is_superuser = False
            user.save()
            messages.success(request, "Адмін успішно зареєстрований.")
            return redirect('login')
        else:
            messages.error(request, "Будь ласка, виправте помилки у формі.")
    else:
        form = UserCreationForm()
    return render(request, 'register_admin.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f"Вітаємо, {username}! Ви успішно увійшли.")
            return redirect('home')
        else:
            messages.error(request, "Неправильний логін або пароль.")
    return render(request, 'login.html')

                    #-----PRODUCT-----#

def add_product(request):
    if not request.user.is_authenticated:
        messages.error(request, 'Будь ласка, увійдіть у систему')
        return redirect('login')

    if request.method == 'POST':
        name = request.POST.get('name')
        price = request.POST.get('price')
        description = request.POST.get('description')
        image = request.FILES.get('image')
        new = request.POST.get('new') == 'on'

        if not (name and price and description):
            messages.error(request, 'Заповніть усі поля.')
            return render(request, 'add_product.html')

        try:
            price = float(price)
        except ValueError:
            messages.error(request, 'Некоректна ціна')
            return render(request, 'add_product.html')

        product = Product(
            name=name,
            price=price,
            description=description,
            image=image,
            owner=request.user,
            new = new
        )
        try:
            product.save()
            messages.success(request, 'Товар додано успішно!')
            return redirect('home')
        except Exception as e:
            messages.error(request, f'Помилка збереження: {e}')

    return render(request, 'add_product.html')

@login_required
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.user == product.seller or request.user.is_staff:
        product.delete()
    return redirect('home')

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    reviews = product.reviews.all().order_by('-created_at')

    # Збереження перегляду в сесії
    if request.user.is_authenticated:
        viewed = request.session.get('viewed_products', [])
        if product.id not in viewed:
            viewed.append(product.id)
            request.session['viewed_products'] = viewed

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.author = request.user
            review.save()
            return redirect('product_detail', product_id=product.id)
    else:
        form = ReviewForm()

    return render(request, 'product_detail.html', {
        'product': product,
        'form': form,
        'reviews': reviews
    })

                    # -----BASKET-----#

def add_to_basket(request, product_id):
    if not request.user.is_authenticated:
        messages.error(request, "Будь ласка, увійдіть, щоб додати товар у кошик.")
        return redirect('login')
    product = get_object_or_404(Product, id=product_id)
    count = int(request.POST.get('count', 1))
    basket_item, created = Basket.objects.get_or_create(user=request.user, product=product)
    if not created:
        basket_item.count += count
    else:
        basket_item.count = count
    basket_item.save()
    messages.success(request, f"Додано {count} шт. товару '{product.name}' у кошик.")
    return redirect('home')

@login_required
def basket_view(request):
    basket_items = Basket.objects.filter(user=request.user)
    return render(request, 'basket.html', {'basket_items': basket_items})

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    basket_item, created = Basket.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'count': 1}
    )
    if not created:
        basket_item.count += 1
        basket_item.save()

    return redirect('home')