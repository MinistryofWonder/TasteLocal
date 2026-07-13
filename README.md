# 🍜 TasteLocal — Local Food Tourism Platform

> A comprehensive web platform connecting tourists with authentic local culinary experiences in Singapore. Built with Django, MySQL, and Bootstrap 5.

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-4.2-092E20?logo=django&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?logo=bootstrap&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## About

**TasteLocal** helps tourists discover Singapore's vibrant food scene — from hawker centres to fine dining — while supporting small food businesses with digital visibility. The platform features a unique **progressive food discovery engine** that matches tourists to experiences based on their adventurousness level.

### Key Features

| Feature | Description |
|---------|-------------|
| **Food Discovery Engine** | 3-tier progressive system (Gateway → Going Deeper → Insider) with profile-based recommendations |
| **Venue Search & Map** | Full-text search with category, cuisine, dietary, and price filters + interactive Leaflet.js map |
| **Booking System** | Full lifecycle management (pending → confirmed → completed/cancelled) |
| **Review System** | Star ratings, photo uploads, vendor responses, and denormalized ratings for performance |
| **Itinerary Planner** | Drag-and-drop trip planner with public sharing links |
| **Vendor Dashboard** | Venue CRUD, menu management, photo uploads, booking management |
| **Currency Converter** | Real-time conversion from SGD to 13 currencies with session-based preference |
| **Cultural Food Stories** | Rich editorial content connecting food to cultural heritage |

### User Roles

| Role | Capabilities |
|------|-------------|
| **Tourist** | Search venues, make bookings, write reviews, plan itineraries, discover food |
| **Vendor** | Manage venue listings, respond to reviews, handle bookings |
| **Tourism Board** | Admin oversight and platform management |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Django 4.2, Python 3.x |
| **Database** | MySQL 8.0 (utf8mb4) |
| **Frontend** | Bootstrap 5, Vanilla CSS, JavaScript |
| **Maps** | Leaflet.js with OpenStreetMap |
| **Forms** | django-crispy-forms with Bootstrap 5 pack |
| **Image Processing** | Pillow |
| **Environment** | python-dotenv |

---

## Quick Start

### Prerequisites
- Python 3.10+
- MySQL 8.0+
- pip

### 1. Clone & create virtual environment
```bash
git clone https://github.com/YOUR_USERNAME/tastelocal-food-tourism.git
cd tastelocal-food-tourism

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment
```bash
cp .env.example .env
# Edit .env with your MySQL credentials and a new SECRET_KEY
```

### 4. Create MySQL database
```sql
CREATE DATABASE tastelocal_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 5. Run migrations & load data
```bash
python manage.py migrate

# Load fixture data
python manage.py loaddata fixtures/venue_categories.json
python manage.py loaddata fixtures/cuisine_types.json
python manage.py loaddata fixtures/dietary_tags.json
python manage.py loaddata fixtures/currency_rates.json
```

### 6. Create admin account
```bash
python manage.py createsuperuser
```

### 7. Run development server
```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000` — you're live! 🎉

---

## Project Architecture

```
tastelocal-food-tourism/
├── manage.py
├── requirements.txt
├── .env.example             # Environment variable template
├── .gitignore
│
├── tastelocal/              # Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── accounts/                # Authentication & user profiles
│   ├── models.py            # Custom User, TouristProfile, VendorProfile
│   ├── decorators.py        # @tourist_required, @vendor_required
│   └── views.py             # Registration, login, profile management
│
├── venues/                  # Venue management
│   ├── models.py            # Venue, Category, CuisineType, DietaryTag, MenuItem
│   └── views.py             # Search, detail, vendor dashboard, CRUD
│
├── bookings/                # Reservation system
│   ├── models.py            # Booking with status lifecycle
│   └── views.py             # Create, cancel, vendor manage
│
├── reviews/                 # Review & rating system
│   ├── models.py            # Review, VendorResponse
│   └── views.py             # Create review, vendor respond, rating aggregation
│
├── itinerary/               # Trip planner
│   ├── models.py            # Itinerary, ItineraryItem
│   └── views.py             # CRUD, drag-and-drop reorder, public sharing
│
├── discover/                # Food discovery engine
│   ├── discovery_engine.py  # Level mapping, venue recommendations
│   ├── models.py            # FoodStory
│   └── views.py             # Discovery levels, food story detail
│
├── core/                    # Shared utilities
│   ├── models.py            # CurrencyRate
│   ├── context_processors.py
│   ├── templatetags/        # Currency conversion template tags
│   └── views.py             # Homepage, set_currency, error pages
│
├── templates/               # Project-level HTML templates
├── static/                  # CSS, JS, images
└── fixtures/                # Initial data (JSON)
```

---

## Testing

Run the full test suite (87 tests across 7 apps):

```bash
python manage.py test --verbosity=2
```

| App | Tests | Coverage |
|-----|-------|----------|
| accounts | 14 | User creation, roles, registration, login/logout, profile |
| venues | 15 | Models, search/filter, detail, vendor dashboard |
| bookings | 12 | Form validation, CRUD, vendor management |
| reviews | 9 | Creation, duplicate prevention, ratings, vendor response |
| itinerary | 11 | CRUD, add/remove, public sharing, access control |
| discover | 11 | Engine mapping, food stories, views |
| core | 9 | Homepage, currency conversion, context processors |

---

## Security

- CSRF protection on all forms
- POST-only logout to prevent CSRF logout attacks
- Role-based access control via custom decorators
- Environment variables for all secrets (`.env` excluded from git)
- Password validation (8-char minimum, common password check)
- Booking date validation (no past dates)

---

## Screenshots

> *Coming soon — screenshots of the platform in action*

---

## Course Information

| | |
|---|---|
| **Course** | (SCTP) Professional Diploma in Full Stack Web Development |
| **Module** | Capstone Project — Enterprise Software Implementation |
| **Institution** | Lithan Academy |
| **Student** | Joshua Uriel Teo |

---

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
