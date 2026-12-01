
from django.shortcuts import render, get_object_or_404
from .models import Product, Category


def product_list(request):
    products = Product.objects.filter(
        is_available=True,
        stock__gt=0
    ).select_related("category")

    categories = Category.objects.all()

    selected_category = request.GET.get("category")
    search_query = request.GET.get("q", "")

    if selected_category:
        products = products.filter(
            category__slug=selected_category
        )

    if search_query:
        products = products.filter(
            name__icontains=search_query
        ) | products.filter(
            description__icontains=search_query
        )

    return render(
        request,
        "products/product_list.html",
        {
            "products": products,
            "categories": categories,
            "selected_category": selected_category,
            "search_query": search_query,
        }
    )




def product_detail(request, slug):
    product = get_object_or_404(
        Product,
        slug=slug,
        is_available=True
    )

    return render(
        request,
        "products/product_detail.html",
        {"product": product}
    )
