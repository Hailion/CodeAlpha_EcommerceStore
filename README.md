# CodeAlpha E-commerce Store

A full-stack e-commerce web application developed as part of the **CodeAlpha Full Stack Development Internship**. The project uses Django for backend development and PostgreSQL for data persistence.

## Tech Stack

- **Frontend:** HTML, CSS, JavaScript
- **Backend:** Python, Django
- **Database:** PostgreSQL
- **Image Handling:** Pillow
- **Version Control:** Git and GitHub

## Implemented Features

### Product Management
- Display available products.
- View individual product details.
- Organize products by category.
- Filter products by category.
- Search products by name and description.
- Display product images, prices, and stock information.

### Shopping Cart
- Add products to the shopping cart.
- Store cart data using Django sessions.
- Increase product quantities.
- Update product quantities.
- Remove individual products from the shopping cart.
- Validate quantities against available stock.
- Calculate individual product subtotals.
- Calculate the overall cart total.
- Preserve cart contents across page refreshes and browser tabs.
- Automatically adjust quantities when product stock decreases.
- Remove unavailable or out-of-stock products from the cart.

### User Authentication
- User registration.
- User login and logout.
- Authentication-protected checkout and order pages.

### Order Management
- Place orders through checkout.
- Validate product availability and stock before checkout.
- Automatically reduce product stock after successful order placement.
- Display order confirmation.
- View customer order history.
- Manage order statuses through Django Admin:
  - Pending
  - Processing
  - Completed
  - Cancelled

### Product Reviews and Ratings
- Submit product ratings from 1 to 5 stars.
- Write customer product reviews.
- Allow customers to update their existing reviews.
- Restrict customers to one review per product.
- Allow reviews only for products purchased through completed orders.
- Display customer reviews, average ratings, and total review counts.
- Manage reviews through Django Admin.

## Getting Started

### 1. Clone the Repository

```powershell
git clone https://github.com/Hailion/CodeAlpha_EcommerceStore.git
cd CodeAlpha_EcommerceStore
```

### 2. Create and Activate a Virtual Environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root and configure the required Django and PostgreSQL environment variables.

Do not commit your `.env` file or expose database credentials and secret keys.

### 5. Configure PostgreSQL

Create a PostgreSQL database and database user. Update your `.env` configuration with the appropriate database connection details.

### 6. Apply Database Migrations

```powershell
python manage.py migrate
```

### 7. Create an Admin Account

```powershell
python manage.py createsuperuser
```

### 8. Start the Development Server

```powershell
python manage.py runserver
```

Open the application at:

`http://127.0.0.1:8000/`

Access the Django administration panel at:

`http://127.0.0.1:8000/admin/`

## Running Tests

Run the automated test suite using:

```powershell
python manage.py test
```

## Project Status

**In Development**

The product storefront, shopping cart, user authentication, order management, checkout, customer order history, and product review functionality are implemented.

## Author

**Haileamlak Gashaw Alebachew**

GitHub: [Hailion](https://github.com/Hailion)