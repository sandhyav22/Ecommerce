
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from products.models import Product
from .models import WishlistItem


@login_required
@require_POST
def wishlist_toggle(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    item, created = WishlistItem.objects.get_or_create(
        user=request.user,
        product=product
    )

    if not created:
        item.delete()

    next_url = (
        request.POST.get("next")
        or request.META.get("HTTP_REFERER")
    )

    return redirect(next_url or "wishlist:list")


@login_required
def wishlist_list(request):
    items = WishlistItem.objects.filter(
        user=request.user
    ).select_related("product")

    return render(
        request,
        "wishlist/wishlist_list.html",
        {"items": items}
    )
