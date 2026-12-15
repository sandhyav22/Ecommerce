
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from products.models import Product
from .cart import Cart


@require_POST
def cart_add(request, product_id):
    cart = Cart(request)

    product = get_object_or_404(
        Product,
        id=product_id,
        is_active=True
    )

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity < 1:
        quantity = 1

    if quantity > product.stock:
        quantity = product.stock

    if quantity > 0:
        cart.add(
            product=product,
            quantity=quantity
        )

    return redirect("cart:detail")


@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)

    product = get_object_or_404(
        Product,
        id=product_id
    )

    cart.remove(product)

    return redirect("cart:detail")


def cart_detail(request):
    cart = Cart(request)

    return render(
        request,
        "cart/cart_detail.html",
        {"cart": cart}
    )
