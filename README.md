# VELOUR — Fashion E-Commerce (Django)

A complete fashion e-commerce website built with Django.

## Features
- 🛍️ Product catalog with categories, search & filters
- 🛒 Session-based shopping cart
- 👤 User registration, login & profile
- ❤️ Wishlist
- 📦 Checkout & order management
- ⭐ Product reviews & ratings
- 🔧 Full admin panel for product management

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run migrations
```bash
python manage.py migrate
```

### 3. Create a superuser (for admin panel)
```bash
python manage.py createsuperuser
```

### 4. Start the development server
```bash
python manage.py runserver
```

### 5. Open in browser
- **Store:** http://127.0.0.1:8000/
- **Admin Panel:** http://127.0.0.1:8000/admin/

## Adding Products via Admin

1. Go to `/admin/` and log in
2. Create **Categories** first (e.g. Women, Men, Accessories)
   - Set a slug (e.g. `women`, `men`)
3. Create **Products** under each category
   - Upload product images
   - Set price, stock, sizes (comma-separated: `S,M,L,XL`)
   - Check `Featured` or `New Arrival` to show on homepage
4. Visit the store homepage to see your products live!

## Project Structure
```
fashionstore/
├── fashionstore/        # Project settings & URLs
│   ├── settings.py
│   └── urls.py
├── store/               # Main app
│   ├── models.py        # Category, Product, Order, Review, Wishlist
│   ├── views.py         # All views
│   ├── urls.py          # URL routing
│   ├── forms.py         # Checkout, Register, Review forms
│   ├── admin.py         # Admin configuration
│   ├── context_processors.py
│   └── templates/store/ # All HTML templates
├── media/               # Uploaded images (auto-created)
├── manage.py
└── requirements.txt
```

## Customisation
- **Store name:** Search for `VELOUR` in templates and replace
- **Currency:** Replace `₹` with your currency symbol
- **Payment:** Add Razorpay/Stripe integration in `views.py` → `checkout()`
- **Colours:** Edit CSS variables in `base.html` (`--gold`, `--black`, `--cream`)
