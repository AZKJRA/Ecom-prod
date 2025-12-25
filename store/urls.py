from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),

    # produits (public)
    path("produits/", views.ProductListView.as_view(), name="product_list"),
    path("produits/<int:pk>/", views.ProductDetailView.as_view(), name="product_detail"),

    # auth staff
    path("staff/login/", views.StaffLoginView.as_view(), name="staff_login"),
    path("staff/logout/", views.staff_logout, name="staff_logout"),

    # dashboard admin
    path("admin/dashboard/", views.dashboard, name="dashboard"),

    # commandes admin
    path("admin/commandes/", views.admin_orders, name="admin_orders"),
    path("admin/commandes/confirmées/", views.admin_orders_confirmed, name="admin_orders_confirmed"),
    path("admin/commandes/<int:order_id>/confirmer/", views.confirm_order, name="confirm_order"),
    path("admin/commandes/<int:order_id>/annuler/", views.cancel_order, name="cancel_order"),

    # produits admin (CRUD)
    path("admin/produits/manage/", views.product_manage_list, name="product_manage_list"),
    path("admin/produits/ajouter/", views.ProductCreateView.as_view(), name="product_create"),
    path("admin/produits/<int:pk>/modifier/", views.ProductUpdateView.as_view(), name="product_update"),
    path("admin/produits/<int:pk>/supprimer/", views.ProductDeleteView.as_view(), name="product_delete"),

    # colis admin (CRUD)
    path("admin/colis/", views.shipment_list, name="shipment_list"),
    path("admin/colis/recu/", views.colis_recu, name="colis_recu"),
    path("admin/colis/ajouter/", views.ShipmentCreateView.as_view(), name="shipment_create"),
    path("admin/colis/<int:pk>/modifier/", views.ShipmentUpdateView.as_view(), name="shipment_update"),
    path("admin/colis/<int:pk>/supprimer/", views.ShipmentDeleteView.as_view(), name="shipment_delete"),
    path("admin/colis/<int:id>/recus/", views.shipment_recu, name="shipment_recu"),
    path("admin/colis/<int:id>/attentes/", views.shipment_pending, name="shipment_pending"),
]
