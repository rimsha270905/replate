// RePlate - Main JavaScript

const API = 'http://localhost:5000';

// ─── AUTH HELPERS ────────────────────────────────────────────────────────────
function getUser() {
  try { return JSON.parse(localStorage.getItem('replate_user')); } catch { return null; }
}
function setUser(user) { localStorage.setItem('replate_user', JSON.stringify(user)); }
function getToken() { return localStorage.getItem('replate_token'); }
function setToken(token) { localStorage.setItem('replate_token', token); }
function logout() {
  localStorage.removeItem('replate_user');
  localStorage.removeItem('replate_token');
  window.location.href = 'index.html';
}
function requireAuth(role) {
  const user = getUser();
  if (!user) { window.location.href = 'login.html'; return false; }
  if (role && user.role !== role) { window.location.href = 'index.html'; return false; }
  return true;
}
function authHeaders() {
  return { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + getToken() };
}

// ─── TOAST ────────────────────────────────────────────────────────────────────
function showToast(msg, type = 'success') {
  let toast = document.querySelector('.toast');
  if (!toast) { toast = document.createElement('div'); toast.className = 'toast'; document.body.appendChild(toast); }
  toast.textContent = msg;
  toast.className = `toast ${type}`;
  setTimeout(() => toast.classList.add('show'), 10);
  setTimeout(() => toast.classList.remove('show'), 3500);
}

// ─── MODAL ────────────────────────────────────────────────────────────────────
function openModal(id) { document.getElementById(id).classList.add('open'); }
function closeModal(id) { document.getElementById(id).classList.remove('open'); }

// ─── NAV ──────────────────────────────────────────────────────────────────────
function renderNav() {
  const user = getUser();
  const navRight = document.getElementById('nav-right');
  if (!navRight) return;
  if (user) {
    navRight.innerHTML = `
      <span style="font-size:0.85rem;color:var(--text-mid)">Hi, <strong>${user.name.split(' ')[0]}</strong></span>
      ${user.role === 'restaurant'
        ? `<a href="restaurant_dashboard.html" class="btn btn-outline btn-sm">Dashboard</a>`
        : `<a href="reservation.html" class="btn btn-outline btn-sm">My Reservations</a>`}
      <button onclick="logout()" class="btn btn-sm" style="background:var(--cream-dark);color:var(--text-mid)">Log out</button>
    `;
  } else {
    navRight.innerHTML = `
      <a href="food_list.html" style="text-decoration:none;color:var(--text-mid);font-weight:500;font-size:0.95rem;">Find Food</a>
      <a href="login.html" class="btn btn-outline btn-sm">Log in</a>
      <a href="register.html" class="btn btn-primary btn-sm">Sign up</a>
    `;
  }
}

// ─── FOOD CARD ────────────────────────────────────────────────────────────────
function createFoodCard(item) {
  const isFree = !item.discount_price || item.discount_price == 0;
  const isSoldOut = item.quantity <= 0;
  const discount = item.original_price && item.discount_price
    ? Math.round((1 - item.discount_price / item.original_price) * 100) : 0;

  const emojis = ['🍛', '🥗', '🍱', '🥙', '🍜', '🥘', '🍲', '🫕'];
  const emoji = emojis[item.id % emojis.length] || '🍽️';

  // Image section — show uploaded photo or emoji placeholder
  const imageSection = item.image_url
    ? `<img src="${item.image_url}" alt="${item.food_name}" class="food-card-img" onerror="this.parentElement.innerHTML='<div class=\\'food-card-img-placeholder\\'>${emoji}</div>'">`
    : `<div class="food-card-img-placeholder">${emoji}</div>`;

  return `
    <div class="food-card" onclick="openFoodModal(${JSON.stringify(JSON.stringify(item))})">
      ${imageSection}
      <div class="food-card-body">
        <span class="food-card-tag ${isFree ? 'free' : ''}">${isFree ? '🎁 Free' : `${discount}% OFF`}</span>
        <h3>${item.food_name}</h3>
        <p class="restaurant">📍 ${item.restaurant_name || 'Restaurant'} · ${item.location}</p>
        <div class="food-card-price">
          <span class="price-new ${isFree ? 'free-tag' : ''}">${isFree ? 'FREE' : '₹' + item.discount_price}</span>
          ${!isFree && item.original_price ? `<span class="price-old">₹${item.original_price}</span>` : ''}
          ${discount > 0 ? `<span class="discount-badge">-${discount}%</span>` : ''}
        </div>
        <div class="food-card-meta">
          <span>⏰ Pickup by ${item.pickup_time}</span>
          <span>📦 Qty: ${item.quantity}</span>
        </div>
        <div class="food-card-footer">
          <span class="qty-badge ${item.quantity <= 2 && !isSoldOut ? 'low' : ''}">
            ${isSoldOut ? '<span class="sold-out">SOLD OUT</span>' : item.quantity <= 2 ? `⚡ Only ${item.quantity} left!` : `${item.quantity} available`}
          </span>
          ${isSoldOut ? '' : `<button class="btn btn-sm ${isFree ? 'btn-claim' : 'btn-primary'}" onclick="event.stopPropagation(); reserveFood(${item.id})">${isFree ? 'Claim' : 'Reserve'}</button>`}
        </div>
      </div>
    </div>
  `;
}

// ─── OPEN FOOD MODAL ──────────────────────────────────────────────────────────
function openFoodModal(itemStr) {
  const item = JSON.parse(itemStr);
  const isFree = !item.discount_price || item.discount_price == 0;
  const discount = item.original_price && item.discount_price
    ? Math.round((1 - item.discount_price / item.original_price) * 100) : 0;

  const emojis = ['🍛', '🥗', '🍱', '🥙', '🍜', '🥘', '🍲', '🫕'];
  const emoji = emojis[item.id % emojis.length] || '🍽️';

  // Show image in modal if available
  const modalImgEl = document.getElementById('modal-food-img');
  if (modalImgEl) {
    if (item.image_url) {
      modalImgEl.innerHTML = `<img src="${item.image_url}" alt="${item.food_name}" style="width:100%;height:200px;object-fit:cover;border-radius:12px;margin-bottom:1rem;">`;
    } else {
      modalImgEl.innerHTML = `<div style="text-align:center;font-size:4rem;margin-bottom:1rem">${emoji}</div>`;
    }
  }

  document.getElementById('modal-food-name').textContent = item.food_name;
  document.getElementById('modal-restaurant').textContent = item.restaurant_name || 'Restaurant';
  document.getElementById('modal-location').textContent = item.location;
  document.getElementById('modal-pickup').textContent = item.pickup_time;
  document.getElementById('modal-qty').textContent = item.quantity;
  document.getElementById('modal-desc').textContent = item.description || 'Freshly prepared surplus meal.';
  document.getElementById('modal-original').textContent = item.original_price ? `₹${item.original_price}` : '—';
  document.getElementById('modal-price').textContent = isFree ? 'FREE' : `₹${item.discount_price}`;
  if (discount) document.getElementById('modal-discount').textContent = `-${discount}%`;

  const btn = document.getElementById('modal-reserve-btn');
  if (btn) {
    btn.textContent = isFree ? 'Claim Now' : 'Reserve Now';
    btn.onclick = () => { closeModal('food-modal'); reserveFood(item.id); };
    btn.className = `btn btn-lg ${isFree ? 'btn-claim' : 'btn-primary'}`;
    btn.style.width = '100%';
    btn.disabled = item.quantity <= 0;
    if (item.quantity <= 0) btn.textContent = 'Sold Out';
  }
  openModal('food-modal');
}

// ─── RESERVE FOOD ─────────────────────────────────────────────────────────────
async function reserveFood(foodId) {
  const user = getUser();
  if (!user) { window.location.href = 'login.html'; return; }
  if (user.role !== 'customer') { showToast('Only customers can reserve food', 'error'); return; }
  try {
    const res = await fetch(`${API}/reserve-food`, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify({ food_id: foodId })
    });
    const data = await res.json();
    if (res.ok) {
      showToast('✅ Food reserved successfully!');
      setTimeout(() => window.location.href = `reservation.html`, 1500);
    } else {
      showToast(data.error || 'Reservation failed', 'error');
    }
  } catch {
    showToast('Server error. Please try again.', 'error');
  }
}

// ─── LOAD FOODS ───────────────────────────────────────────────────────────────
async function loadFoods(filters = {}) {
  const grid = document.getElementById('food-grid');
  if (!grid) return;
  grid.innerHTML = '<p style="color:var(--text-light);grid-column:1/-1;padding:2rem;text-align:center">Loading meals... 🍽️</p>';
  try {
    const params = new URLSearchParams(filters).toString();
    const res = await fetch(`${API}/foods${params ? '?' + params : ''}`);
    const foods = await res.json();
    if (!foods.length) {
      grid.innerHTML = '<p style="color:var(--text-light);grid-column:1/-1;padding:2rem;text-align:center">No meals available right now. Check back later! 🕐</p>';
      return;
    }
    grid.innerHTML = foods.map(createFoodCard).join('');
  } catch {
    grid.innerHTML = '<p style="color:var(--red);grid-column:1/-1;padding:2rem;text-align:center">Could not load meals. Is the server running?</p>';
  }
}

function formatDate(str) {
  if (!str) return '—';
  return new Date(str).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' });
}

document.addEventListener('DOMContentLoaded', renderNav);
