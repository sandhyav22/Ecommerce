
from decimal import Decimal

import razorpay

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import ObjectDoesNotExist
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, DecimalField, F, Q, Sum, ExpressionWrapper
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from cart.cart import Cart
from .emails import (
    send_order_confirmation_email,
    send_order_status_update_email,
)
from .forms import OrderCreateForm, OrderStatusUpdateForm
from .models import Order, OrderItem
from .razorpay_client import get_client


staff_required = user_passes_test(
    lambda user: user.is_active and user.is_staff
)



def order_create(request):
    cart = Cart(request)

    if len(cart) == 0:
        return redirect("cart:detail")

    if request.method == "POST":
        form = OrderCreateForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                order = form.save(commit=False)

                if request.user.is_authenticated:
                    order.user = request.user

                order.save()

                # Save delivery address to the user's profile.
                if (
                    request.user.is_authenticated
                    and form.cleaned_data.get("save_address")
                ):
                    try:
                        profile = request.user.profile
                    except ObjectDoesNotExist:
                        profile = None

                    if profile:
                        address_parts = [
                            order.address_line1,
                            order.address_line2,
                            order.city,
                            order.state,
                            order.postal_code,
                        ]

                        profile.address = "\n".join(
                            part.strip()
                            for part in address_parts
                            if part and part.strip()
                        )

                        profile.save(update_fields=["address"])

                # Create order items.
                for item in cart:
                    OrderItem.objects.create(
                        order=order,
                        product=item["product"],
                        price=item["price"],
                        quantity=item["quantity"],
                    )

            # Keep cart until payment is verified.
            return redirect(
                "orders:payment",
                order_id=order.id,
            )

    else:
        initial = {}

        if request.user.is_authenticated:
            initial["full_name"] = (
                request.user.get_full_name()
                or request.user.username
            )

            initial["email"] = request.user.email
            initial["phone"] = request.user.phone

            try:
                profile = request.user.profile
            except ObjectDoesNotExist:
                profile = None

            if profile:
                # Profile has one address field,
                # so load it into the first checkout address field.
                initial["address_line1"] = profile.address

        form = OrderCreateForm(initial=initial)

    return render(
        request,
        "orders/order_create.html",
        {
            "cart": cart,
            "form": form,
        },
    )



def payment_process(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    # Prevent an authenticated user from accessing another user's order.
    if order.user_id and (
        not request.user.is_authenticated
        or order.user_id != request.user.id
    ):
        return render(
            request,
            "orders/payment_failed.html",
            {"order": order},
            status=403,
        )

    if order.status != Order.Status.PENDING:
        return redirect(
            "orders:complete",
            order_id=order.id,
        )

    if not order.razorpay_order_id:
        amount_paise = int(order.get_total_cost() * 100)

        client = get_client()

        razorpay_order = client.order.create(
            {
                "amount": amount_paise,
                "currency": "INR",
                "receipt": f"order_rcpt_{order.id}",
                "payment_capture": 1,
            }
        )

        order.razorpay_order_id = razorpay_order["id"]
        order.save(update_fields=["razorpay_order_id"])

    context = {
        "order": order,
        "razorpay_key_id": settings.RAZORPAY_KEY_ID,
        "amount_paise": int(order.get_total_cost() * 100),
        "callback_url": request.build_absolute_uri(
            reverse(
                "orders:payment_verify",
                args=[order.id],
            )
        ),
    }

    return render(
        request,
        "orders/payment_process.html",
        context,
    )


@require_POST
def payment_verify(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    # Check ownership for logged-in orders.
    if order.user_id and (
        not request.user.is_authenticated
        or order.user_id != request.user.id
    ):
        return render(
            request,
            "orders/payment_failed.html",
            {"order": order},
            status=403,
        )

    # Avoid processing the same order payment again.
    if order.status == Order.Status.PAID:
        return redirect(
            "orders:complete",
            order_id=order.id,
        )

    params = {
        "razorpay_order_id": request.POST.get(
            "razorpay_order_id"
        ),
        "razorpay_payment_id": request.POST.get(
            "razorpay_payment_id"
        ),
        "razorpay_signature": request.POST.get(
            "razorpay_signature"
        ),
    }

    # Check that all payment details are present.
    if not all(params.values()):
        return render(
            request,
            "orders/payment_failed.html",
            {"order": order},
        )

    # Ensure the submitted Razorpay order matches our stored order.
    if params["razorpay_order_id"] != order.razorpay_order_id:
        return render(
            request,
            "orders/payment_failed.html",
            {"order": order},
        )

    client = get_client()

    try:
        client.utility.verify_payment_signature(params)

    except razorpay.errors.SignatureVerificationError:
        return render(
            request,
            "orders/payment_failed.html",
            {"order": order},
        )

    # Mark the order as paid only after signature verification.
    order.razorpay_payment_id = params["razorpay_payment_id"]
    order.razorpay_signature = params["razorpay_signature"]
    order.status = Order.Status.PAID

    order.save(
        update_fields=[
            "razorpay_payment_id",
            "razorpay_signature",
            "status",
            "updated_at",
        ]
    )

    # Clear the cart only after successful payment verification.
    cart = Cart(request)
    cart.clear()

    send_order_confirmation_email(
        order,
        request=request,
    )

    return redirect(
        "orders:complete",
        order_id=order.id,
    )


def order_complete(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    if order.user_id and (
        not request.user.is_authenticated
        or order.user_id != request.user.id
    ):
        return render(
            request,
            "orders/order_complete.html",
            {"order": order},
            status=403,
        )

    return render(
        request,
        "orders/order_complete.html",
        {"order": order},
    )


@login_required
def order_history(request):
    orders = Order.objects.filter(
        user=request.user
    )

    return render(
        request,
        "orders/order_history.html",
        {"orders": orders},
    )


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user,
    )

    return render(
        request,
        "orders/order_detail.html",
        {"order": order},
    )


@staff_required
def dashboard_order_list(request):
    orders = Order.objects.all().select_related("user")

    status_filter = request.GET.get("status")

    if status_filter:
        orders = orders.filter(status=status_filter)

    query = request.GET.get("q")

    if query:
        orders = orders.filter(
            Q(full_name__icontains=query)
            | Q(email__icontains=query)
        )

    # Calculate revenue using price multiplied by quantity.
    item_revenue = ExpressionWrapper(
        F("items__price") * F("items__quantity"),
        output_field=DecimalField(
            max_digits=12,
            decimal_places=2,
        ),
    )

    stats = Order.objects.aggregate(
        total_orders=Count("id"),
        total_revenue=Sum(item_revenue),
    )

    status_counts = (
        Order.objects.values("status")
        .annotate(count=Count("id"))
    )

    paginator = Paginator(orders, 20)
    page_obj = paginator.get_page(
        request.GET.get("page")
    )

    return render(
        request,
        "orders/dashboard_order_list.html",
        {
            "page_obj": page_obj,
            "statuses": Order.Status.choices,
            "selected_status": status_filter or "",
            "query": query or "",
            "stats": stats,
            "status_counts": status_counts,
        },
    )


@staff_required
def dashboard_order_detail(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
    )

    if request.method == "POST":
        old_status = order.status

        form = OrderStatusUpdateForm(
            request.POST,
            instance=order,
        )

        if form.is_valid():
            updated_order = form.save()

            if updated_order.status != old_status:
                send_order_status_update_email(
                    updated_order,
                    request=request,
                )

            messages.success(
                request,
                f"Order #{order.id} status updated.",
            )

            return redirect(
                "orders:dashboard_detail",
                order_id=order.id,
            )

    else:
        form = OrderStatusUpdateForm(
            instance=order,
        )

    return render(
        request,
        "orders/dashboard_order_detail.html",
        {
            "order": order,
            "form": form,
        },
    )
