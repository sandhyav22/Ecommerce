from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import ContactForm



# ---------------------------------------------------------------
# Edit your real business details here. They are shown on every
# support page (Help Center, FAQs, Privacy, Terms, Returns).
# ---------------------------------------------------------------
SUPPORT = {
    "store_name": "E-Basket",
    "address": "Your Business Address, City, State, India",
    "phone": "+91 XXXXX XXXXX",
    "email": "support@yourdomain.com",
    "hours": "Monday - Saturday: 9 AM - 8 PM",
    "last_updated": "December 2026",
}


# ---------------------------------------------------------------
# FAQ content. Add, remove or edit questions here; the FAQs page
# and Help Center update automatically.
# ---------------------------------------------------------------
FAQ_CATEGORIES = [
    {
        "id": "orders",
        "title": "Orders",
        "icon": "bi-box-seam",
        "questions": [
            {
                "q": "How do I place an order?",
                "a": "Add the products you like to your cart, open the cart and "
                     "click Proceed to Checkout. Fill in your shipping details, "
                     "place the order and complete the payment.",
            },
            {
                "q": "Where can I see my orders?",
                "a": "Log in and open My Orders from the top menu. Each order "
                     "shows its status, date and total, and you can open it to "
                     "see the full details.",
            },
            {
                "q": "Will I get a confirmation after ordering?",
                "a": "Yes. Once your payment is verified, your order is marked "
                     "as Paid and a confirmation email is sent to the email "
                     "address you entered at checkout.",
            },
            {
                "q": "Can I cancel my order?",
                "a": "Contact our support team as early as possible with your "
                     "order number. Orders that have not been dispatched can "
                     "usually be cancelled.",
            },
        ],
    },
    {
        "id": "delivery",
        "title": "Delivery",
        "icon": "bi-lightning-charge",
        "questions": [
            {
                "q": "How long does delivery take?",
                "a": "We aim to deliver as quickly as possible, usually within "
                     "minutes in our serviceable areas. Actual delivery time "
                     "can vary with distance, traffic and weather.",
            },
            {
                "q": "Are there any delivery charges?",
                "a": "Any applicable delivery charges are shown before you pay. "
                     "Promotional offers such as free delivery on a first order "
                     "are shown on the website.",
            },
            {
                "q": "Can I change my delivery address?",
                "a": "Contact support right after placing the order, before it "
                     "is dispatched. To use a new address for future orders, "
                     "update it on your Profile page.",
            },
        ],
    },
    {
        "id": "payments",
        "title": "Payments",
        "icon": "bi-credit-card",
        "questions": [
            {
                "q": "Which payment methods do you accept?",
                "a": "Payments are processed securely through Razorpay, so you "
                     "can pay with the methods it offers at checkout, such as "
                     "cards, UPI, net banking and wallets.",
            },
            {
                "q": "Is my payment information safe?",
                "a": "Yes. Your payment is handled by Razorpay on its secure "
                     "checkout. We never see or store your card details.",
            },
            {
                "q": "Money was deducted but my order failed. What now?",
                "a": "If the payment could not be verified, no money is usually "
                     "deducted. If you see a deduction, please check your "
                     "Razorpay receipt or bank statement and contact support "
                     "with your order number. Any amount wrongly deducted is "
                     "refunded to the original payment method.",
            },
        ],
    },
    {
        "id": "returns",
        "title": "Returns & Refunds",
        "icon": "bi-arrow-counterclockwise",
        "questions": [
            {
                "q": "What can I return?",
                "a": "You can ask for a return or refund if an item is damaged, "
                     "spoiled, wrong or missing. See our Return Policy for the "
                     "full details.",
            },
            {
                "q": "How do I request a return or refund?",
                "a": "Contact support with your order number and a clear photo "
                     "of the item. We will review it and get back to you.",
            },
            {
                "q": "When will I receive my refund?",
                "a": "Approved refunds are sent to your original payment method. "
                     "It can take a few business days to show in your account, "
                     "depending on your bank.",
            },
        ],
    },
    {
        "id": "account",
        "title": "Account & Wishlist",
        "icon": "bi-person-circle",
        "questions": [
            {
                "q": "How do I create an account?",
                "a": "Click Register in the top menu, fill in your details and "
                     "submit the form. You can then log in and start shopping.",
            },
            {
                "q": "How do I update my details or address?",
                "a": "Open Profile from the top menu. You can edit your account "
                     "details and shipping address there. Your saved address is "
                     "used to pre-fill checkout.",
            },
            {
                "q": "How does the wishlist work?",
                "a": "Tap the heart on any product to save it to your wishlist. "
                     "Open Wishlist from the top menu to see your saved items "
                     "or remove them. You need to be logged in to use it.",
            },
            {
                "q": "A product is out of stock. Can I still buy it?",
                "a": "Out-of-stock products can't be added to the cart. Save "
                     "them to your wishlist and check back later.",
            },
        ],
    },
]


def _render(request, template, extra=None):
    context = {"support": SUPPORT}
    if extra:
        context.update(extra)
    return render(request, template, context)


def help_center(request):
    return _render(
        request,
        "pages/help_center.html",
        {"categories": FAQ_CATEGORIES},
    )


def faqs(request):
    return _render(
        request,
        "pages/faqs.html",
        {"categories": FAQ_CATEGORIES},
    )


def privacy_policy(request):
    return _render(request, "pages/privacy_policy.html")


def terms_conditions(request):
    return _render(request, "pages/terms_conditions.html")


def return_policy(request):
    return _render(request, "pages/return_policy.html")



def contact_us(request):

    if request.method == "POST":
        form = ContactForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Thank you! Your message has been submitted successfully."
            )

            return redirect("pages:contact_us")

    else:
        form = ContactForm()

    return render(
        request,
        "pages/contact_us.html",
        {"form": form}
    )