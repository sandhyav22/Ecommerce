from	django.urls	import	path
from	.	import	views
app_name	=	"orders"
urlpatterns	=	[
				path("checkout/",	views.order_create,	name="checkout"),
				path("payment/<int:order_id>/",	views.payment_process,	name="payment"),
				path("payment/verify/<int:order_id>/",	views.payment_verify,	name="payment_verify"),
				path("complete/<int:order_id>/",	views.order_complete,	name="complete"),
				path("history/",	views.order_history,	name="history"),
				path("history/<int:order_id>/",	views.order_detail,	name="detail"),
				path("dashboard/",	views.dashboard_order_list,	name="dashboard_list"),
				path("dashboard/<int:order_id>/",	views.dashboard_order_detail,	name="dashboard_detail"),
]