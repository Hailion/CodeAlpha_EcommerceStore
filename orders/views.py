from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.contrib import messages
from django.views.decorators.http import require_http_methods

from products.models import Product
from .models import Order, OrderItem

@login_required
@require_http_methods(["GET", "POST"])
def checkout(request):
    cart = request.session.get("cart", {})
    if request.method == "POST":
        if not cart:
            messages.error(request, "Your shopping cart is empty.")
            return redirect("cart:cart_detail")

        try:
            with transaction.atomic():
                products = {}

                for product_id, quantity in cart.items():
                    product = Product.objects.select_for_update().filter(
                        id=product_id,
                        is_available=True
                    ).first()

                    if product is None:
                        raise ValueError("A product is no longer available.")

                    if quantity > product.stock:
                        raise ValueError(
                            f"Insufficient stock for {product.name}."
                        )

                    products[product_id] = product
                total_amount = sum(
                    products[product_id].price * quantity
                    for product_id, quantity in cart.items()
                )
                order = Order.objects.create(
                    user=request.user,
                    total_amount=total_amount,
                    status="pending"
                )
                for product_id, quantity in cart.items():
                    product = products[product_id]

                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        quantity=quantity,
                        price=product.price
                    )

                    product.stock -= quantity
                    product.save(update_fields=["stock"])
                request.session["cart"] = {}
                request.session.modified = True
                messages.success(
                    request,
                    f"Order #{order.id} placed successfully!"
                )
                return redirect("orders:order_confirmation", order_id=order.id)
        except ValueError as error:
            messages.error(request, str(error))
            return redirect("cart:cart_detail")
    if not cart:
        messages.error(request, "Your shopping cart is empty.")
        return redirect("cart:cart_detail")

    cart_items = []
    total_amount = 0

    for product_id, quantity in cart.items():
        try:
            product = Product.objects.get(
                id=product_id,
                is_available=True
            )
        except Product.DoesNotExist:
            messages.error(
                request,
                "One or more products are no longer available."
            )
            return redirect("cart:cart_detail")

        if quantity > product.stock:
            messages.error(
                request,
                f"Insufficient stock for {product.name}."
            )
            return redirect("cart:cart_detail")

        subtotal = product.price * quantity
        total_amount += subtotal

        cart_items.append({
            "product": product,
            "quantity": quantity,
            "subtotal": subtotal,
        })

    return render(
        request,
        "orders/checkout.html",
        {
            "cart_items": cart_items,
            "total_amount": total_amount,
        }
    )

@login_required
def order_confirmation(request, order_id):
    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(
        request,
        "orders/order_confirmation.html",
        {"order": order}
    )
@login_required
def order_history(request):
    orders = Order.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(
        request,
        "orders/order_history.html",
        {"orders": orders}
    )