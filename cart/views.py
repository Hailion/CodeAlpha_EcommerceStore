from django.shortcuts import render, redirect, get_object_or_404
from products.models import Product
from django.views.decorators.http import require_POST

@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_available=True,
        stock__gt=0
    )

    cart = request.session.get("cart", {})

    product_id = str(product.id)

    if product_id in cart:
        if cart[product_id] < product.stock:
            cart[product_id] += 1
    else:
        cart[product_id] = 1

    request.session["cart"] = cart

    return redirect("cart:cart_detail")

def cart_detail(request):
    cart = request.session.get("cart", {})

    products = Product.objects.filter(
        id__in=cart.keys(),
        is_available=True
    )

    cart_items = []
    total = 0
    total_quantity = 0

    for product in products:
        product_id = str(product.id)
        quantity = cart[product_id]

        if not product.is_available or product.stock == 0:
            del cart[product_id]
            continue

        if quantity > product.stock:
            quantity = product.stock
            cart[product_id] = quantity

        subtotal = product.price * quantity

        cart_items.append({
            "product": product,
            "quantity": quantity,
            "subtotal": subtotal,
        })

        total += subtotal
        total_quantity += quantity
        request.session["cart"] = cart

    return render(
        request,
        "cart/cart_detail.html",
        {
            "cart_items": cart_items,
            "total": total,
            "total_quantity": total_quantity,
        }
    )

@require_POST
def update_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart = request.session.get("cart", {})

    product_id = str(product.id)

    if product_id not in cart:
        return redirect("cart:cart_detail")

    try:
        quantity = int(request.POST.get("quantity", 1))
    except ValueError:
        return redirect("cart:cart_detail")

    if quantity < 1:
        return redirect("cart:cart_detail")

    if quantity > product.stock:
        return redirect("cart:cart_detail")

    if not product.is_available:
        return redirect("cart:cart_detail")

    cart[product_id] = quantity
    request.session["cart"] = cart

    return redirect("cart:cart_detail")

@require_POST
def remove_from_cart(request, product_id):
    cart = request.session.get("cart", {})

    product_id = str(product_id)

    if product_id in cart:
        del cart[product_id]

    request.session["cart"] = cart

    return redirect("cart:cart_detail")