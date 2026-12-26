# ✨ Saree Tassel Studio

### A Modern E-Commerce & Customization Platform for Handmade Saree Tassels

\<p align="center">
&#x20; A Django-powered web application that brings traditional saree tassel craftsmanship into the digital world.
\</p>

\<p align="center">
&#x20; \<a href="[https://saree-tassel-studio.onrender.com/](https://saree-tassel-studio.onrender.com/)">🌐 Live Website\</a> •
&#x20; \<a href="[https://github.com/Akash-builder/SareeTasselStudio](https://github.com/Akash-builder/SareeTasselStudio)">💻 GitHub Repository\</a>
\</p>

---

## 📌 About the Project

**Saree Tassel Studio** is a web-based platform designed to showcase and sell handmade saree tassels while providing customers with a convenient way to explore products and request customized designs.

The project aims to transform traditional, home-based saree decoration craftsmanship into a digital business through an easy-to-use online platform.

Built using **Python and Django**, the application combines traditional artistry with modern web technologies.

## 🚀 Key Features

### 👤 User Management

- User registration and authentication.
- Secure login and logout.
- User profile management.
- Profile picture upload and removal.

### 🛍️ Product Management

- Browse available saree tassel products.
- Organize products into categories.
- View product descriptions and pricing.
- Manage products through Django Admin.

### 🛒 Shopping Cart

- Add products to the cart.
- Manage cart items.
- Review selected products before checkout.

### 🎨 Custom Design Requests

- Submit customized saree tassel design requests.
- Provide design preferences and requirements.
- Manage design requests.

### 📦 Order Management

- Place product orders.
- Manage customer orders.
- Track order-related information.

### 💳 Payment Integration

- Razorpay payment gateway integration.
- Payment order creation and processing.
- Payment status management.

### ☁️ Cloud Storage

- Cloudinary integration for media storage.
- Upload and manage profile pictures and product images.

## 🛠️ Technology Stack

| Category         | Technologies                            |
| ---------------- | --------------------------------------- |
| Backend          | Python, Django                          |
| Frontend         | HTML5, CSS3                             |
| Database         | SQLite (local), PostgreSQL (production) |
| Database Hosting | Neon PostgreSQL                         |
| Payment Gateway  | Razorpay                                |
| Media Storage    | Cloudinary                              |
| Web Server       | Gunicorn                                |
| Static Files     | WhiteNoise                              |
| Hosting          | Render                                  |
| Version Control  | Git & GitHub                            |

## 🏗️ Application Architecture

The application follows Django's Model-View-Template (MVT) architecture.

```text
SareeTasselStudio/
│
├── accounts/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   └── admin.py
│
├── products/
│   ├── models.py
│   ├── views.py
│   └── admin.py
│
├── cart/
│
├── orders/
│
├── payments/
│
├── design_requests/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── templates/
├── static/
├── media/
│
├── manage.py
├── requirements.txt
├── build.sh
└── README.md
```

*Note: This is a high-level representation of the project structure.*

## ⚙️ Installation & Setup

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/Akash-builder/SareeTasselStudio.git
```

### 2. Navigate to the Project Directory

```bash
cd SareeTasselStudio
```

### 3. Create a Virtual Environment

```bash
python -m venv test
```

### 4. Activate the Virtual Environment

**Windows:**

```bash
test\Scripts\activate
```

### 5. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Configure Environment Variables

Create a `.env` file in the project root and configure the required credentials.

```env
SECRET_KEY=your_django_secret_key
DEBUG=True

ALLOWED_HOSTS=127.0.0.1,localhost

DATABASE_URL=

CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_cloudinary_api_key
CLOUDINARY_API_SECRET=your_cloudinary_api_secret

RAZORPAY_KEY_ID=your_razorpay_key_id
RAZORPAY_KEY_SECRET=your_razorpay_key_secret
```

**Important:** Replace the placeholder values with your own credentials. Never upload `.env` or expose secret keys on GitHub.

### 7. Apply Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 8. Create an Admin Account

```bash
python manage.py createsuperuser
```

### 9. Run the Development Server

```bash
python manage.py runserver
```

Open the application:

```text
http://127.0.0.1:8000/
```

Django Admin:

```text
http://127.0.0.1:8000/admin/
```

## 🧪 Testing

The project includes automated Django tests.

Run the complete test suite:

```bash
python manage.py test
```

The development test suite successfully passed **105 automated tests** during project verification.

## ☁️ Deployment

The application is deployed using Render.

| Component             | Platform        |
| --------------------- | --------------- |
| Web Application       | Render          |
| Production Database   | Neon PostgreSQL |
| Image & Media Storage | Cloudinary      |
| Payment Gateway       | Razorpay        |

**Live Application:**
[https://saree-tassel-studio.onrender.com/](https://saree-tassel-studio.onrender.com/)

## 🔐 Security Considerations

- Sensitive credentials are maintained using environment variables.
- Production database connections use SSL.
- Django production security settings are configured.
- Static files are served using WhiteNoise.
- Secret configuration files are excluded from version control.

## 🔮 Future Enhancements

- Customer reviews and product ratings.
- Wishlist functionality.
- Advanced product filtering and search.
- Order tracking dashboard.
- Email notifications for orders.
- Enhanced analytics dashboard.
- Improved mobile responsiveness.
- Product recommendations.

## 🎯 Project Objective

The primary objective of Saree Tassel Studio is to create a practical digital solution for traditional saree decoration businesses.

It demonstrates how modern web development technologies can support small businesses, simplify product management, and make handmade products accessible to a wider audience.

## 👨‍💻 Developer

**Akash H Pochagundi**

- GitHub: [Akash-builder](https://github.com/Akash-builder)

---

\<p align="center">
&#x20; Made with ❤️ using Python and Django
\</p>

\<p align="center">
&#x20; \<b>Preserving Tradition. Embracing Technology.\</b>
\</p>
