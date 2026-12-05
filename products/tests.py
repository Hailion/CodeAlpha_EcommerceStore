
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

    def create_purchase(self, status="completed"):
        order = Order.objects.create(
            user=self.user,
            total_amount=Decimal("850.00"),
            status=status
        )

        OrderItem.objects.create(
            order=order,
            product=self.product,
            quantity=1,
            price=self.product.price
        )

        return order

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

    def test_pending_order_cannot_submit_review(self):
        self.create_purchase(status="pending")
        self.client.force_login(self.user)

        response = self.client.post(
            self.review_url,
            {"rating": 5, "comment": "Excellent product quality"}
        )

        self.assertRedirects(response, self.detail_url)
        self.assertEqual(Review.objects.count(), 0)

    def test_cancelled_order_cannot_submit_review(self):
        self.create_purchase(status="cancelled")
        self.client.force_login(self.user)

        response = self.client.post(
            self.review_url,
            {"rating": 5, "comment": "Excellent product quality"}
        )

        self.assertRedirects(response, self.detail_url)
        self.assertEqual(Review.objects.count(), 0)

    def test_completed_order_allows_review_submission(self):
        self.create_purchase(status="completed")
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
        self.create_purchase(status="completed")

        Review.objects.create(
            product=self.product,
            user=self.user,
            rating=3,
            comment="The product is reasonably good."
        )

        self.client.force_login(self.user)

        response = self.client.post(
            self.review_url,
            {"rating": 4, "comment": "The product is very good."}
        )

        self.assertRedirects(response, self.detail_url)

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

    def test_invalid_rating_cannot_be_submitted(self):
        self.create_purchase(status="completed")
        self.client.force_login(self.user)

        self.client.post(
            self.review_url,
            {"rating": 6, "comment": "Excellent product quality"}
        )

        self.assertEqual(Review.objects.count(), 0)

    def test_short_comment_cannot_be_submitted(self):
        self.create_purchase(status="completed")
        self.client.force_login(self.user)

        self.client.post(
            self.review_url,
            {"rating": 5, "comment": "Good"}
        )

        self.assertEqual(Review.objects.count(), 0)

    def test_user_cannot_modify_another_users_review(self):
        # First customer submits a review.
        self.create_purchase(status="completed")

        original_review = Review.objects.create(
            product=self.product,
            user=self.user,
            rating=2,
            comment="The product is not very good."
        )

        # Create a second customer with a completed order.
        second_user = User.objects.create_user(
            username="secondcustomer",
            password="testpassword123"
        )

        second_order = Order.objects.create(
            user=second_user,
            total_amount=Decimal("850.00"),
            status="completed"
        )

        OrderItem.objects.create(
            order=second_order,
            product=self.product,
            quantity=1,
            price=self.product.price
        )

        # Second customer submits their own review.
        self.client.force_login(second_user)

        self.client.post(
            self.review_url,
            {"rating": 5, "comment": "Excellent product quality"}
        )

        # First customer's review must remain unchanged.
        original_review.refresh_from_db()

        self.assertEqual(original_review.rating, 2)
        self.assertEqual(
            original_review.comment,
            "The product is not very good."
        )

        # Each customer must have exactly one review.
        self.assertEqual(
            Review.objects.filter(
                product=self.product,
                user=self.user
            ).count(),
            1
        )

        self.assertEqual(
            Review.objects.filter(
                product=self.product,
                user=second_user
            ).count(),
            1
        )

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
