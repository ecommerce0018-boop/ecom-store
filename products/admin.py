from django.contrib import admin
from .models import Product, Cart, CartItem


# ---------------- PRODUCT ADMIN ---------------- #

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "stock")


# ---------------- CART ADMIN ---------------- #

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("user", "created_at")


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("cart", "product", "quantity")