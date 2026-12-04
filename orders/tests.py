from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from decimal import Decimal

from products.models import Category, Product
from orders.models import Order, OrderItem


class OrderTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123"
        )

        self.category = Category.objects.create(
            name="Electronics",
            slug="electronics"
        )

        self.product = Product.objects.create(
            category=self.category,
            name="Test Mouse",
            slug="test-mouse",
            description="A test product",
            price=Decimal("850.00"),
            stock=10,
            is_available=True
        )

        self.client.login(
            username="testuser",
            password="testpassword123"
        )

    def add_product_to_cart(self, quantity):
        session = self.client.session
        session["cart"] = {str(self.product.id): quantity}
        session.save()

    def test_checkout_creates_order_and_reduces_stock(self):
        self.add_product_to_cart(2)

        response = self.client.post(reverse("orders:checkout"))

        order = Order.objects.get()

        self.assertRedirects(
            response,
            reverse(
                "orders:order_confirmation",
                args=[order.id]
            )
        )

        self.assertEqual(order.user, self.user)
        self.assertEqual(order.total_amount, Decimal("1700.00"))
        self.assertEqual(order.status, "pending")

        self.assertEqual(OrderItem.objects.count(), 1)

        item = OrderItem.objects.get()
        self.assertEqual(item.product, self.product)
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.price, Decimal("850.00"))

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 8)

        self.assertEqual(self.client.session.get("cart"), {})

    def test_checkout_rejects_insufficient_stock(self):
        self.add_product_to_cart(15)

        response = self.client.post(reverse("orders:checkout"))

        self.assertRedirects(
            response,
            reverse("cart:cart_detail")
        )

        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(OrderItem.objects.count(), 0)

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 10)

        self.assertEqual(
            self.client.session.get("cart"),
            {str(self.product.id): 10}
        )

    def test_checkout_page_loads_for_authenticated_user(self):
        self.add_product_to_cart(2)

        response = self.client.get(reverse("orders:checkout"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Mouse")

    def test_user_cannot_view_another_users_order(self):
        other_user = User.objects.create_user(
            username="otheruser",
            password="otherpassword123"
        )

        order = Order.objects.create(
            user=other_user,
            total_amount=Decimal("850.00")
        )

        response = self.client.get(
            reverse(
                "orders:order_confirmation",
                args=[order.id]
            )
        )

        self.assertEqual(response.status_code, 404)
