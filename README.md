# 🧵 Saree Tassel Studio

### ✨ Bringing Traditional Saree Craftsmanship to Your Fingertips

A Django-powered web application that connects customers with beautiful, handcrafted saree tassel designs. Browse products, explore customization options, submit design requests, and manage orders through one platform.




\


🌐 **Live Demo:** [https://saree-tassel-studio.onrender.com](https://saree-tassel-studio.onrender.com)

---

## 🌸 About the Project

Saree Tassel Studio is a service-oriented e-commerce application designed to bring traditional saree tassel craftsmanship into the digital world.

The platform allows customers to discover handcrafted tassels, request personalized designs, place orders, and make online payments.

It also provides administrative functionality to manage products, categories, customers, and orders.

## 🚀 Key Features

| Feature                   | Description                                        |
| ------------------------- | -------------------------------------------------- |
| 👤 User Authentication    | Registration, login, logout and profile management |
| 🛍️ Product Catalog       | Browse saree tassels by category                   |
| 🎨 Custom Design Requests | Submit personalized design requirements            |
| 🛒 Shopping Cart          | Add, update and manage cart items                  |
| 📦 Order Management       | Place orders and track order information           |
| 💳 Online Payments        | Razorpay payment integration                       |
| 🖼️ Profile Pictures      | Upload and manage profile images                   |
| ⚙️ Admin Management       | Manage products and business operations            |

## 🧰 Technology Stack

**Backend**

- Python
- Django

**Frontend**

- HTML5
- CSS3
- Django Templates

**Database**

- SQLite for local development
- PostgreSQL (Neon) for production

**Cloud & Deployment**

- Render
- Cloudinary
- WhiteNoise
- Gunicorn

**Payment Integration**

- Razorpay

## 🏗️ Project Structure

```text
SareeTasselStudio/
│
├── accounts/
├── products/
├── cart/
├── orders/
├── payments/
├── design_requests/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── templates/
├── static/
├── requirements.txt
├── manage.py
├── build.sh
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Akash-builder/SareeTasselStudio.git
```

### 2. Navigate to the project

```bash
cd SareeTasselStudio
```

### 3. Create a virtual environment

```bash
python -m venv test
```

### 4. Activate the environment

**Windows:**

```bash
test\Scripts\activate
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root and configure the required settings.

```env
SECRET_KEY=your-secret-key
DEBUG=True
DATABASE_URL=
CLOUDINARY_CLOUD_NAME=
CLOUDINARY_API_KEY=
CLOUDINARY_API_SECRET=
RAZORPAY_KEY_ID=
RAZORPAY_KEY_SECRET=
```

Use your own credentials. Never commit `.env` to GitHub.

### 7. Apply migrations

```bash
python manage.py migrate
```

### 8. Create an administrator

```bash
python manage.py createsuperuser
```

### 9. Start the development server

```bash
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
```

## 🧪 Testing

Automated tests are included in the project.

Run the test suite:

```bash
python manage.py test
```

**Latest recorded test result:** 105 tests passed.

## ☁️ Deployment

The application is deployed using:

- **Hosting:** Render
- **Database:** Neon PostgreSQL
- **Media Storage:** Cloudinary
- **Static Files:** WhiteNoise

🌐 **Live Application:** [https://saree-tassel-studio.onrender.com](https://saree-tassel-studio.onrender.com)

## 🔐 Security

- Environment-based configuration
- Password-protected user accounts
- Secure production settings
- CSRF protection
- Secrets excluded from version control

## 🔮 Future Enhancements

- ⭐ Customer reviews and ratings
- 📊 Sales and order analytics
- 🔔 Order status notifications
- ❤️ Wishlist functionality
- 📱 Improved mobile experience
- 🎨 Advanced customization options

## 👨‍💻 Developer

**Akash H Pochagundi**

Python | Django | MySQL | PostgreSQL | HTML | CSS

🔗 **GitHub:** [Akash-builder](https://github.com/Akash-builder)

---

### 💜 Supporting Traditional Craftsmanship

Built with passion to connect traditional saree craftsmanship with modern technology.

**If you find this project interesting, consider giving it a ⭐ on GitHub!**
