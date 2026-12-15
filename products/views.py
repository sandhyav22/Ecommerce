
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Avg, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProductReviewForm
from .models import Product, Category


def product_list(request):
    """
    Display active products with search, category filtering,
    average ratings, wishlist status, and pagination.
    """

    products = Product.objects.filter(is_active=True)

    # Category filtering
    category_slug = request.GET.get("category", "").strip()

    if category_slug:
        products = products.filter(category__slug=category_slug)

    # Product search
    query = request.GET.get("q", "").strip()

    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
        )

    # Calculate average product rating
    products = products.annotate(
        avg_rating=Avg("reviews__rating")
    ).order_by("-id")

    # Pagination
    paginator = Paginator(products, 12)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    # Categories for filter dropdown
    categories = Category.objects.all()

    # Wishlist products belonging to the logged-in user
    wishlist_product_ids = []

    if request.user.is_authenticated:
        wishlist_product_ids = list(
            request.user.wishlist_items.values_list(
                "product_id",
                flat=True
            )
        )

    context = {
        "page_obj": page_obj,
        "categories": categories,
        "query": query,
        "selected_category": category_slug,
        "wishlist_product_ids": wishlist_product_ids,
    }

    return render(
        request,
        "products/product_list.html",
        context
    )


def product_detail(request, slug):
    """
    Display product details, reviews, related products,
    and wishlist status.
    """

    product = get_object_or_404(
        Product,
        slug=slug,
        is_active=True
    )

    # Related products from the same category
    related_products = Product.objects.filter(
        category=product.category,
        is_active=True
    ).exclude(
        id=product.id
    )[:4]

    # Review submission
    if request.method == "POST":

        if not request.user.is_authenticated:
            return redirect("accounts:login")

        review_form = ProductReviewForm(request.POST)

        if review_form.is_valid():
            review = review_form.save(commit=False)

            review.product = product

            if not review.name:
                review.name = (
                    request.user.get_full_name()
                    or request.user.username
                )

            review.save()

            messages.success(
                request,
                "Thanks for your review!"
            )

            return redirect(
                "products:detail",
                slug=product.slug
            )

    else:
        initial = {}

        if request.user.is_authenticated:
            initial["name"] = (
                request.user.get_full_name()
                or request.user.username
            )

        review_form = ProductReviewForm(
            initial=initial
        )

    # Wishlist status
    wishlist_product_ids = []

    if request.user.is_authenticated:
        wishlist_product_ids = list(
            request.user.wishlist_items.values_list(
                "product_id",
                flat=True
            )
        )

    context = {
        "product": product,
        "related_products": related_products,
        "review_form": review_form,
        "wishlist_product_ids": wishlist_product_ids,
    }

    return render(
        request,
        "products/product_detail.html",
        context
    )
