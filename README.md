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
- Validate quantities against available stock.
- Calculate individual product subtotals.
- Calculate the overall cart total.
- Preserve cart contents across page refreshes and browser tabs.
- Automatically adjust quantities when product stock decreases.
- Remove unavailable or out-of-stock products from the cart.

## Planned Features

- User registration and authentication.
- Remove products from the shopping cart.
- Order placement and processing.
- Order history and management.

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/Hailion/CodeAlpha_EcommerceStore.git
cd CodeAlpha_EcommerceStore
```

### 2. Create and Activate a Virtual Environment

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root and configure the required Django and PostgreSQL environment variables.

Do not commit your `.env` file or expose database credentials and secret keys.

### 5. Configure PostgreSQL

Create a PostgreSQL database and database user. Update your `.env` configuration with the appropriate database connection details.

### 6. Apply Database Migrations

```bash
python manage.py migrate
```

### 7. Create an Admin Account

```bash
python manage.py createsuperuser
```

### 8. Start the Development Server

```bash
python manage.py runserver
```

Open the application at:

`http://127.0.0.1:8000/`

Access the Django administration panel at:

`http://127.0.0.1:8000/admin/`

## Project Status

**In Development**

The product storefront and basic session-based shopping cart are implemented. Additional e-commerce functionality is planned.

## Author

**Haileamlak Gashaw Alebachew**

GitHub: [Hailion](https://github.com/Hailion)
