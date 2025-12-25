from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import LoginView
from django.db.models import Sum, Count
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from .forms import OrderCreateForm, ProductForm, ShipmentForm, StaffLoginForm
from .models import Product, Order, Shipment


def is_admin(user):
    return user.is_authenticated and user.is_staff


def home(request):
    return render(request, "home.html")


class ProductListView(ListView):
    model = Product
    template_name = "products/product_list.html"
    context_object_name = "products"
    paginate_by = 12

    def get_queryset(self):
        qs = Product.objects.all().order_by("-created_at")

        q = self.request.GET.get("q", "").strip()
        price_min = self.request.GET.get("price_min", "").strip()
        price_max = self.request.GET.get("price_max", "").strip()
        sort = self.request.GET.get("sort", "new")

        if q:
            qs = qs.filter(name__icontains=q)

        if price_min:
            try:
                qs = qs.filter(price__gte=Decimal(price_min))
            except:
                pass

        if price_max:
            try:
                qs = qs.filter(price__lte=Decimal(price_max))
            except:
                pass

        if sort == "old":
            qs = qs.order_by("created_at")
        elif sort == "price_asc":
            qs = qs.order_by("price")
        elif sort == "price_desc":
            qs = qs.order_by("-price")
        else:
            qs = qs.order_by("-created_at")

        return qs


class ProductDetailView(DetailView):
    model = Product
    template_name = "products/product_detail.html"
    context_object_name = "product"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["form"] = OrderCreateForm()
        return ctx

    def post(self, request, *args, **kwargs):
        product = self.get_object()
        form = OrderCreateForm(request.POST)

        if not form.is_valid():
            messages.error(request, "Veuillez corriger le formulaire.")
            return render(request, self.template_name, {"product": product, "form": form})

        qty = form.cleaned_data["quantity"]
        if qty > product.stock:
            messages.error(request, "Stock insuffisant pour cette quantité.")
            return render(request, self.template_name, {"product": product, "form": form})

        unit_price = product.price
        total = unit_price * qty

        Order.objects.create(
            product=product,
            quantity=qty,
            unit_price=unit_price,
            total_price=total,
            customer_name=form.cleaned_data["customer_name"],
            customer_phone=form.cleaned_data["customer_phone"],
        )

        messages.success(request, "Commande envoyée ! Un administrateur va la traiter.")
        return redirect("product_detail", pk=product.pk)


# ---------- AUTH STAFF (admin du site) ----------

class StaffLoginView(LoginView):
    template_name = "auth/staff_login.html"
    authentication_form = StaffLoginForm

    def form_valid(self, form):
        user = form.get_user()
        if not user.is_staff:
            messages.error(self.request, "Accès réservé aux administrateurs.")
            return redirect("staff_login")
        login(self.request, user)
        return redirect("dashboard")


@login_required
def staff_logout(request):
    logout(request)
    return render(request, "auth/staff_logout.html")


# ---------- ADMIN PAGES ----------

@user_passes_test(is_admin)
def dashboard(request):
    confirmed_total = (
        Order.objects.filter(status=Order.Status.CONFIRMED).aggregate(s=Sum("total_price"))["s"] or 0
    )
    shipments_count = Shipment.objects.count()
    confirmed_count = Order.objects.filter(status=Order.Status.CONFIRMED).count()
    pending_count = Order.objects.filter(status=Order.Status.PENDING).count()
    cancelled_count = Order.objects.filter(status=Order.Status.CANCELLED).count()
    products_count = Product.objects.count()

    return render(request, "dashboard/dashboard.html", {
        "confirmed_total": confirmed_total,
        "shipments_count": shipments_count,
        "confirmed_count": confirmed_count,
        "pending_count": pending_count,
        "cancelled_count": cancelled_count,
        "products_count": products_count,
    })


@user_passes_test(is_admin)
def admin_orders(request):
    orders = Order.objects.filter(status=Order.Status.PENDING).order_by("-created_at")
    return render(request, "orders/admin_orders.html", {"orders": orders})


@user_passes_test(is_admin)
def admin_orders_confirmed(request):
    orders = Order.objects.filter(status=Order.Status.CONFIRMED).order_by("-created_at")
    return render(request, "orders/admin_orders_confirmed.html", {"orders": orders})


@user_passes_test(is_admin)
def confirm_order(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    if order.status != Order.Status.PENDING:
        messages.info(request, "Cette commande n’est plus en attente.")
        return redirect("admin_orders")

    # décrémenter stock
    product = order.product
    if order.quantity > product.stock:
        messages.error(request, "Stock insuffisant pour confirmer.")
        return redirect("admin_orders")

    product.stock -= order.quantity
    product.save()

    order.status = Order.Status.CONFIRMED
    order.save()
    messages.success(request, "Commande confirmée.")
    return redirect("admin_orders")


@user_passes_test(is_admin)
def cancel_order(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    order.status = Order.Status.CANCELLED
    order.save()
    messages.success(request, "Commande annulée.")
    # redirection selon page d’où on vient
    next_url = request.GET.get("next")
    return redirect(next_url or "admin_orders")


# ---------- PRODUCTS CRUD (admin only) ----------

@user_passes_test(is_admin)
def product_manage_list(request):
    products = Product.objects.all().order_by("-created_at")
    return render(request, "admin_products/product_manage_list.html", {"products": products})


class AdminRequiredMixin:
    def dispatch(self, request, *args, **kwargs):
        if not is_admin(request.user):
            raise Http404
        return super().dispatch(request, *args, **kwargs)


class ProductCreateView(AdminRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = "admin_products/product_form.html"
    success_url = reverse_lazy("product_manage_list")


class ProductUpdateView(AdminRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = "admin_products/product_form.html"
    success_url = reverse_lazy("product_manage_list")


class ProductDeleteView(AdminRequiredMixin, DeleteView):
    model = Product
    template_name = "admin_products/product_confirm_delete.html"
    success_url = reverse_lazy("product_manage_list")


# ---------- SHIPMENTS CRUD (admin only) ----------

@user_passes_test(is_admin)
def shipment_list(request):
    shipments = Shipment.objects.all().order_by("-ordered_at")
    return render(request, "shipments/shipment_list.html", {"shipments": shipments})

def colis_recu(request):
    shipments = Shipment.objects.all().order_by("-ordered_at")
    return render(request, "shipments/colis_recu.html", {"shipments": shipments})


class ShipmentCreateView(AdminRequiredMixin, CreateView):
    model = Shipment
    form_class = ShipmentForm
    template_name = "shipments/shipment_form.html"
    success_url = reverse_lazy("shipment_list")

    def form_valid(self, form):
        obj = form.save(commit=False)
        obj.total_price = obj.unit_price * obj.quantity
        obj.save()
        messages.success(self.request, "Colis ajouté.")
        return redirect("shipment_list")


class ShipmentUpdateView(AdminRequiredMixin, UpdateView):
    model = Shipment
    form_class = ShipmentForm
    template_name = "shipments/shipment_form.html"
    success_url = reverse_lazy("shipment_list")

    def form_valid(self, form):
        obj = form.save(commit=False)
        obj.total_price = obj.unit_price * obj.quantity
        obj.save()
        messages.success(self.request, "Colis modifié.")
        return redirect("shipment_list")


class ShipmentDeleteView(AdminRequiredMixin, DeleteView):
    model = Shipment
    template_name = "shipments/shipment_confirm_delete.html"
    success_url = reverse_lazy("shipment_list")

@user_passes_test(is_admin)
def shipment_recu(request, id):
    shipment = Shipment.objects.get(id=id)
    if shipment.status == "Recu":
        messages.info(request, "Ce colis est déjà marqué comme 'Recu'.")
        return redirect("colis_recu")
    shipment.status = "Recu"
    shipment.save()
    messages.success(request, "Statut du colis mis à jour en 'Recu'.")
    return redirect("colis_recu")

@user_passes_test(is_admin)
def shipment_pending(request, id):
    shipment = Shipment.objects.get(id=id)
    if shipment.status == "En attente":
        messages.info(request, "Ce colis est déjà marqué comme 'En attente'.")
        return redirect("colis_recu")
    shipment.status = "En attente"
    shipment.save()
    messages.success(request, "Statut du colis mis à jour en 'En attente'.")
    return redirect("colis_recu")
