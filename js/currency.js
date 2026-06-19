/**
 * TAVOLA DEI SANTI — Currency Module
 * Gestione conversione EUR / USD / COP
 * Tassi di cambio dal foglio di liquidazione importazione
 */

const Currency = (() => {
  // ── Tassi di cambio (dal foglio Excel, aggiornabili via N8N scraping) ──
  const RATES = {
    EUR: 1.0000,
    USD: 1.1500,       // 1 EUR = 1.15 USD  (dal foglio)
    COP: 4138.70       // 1 EUR = 4138.70 COP (dal foglio)
  };

  const SYMBOLS = { EUR: '€', USD: '$', COP: '$' };
  const LABELS  = { EUR: 'EUR', USD: 'USD', COP: 'COP' };
  const LOCALES = { EUR: 'it-IT', USD: 'en-US', COP: 'es-CO' };

  let current = localStorage.getItem('tds_currency') || 'EUR';
  const listeners = [];

  function get() { return current; }
  function getRate() { return RATES[current]; }
  function getSymbol() { return SYMBOLS[current]; }

  function set(code) {
    if (!RATES[code]) return;
    current = code;
    localStorage.setItem('tds_currency', code);
    listeners.forEach(fn => fn(code));
    updateAllPrices();
  }

  function convert(amountEUR) {
    return amountEUR * RATES[current];
  }

  function format(amountEUR) {
    const converted = convert(amountEUR);
    if (current === 'COP') {
      // COP senza decimali, con punto come separatore migliaia
      return `$ ${Math.round(converted).toLocaleString('es-CO')} COP`;
    }
    const symbol = SYMBOLS[current];
    const label  = LABELS[current];
    return `${symbol}${converted.toFixed(2)} ${label}`;
  }

  function formatShort(amountEUR) {
    const converted = convert(amountEUR);
    if (current === 'COP') return `$${Math.round(converted).toLocaleString('es-CO')}`;
    return `${SYMBOLS[current]}${converted.toFixed(2)}`;
  }

  function onCurrencyChange(fn) { listeners.push(fn); }

  function updateAllPrices() {
    // Aggiorna tutti gli elementi con data-price-eur
    document.querySelectorAll('[data-price-eur]').forEach(el => {
      const eur = parseFloat(el.dataset.priceEur);
      if (!isNaN(eur)) el.textContent = format(eur);
    });
    document.querySelectorAll('[data-price-original-eur]').forEach(el => {
      const eur = parseFloat(el.dataset.priceOriginalEur);
      if (!isNaN(eur)) el.textContent = format(eur);
    });
    // Aggiorna pulsanti currency switcher
    document.querySelectorAll('.currency-btn').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.currency === current);
    });
    // Animazione price-update
    document.querySelectorAll('.price, .product-price').forEach(el => {
      el.classList.remove('price-update');
      void el.offsetWidth; // reflow
      el.classList.add('price-update');
    });
    // Aggiorna totale carrello
    if (typeof Cart !== 'undefined') Cart.renderTotal();
  }

  function initSwitcher() {
    document.querySelectorAll('.currency-btn').forEach(btn => {
      btn.addEventListener('click', () => set(btn.dataset.currency));
    });
    // Imposta stato iniziale
    document.querySelectorAll('.currency-btn').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.currency === current);
    });
  }

  function updateRates(newRates) {
    // Chiamato da N8N per aggiornare i tassi live
    Object.assign(RATES, newRates);
    updateAllPrices();
    console.log('[Currency] Tassi aggiornati:', RATES);
  }

  return { get, set, getRate, getSymbol, convert, format, formatShort, onCurrencyChange, initSwitcher, updateAllPrices, updateRates, RATES, SYMBOLS };
})();

window.Currency = Currency;
