
import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string


logger = logging.getLogger(__name__)


def send_order_confirmation_email(order, request=None):
    """
    Send the order confirmation email.
    Never raises an exception.
    Returns False if email sending fails.
    """
    try:
        order_url = _build_order_url(order, request)

        context = {
            "order": order,
            "order_url": order_url,
        }

        text_body = render_to_string(
            "orders/emails/order_confirmation.txt",
            context
        )

        html_body = render_to_string(
            "orders/emails/order_confirmation.html",
            context
        )

        return _send(
            subject=f"Order Confirmation - Order #{order.id}",
            to=[order.email],
            text_body=text_body,
            html_body=html_body,
        )

    except Exception:
        logger.exception(
            "Failed to prepare order confirmation email for order %s",
            order.id
        )
        return False


def send_order_status_update_email(order, request=None):
    """Send an order status update email."""

    try:
        order_url = _build_order_url(order, request)

        context = {
            "order": order,
            "order_url": order_url,
        }

        text_body = render_to_string(
            "orders/emails/order_status_update.txt",
            context
        )

        return _send(
            subject=(
                f"Order #{order.id} - status updated to "
                f"{order.get_status_display()}"
            ),
            to=[order.email],
            text_body=text_body,
            html_body=None,
        )

    except Exception:
        logger.exception(
            "Failed to prepare order status email for order %s",
            order.id
        )
        return False


def _build_order_url(order, request):
    from django.urls import reverse

    if order.user_id:
        path = reverse(
            "orders:detail",
            args=[order.id]
        )
    else:
        path = reverse(
            "orders:complete",
            args=[order.id]
        )

    if request is not None:
        return request.build_absolute_uri(path)

    site_url = getattr(settings, "SITE_URL", "")

    return f"{site_url}{path}"


def _send(subject, to, text_body, html_body=None):
    try:
        msg = EmailMultiAlternatives(
            subject=subject,
            body=text_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=to,
        )

        if html_body:
            msg.attach_alternative(
                html_body,
                "text/html"
            )

        msg.send(fail_silently=False)

        return True

    except Exception:
        logger.exception(
            "Failed to send order email to %s",
            to
        )
        return False
