# 🌿 RePlate – Surplus Food Marketplace

> Reduce food waste. Save money. One meal at a time.

RePlate connects restaurants with surplus food to customers who want affordable meals before they go to waste.

---

## 📁 Project Structure

```
replate/
├── frontend/               # HTML, CSS, JS pages
│   ├── index.html          # Home page
│   ├── login.html          # Login
│   ├── register.html       # Registration
│   ├── food_list.html      # Browse all food listings
│   ├── restaurant_dashboard.html  # Restaurant management
│   ├── reservation.html    # Customer's reservations
│   ├── analytics.html      # Impact dashboard
│   ├── style.css           # Global styles
│   └── script.js           # Shared JS utilities
├── backend/
│   ├── app.py              # Flask application entry point
│   ├── routes.py           # All API routes
│   └── database.py         # DB connection & initialisation
├── database/
│   └── schema.sql          # MySQL schema (with optional demo data)
├── .github/workflows/
│   └── ci.yml              # GitHub Actions CI/CD
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start (Local)

### Prerequisites
- Python 3.10+
- MySQL 8.0+
- Git

### 1. Clone the repository
```bash
git clone https://github.com/your-username/replate.git
cd replate
```

### 2. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up MySQL
Open MySQL Workbench (or CLI) and create the database:
```sql
CREATE DATABASE replate_db;
-- Optionally run the full schema:
SOURCE database/schema.sql;
```

### 4. Configure database credentials
Open `backend/database.py` and update `DB_CONFIG`:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'your_mysql_user',       # e.g. 'root'
    'password': 'your_mysql_password',
    'database': 'replate_db'
}
```
Or export environment variables:
```bash
export DB_HOST=localhost
export DB_USER=root
export DB_PASSWORD=your_password
export DB_NAME=replate_db
```

### 5. Start the Flask server
```bash
cd backend
python app.py
```
Server runs at **http://localhost:5000**

### 6. Open the frontend
Open `frontend/index.html` in your browser, or serve it:
```bash
cd frontend
python -m http.server 8080
# Then visit http://localhost:8080
```

---

## 🐳 Docker Setup (Recommended)

Run the entire stack with one command:

```bash
docker-compose up --build
```

This starts:
- **MySQL** on port `3306`
- **Flask backend** on port `5000`

Then open `frontend/index.html` in your browser.

To stop:
```bash
docker-compose down
```

To reset the database:
```bash
docker-compose down -v   # removes volumes too
```

---

## 🔌 API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/register` | None | Register a new user or restaurant |
| POST | `/login` | None | Login, returns JWT token |
| GET | `/foods` | None | Get all available food listings |
| POST | `/add-food` | Restaurant | Post a new surplus food listing |
| GET | `/my-foods` | Restaurant | Get restaurant's own listings |
| PUT | `/update-food/<id>` | Restaurant | Update a listing |
| DELETE | `/delete-food/<id>` | Restaurant | Delete a listing |
| POST | `/reserve-food` | Customer | Reserve a food item |
| GET | `/reservations` | Customer | Get own reservations |
| GET | `/my-reservations` | Restaurant | Get reservations for own food |
| GET | `/analytics` | None | Platform-wide statistics |

**Authentication**: Pass JWT as `Authorization: Bearer <token>` header.

---

## 👥 User Roles

### 🛍️ Customer
1. Register at `/register` with role = `customer`
2. Browse meals at `/food_list.html`
3. Click **Reserve** or **Claim** to secure a meal
4. View your reservations at `/reservation.html`

### 🍽️ Restaurant
1. Register at `/register` with role = `restaurant`
2. Log in → redirected to `/restaurant_dashboard.html`
3. Post surplus food with pickup time, price, and quantity
4. View and manage listings; see who reserved your food

---

## 🧪 Testing with Postman

1. Import and hit `POST /register` with:
   ```json
   { "name": "Spice Garden", "email": "spice@test.com", "password": "test123", "role": "restaurant" }
   ```
2. Login: `POST /login` → copy the `token` from response
3. Add food: `POST /add-food` with `Authorization: Bearer <token>`
4. Public browse: `GET /foods` (no auth needed)

---

## 🔄 CI/CD

GitHub Actions runs on every push to `main`:
1. ✅ Lints Python code with `flake8`
2. ✅ Smoke-tests DB init and Flask import
3. ✅ Builds Docker image

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | HTML5, CSS3, Vanilla JS |
| Fonts | Fraunces (display) + DM Sans (body) |
| Backend | Python 3.11, Flask 3.0 |
| Database | MySQL 8.0 |
| Auth | JWT (PyJWT) + SHA-256 passwords |
| DevOps | Docker, Docker Compose, GitHub Actions |

---

## 📌 Notes

- **Passwords** are stored as SHA-256 hashes. For production, use `bcrypt`.
- **JWT secret** is hardcoded — change it in `app.py` before deploying.
- Frontend uses vanilla JS with `fetch()` — no build step required.
- The analytics dashboard shows real data from the DB + falls back to demo numbers if the server isn't running.

---

*Built with 💚 to fight food waste.*
