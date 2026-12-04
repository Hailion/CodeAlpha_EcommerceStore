
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from products.models import Category, Product, Review
from orders.models import Order, OrderItem


class ProductReviewTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="reviewer",
            password="testpassword123"
        )

        self.category = Category.objects.create(
            name="Electronics",
            slug="electronics"
        )

        self.product = Product.objects.create(
            category=self.category,
            name="Wireless Mouse",
            slug="wireless-mouse",
            description="A wireless computer mouse.",
            price=Decimal("850.00"),
            stock=20,
            is_available=True
        )

        self.review_url = reverse(
            "products:submit_review",
            kwargs={"slug": self.product.slug}
        )

        self.detail_url = reverse(
            "products:product_detail",
            kwargs={"slug": self.product.slug}
        )

    def create_purchase(self):
        order = Order.objects.create(
            user=self.user,
            total_amount=Decimal("850.00"),
            status="pending"
        )

        OrderItem.objects.create(
            order=order,
            product=self.product,
            quantity=1,
            price=self.product.price
        )

    def test_user_must_be_logged_in_to_review(self):
        response = self.client.post(
            self.review_url,
            {"rating": 5, "comment": "Excellent product quality"}
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Review.objects.count(), 0)

    def test_user_cannot_review_without_purchase(self):
        self.client.force_login(self.user)

        response = self.client.post(
            self.review_url,
            {"rating": 5, "comment": "Excellent product quality"}
        )

        self.assertRedirects(response, self.detail_url)
        self.assertEqual(Review.objects.count(), 0)

    def test_purchased_user_can_submit_review(self):
        self.create_purchase()
        self.client.force_login(self.user)

        response = self.client.post(
            self.review_url,
            {"rating": 5, "comment": "Excellent product quality"}
        )

        self.assertRedirects(response, self.detail_url)

        review = Review.objects.get(
            product=self.product,
            user=self.user
        )

        self.assertEqual(review.rating, 5)
        self.assertEqual(review.comment, "Excellent product quality")

    def test_user_can_update_existing_review(self):
        self.create_purchase()

        Review.objects.create(
            product=self.product,
            user=self.user,
            rating=3,
            comment="The product is reasonably good."
        )

        self.client.force_login(self.user)

        self.client.post(
            self.review_url,
            {"rating": 4, "comment": "The product is very good."}
        )

        self.assertEqual(
            Review.objects.filter(
                product=self.product,
                user=self.user
            ).count(),
            1
        )

        review = Review.objects.get(
            product=self.product,
            user=self.user
        )

        self.assertEqual(review.rating, 4)
        self.assertEqual(review.comment, "The product is very good.")

    def test_product_detail_displays_rating_summary(self):
        Review.objects.create(
            product=self.product,
            user=self.user,
            rating=5,
            comment="Excellent product quality"
        )

        second_user = User.objects.create_user(
            username="seconduser",
            password="testpassword123"
        )

        Review.objects.create(
            product=self.product,
            user=second_user,
            rating=3,
            comment="The product is reasonably good."
        )

        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_reviews"], 2)
        self.assertEqual(
            response.context["average_rating"],
            Decimal("4.0000000000000000")
        )
