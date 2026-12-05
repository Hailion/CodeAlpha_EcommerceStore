
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db.models import Avg, Count

from .models import Product, Category, Review
from .forms import ReviewForm
from orders.models import OrderItem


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

    reviews = product.reviews.select_related("user").all()

    rating_summary = reviews.aggregate(
        average_rating=Avg("rating"),
        total_reviews=Count("id")
    )

    user_review = None
    has_purchased = False

    if request.user.is_authenticated:
        user_review = reviews.filter(user=request.user).first()

        has_purchased = OrderItem.objects.filter(
            order__user=request.user,
            order__status="completed",
            product=product
        ).exists()

    review_form = ReviewForm(instance=user_review)

    return render(
        request,
        "products/product_detail.html",
        {
            "product": product,
            "reviews": reviews,
            "average_rating": rating_summary["average_rating"],
            "total_reviews": rating_summary["total_reviews"],
            "user_review": user_review,
            "has_purchased": has_purchased,
            "review_form": review_form,
        }
    )

@login_required
@require_POST
def submit_review(request, slug):
    product = get_object_or_404(
        Product,
        slug=slug,
        is_available=True
    )

    has_purchased = OrderItem.objects.filter(
        order__user=request.user,
        order__status="completed",
        product=product
    ).exists()

    if not has_purchased:
        messages.error(
            request,
            "You must purchase this product before reviewing it."
        )
        return redirect("products:product_detail", slug=slug)

    existing_review = Review.objects.filter(
        product=product,
        user=request.user
    ).first()

    form = ReviewForm(
        request.POST,
        instance=existing_review
    )

    if form.is_valid():
        review = form.save(commit=False)
        review.product = product
        review.user = request.user
        review.save()

        messages.success(
            request,
            "Your review has been submitted successfully."
        )
    else:
        for errors in form.errors.values():
            for error in errors:
                messages.error(request, error)

    return redirect("products:product_detail", slug=slug)
