/**
 * TAVOLA DEI SANTI — N8N API Client
 * Comunicazione con i workflow N8N
 * Fallback a catalog.json locale se N8N non disponibile
 */

const API = (() => {
  const N8N_BASE = 'http://localhost:5678/webhook';
  const LOCAL_CATALOG = 'n8n/catalog.json';
  let productsCache = null;

  async function getProducts(filters = {}) {
    // Prova N8N prima, poi fallback locale
    try {
      const res = await fetch(`${N8N_BASE}/products`, { signal: AbortSignal.timeout(2000) });
      if (res.ok) {
        const data = await res.json();
        productsCache = data.products || data;
        return applyFilters(productsCache, filters);
      }
    } catch (e) { /* N8N non disponibile, usa locale */ }

    // Fallback: catalog.json locale
    try {
      const res = await fetch(LOCAL_CATALOG);
      const data = await res.json();
      productsCache = data.products;
      return applyFilters(productsCache, filters);
    } catch (e) {
      console.error('[API] Impossibile caricare il catalogo:', e);
      return [];
    }
  }

  async function getProduct(slug) {
    const all = await getProducts();
    return all.find(p => p.slug === slug || p.id === slug) || null;
  }

  async function submitOrder(orderData) {
    try {
      const res = await fetch(`${N8N_BASE}/orders`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...orderData,
          currency: Currency.get(),
          totalEur: Cart.getTotalEur(),
          totalFormatted: Currency.format(Cart.getTotalEur()),
          timestamp: new Date().toISOString()
        })
      });
      return { success: res.ok, data: await res.json().catch(() => ({})) };
    } catch (e) {
      // Salva ordine localmente se N8N non disponibile
      const orders = JSON.parse(localStorage.getItem('tds_orders') || '[]');
      const order = { id: Date.now(), ...orderData, items: Cart.getItems(), status: 'pending_sync' };
      orders.push(order);
      localStorage.setItem('tds_orders', JSON.stringify(orders));
      return { success: true, data: order, offline: true };
    }
  }

  async function triggerScraping() {
    try {
      const res = await fetch(`${N8N_BASE}/scrape`, { method: 'POST', signal: AbortSignal.timeout(5000) });
      return res.ok;
    } catch (e) { return false; }
  }

  async function getScrapedPrices() {
    try {
      const res = await fetch(`${N8N_BASE}/prices`, { signal: AbortSignal.timeout(2000) });
      if (res.ok) return await res.json();
    } catch (e) {}
    return null;
  }

  function applyFilters(products, { category, search, sort, featured } = {}) {
    let result = [...(products || [])];
    if (category && category !== 'all') result = result.filter(p => p.category === category);
    if (featured) result = result.filter(p => p.featured);
    if (search) {
      const q = search.toLowerCase();
      result = result.filter(p => p.name.toLowerCase().includes(q) || p.description.toLowerCase().includes(q) || (p.tags || []).some(t => t.includes(q)));
    }
    if (sort === 'price-asc')  result.sort((a, b) => a.priceEur - b.priceEur);
    if (sort === 'price-desc') result.sort((a, b) => b.priceEur - a.priceEur);
    if (sort === 'name')       result.sort((a, b) => a.name.localeCompare(b.name));
    return result;
  }

  return { getProducts, getProduct, submitOrder, triggerScraping, getScrapedPrices };
})();

window.API = API;
