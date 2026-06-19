/**
 * TAVOLA DEI SANTI — Cart Store
 * Gestione stato carrello con localStorage
 */

const Cart = (() => {
  let items = JSON.parse(localStorage.getItem('tds_cart') || '[]');

  function save() { localStorage.setItem('tds_cart', JSON.stringify(items)); }

  function add(product, qty = 1) {
    const existing = items.find(i => i.id === product.id);
    if (existing) {
      existing.qty = Math.min(existing.qty + qty, product.stock || 99);
    } else {
      items.push({ ...product, qty: Math.min(qty, product.stock || 99) });
    }
    save();
    updateCartUI();
    showToast(`✓ ${product.name} aggiunto al carrello`);
    animateCartIcon();
  }

  function remove(productId) {
    items = items.filter(i => i.id !== productId);
    save();
    updateCartUI();
    renderCartPage();
  }

  function updateQty(productId, qty) {
    const item = items.find(i => i.id === productId);
    if (item) {
      if (qty <= 0) { remove(productId); return; }
      item.qty = qty;
      save();
      updateCartUI();
      renderCartPage();
    }
  }

  function clear() { items = []; save(); updateCartUI(); renderCartPage(); }

  function getItems() { return [...items]; }

  function getTotalEur() {
    return items.reduce((sum, i) => sum + i.priceEur * i.qty, 0);
  }

  function getCount() { return items.reduce((sum, i) => sum + i.qty, 0); }

  function updateCartUI() {
    const count = getCount();
    document.querySelectorAll('.cart-count').forEach(el => {
      el.textContent = count;
      el.classList.toggle('visible', count > 0);
    });
  }

  function animateCartIcon() {
    document.querySelectorAll('.cart-btn').forEach(el => {
      el.classList.remove('cart-bounce');
      void el.offsetWidth;
      el.classList.add('cart-bounce');
    });
  }

  function renderTotal() {
    const totalEur = getTotalEur();
    document.querySelectorAll('.cart-total-price').forEach(el => {
      el.textContent = Currency.format(totalEur);
    });
    document.querySelectorAll('.cart-subtotal').forEach(el => {
      el.textContent = Currency.format(totalEur);
    });
    document.querySelectorAll('.cart-shipping').forEach(el => {
      const shipping = totalEur >= 80 ? 0 : 8.90;
      el.textContent = shipping === 0 ? 'GRATIS' : Currency.format(shipping);
    });
    document.querySelectorAll('.cart-grand-total').forEach(el => {
      const shipping = totalEur >= 80 ? 0 : 8.90;
      el.textContent = Currency.format(totalEur + shipping);
    });
  }

  function renderCartPage() {
    const container = document.getElementById('cart-items-container');
    if (!container) return;

    if (items.length === 0) {
      container.innerHTML = `
        <div style="text-align:center;padding:4rem 0">
          <div style="font-size:3rem;margin-bottom:1rem">🛒</div>
          <h3 style="font-family:var(--font-serif);color:var(--burgundy);margin-bottom:.75rem">Il tuo carrello è vuoto</h3>
          <p style="color:var(--muted);margin-bottom:2rem">Scopri i nostri prodotti e aggiungi qualcosa di speciale!</p>
          <a href="tienda.html" class="btn btn-primary">Vai al negozio</a>
        </div>`;
      renderTotal();
      return;
    }

    container.innerHTML = items.map(item => `
      <div class="cart-item" data-id="${item.id}">
        <div class="cart-item-image">
          <img src="${item.image}" alt="${item.name}" loading="lazy">
        </div>
        <div class="cart-item-info">
          <div class="cart-item-name">${item.name}</div>
          <div class="cart-item-variant">${item.variant || item.category}</div>
          <div class="quantity-selector" style="margin-bottom:.75rem">
            <button class="qty-btn" onclick="Cart.updateQty('${item.id}', ${item.qty - 1})">−</button>
            <input class="qty-input" type="number" value="${item.qty}" min="1" max="${item.stock || 99}"
              onchange="Cart.updateQty('${item.id}', parseInt(this.value))">
            <button class="qty-btn" onclick="Cart.updateQty('${item.id}', ${item.qty + 1})">+</button>
          </div>
          <button class="cart-item-remove" onclick="Cart.remove('${item.id}')">× Rimuovi</button>
        </div>
        <div class="cart-item-price" data-price-eur="${item.priceEur * item.qty}">
          ${Currency.format(item.priceEur * item.qty)}
        </div>
      </div>
    `).join('');
    renderTotal();
  }

  // Init
  updateCartUI();

  return { add, remove, updateQty, clear, getItems, getTotalEur, getCount, updateCartUI, renderTotal, renderCartPage };
})();

window.Cart = Cart;

// Toast helper
function showToast(msg, duration = 3000) {
  let toast = document.getElementById('global-toast');
  if (!toast) {
    toast = document.createElement('div');
    toast.id = 'global-toast';
    toast.className = 'toast';
    toast.innerHTML = '<span class="toast-icon">✓</span><span class="toast-msg"></span>';
    document.body.appendChild(toast);
  }
  toast.querySelector('.toast-msg').textContent = msg;
  toast.classList.add('show');
  clearTimeout(toast._timeout);
  toast._timeout = setTimeout(() => toast.classList.remove('show'), duration);
}
window.showToast = showToast;
