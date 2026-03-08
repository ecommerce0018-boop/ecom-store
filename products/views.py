from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Product, Cart, CartItem, Order, OrderItem


def home(request):
    products = Product.objects.all()

    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if cart:
            cart_count = sum(item.quantity for item in cart.items.all())
        else:
            cart_count = 0
    else:
        cart_count = 0

    context = {
        'products': products,
        'cart_count': cart_count,
    }

    return render(request, 'products/home.html', context)


def product_detail(request, id):
    product = get_object_or_404(Product, id=id)

    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if cart:
            cart_count = sum(item.quantity for item in cart.items.all())
        else:
            cart_count = 0
    else:
        cart_count = 0

    context = {
        'product': product,
        'cart_count': cart_count,
    }

    return render(request, 'products/detail.html', context)


# ---------------- ADD TO CART ---------------- #

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart, created = Cart.objects.get_or_create(user=request.user)

    cart_item, item_created = CartItem.objects.get_or_create(
        cart=cart,
        product=product
    )

    if not item_created:
        cart_item.quantity += 1
        cart_item.save()

    if request.GET.get('buy_now'):
        return redirect('checkout')

    return redirect('home')


# ---------------- VIEW CART PAGE ---------------- #

@login_required
def view_cart(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.all()

    total_price = sum(item.total_price() for item in cart_items)
    cart_count = sum(item.quantity for item in cart_items)

    context = {
        'cart_items': cart_items,
        'total_price': total_price,
        'cart_count': cart_count,
    }

    return render(request, 'products/cart.html', context)


# ---------------- REMOVE FROM CART ---------------- #

@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(
        CartItem,
        id=item_id,
        cart__user=request.user
    )
    cart_item.delete()
    return redirect('view_cart')


# ---------------- UPDATE CART QUANTITY ---------------- #

@login_required
def update_cart_quantity(request, item_id, action):
    cart_item = get_object_or_404(
        CartItem,
        id=item_id,
        cart__user=request.user
    )

    if action == 'increase':
        cart_item.quantity += 1
    elif action == 'decrease':
        if cart_item.quantity > 1:
            cart_item.quantity -= 1

    cart_item.save()

    return redirect('view_cart')


# ---------------- CHECKOUT ---------------- #

@login_required
def checkout(request):
    cart = Cart.objects.filter(user=request.user).first()

    if not cart or not cart.items.exists():
        return redirect('view_cart')

    cart_items = cart.items.all()
    total_amount = sum(item.total_price() for item in cart_items)

    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        address = request.POST.get('address')
        phone = request.POST.get('phone')

        order = Order.objects.create(
            user=request.user,
            name=name,
            email=email,
            address=address,
            phone=phone,
            total_amount=total_amount
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )

        cart.items.all().delete()

        return redirect('order_success')

    return render(request, 'products/checkout.html', {
        'cart_items': cart_items,
        'total_price': total_amount
    })


# ---------------- ORDER SUCCESS ---------------- #

@login_required
def order_success(request):
    return render(request, 'products/order_success.html')