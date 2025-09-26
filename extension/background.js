/**
 * PriceDrop Tracker — background service worker (Manifest V3)
 *
 * Bridges content scripts <-> backend API and answers queries from the
 * popup. The backend URL is configurable via chrome.storage.
 */
'use strict';

const DEFAULT_BACKEND = 'http://localhost:8000';

function getBackend() {
  return new Promise((resolve) => {
    chrome.storage.local.get({ backendUrl: DEFAULT_BACKEND }, (items) => {
      resolve(items.backendUrl || DEFAULT_BACKEND);
    });
  });
}

async function api(path, options = {}) {
  const base = await getBackend();
  const res = await fetch(`${base}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text().catch(() => '');
    throw new Error(`API ${res.status}: ${text.slice(0, 200)}`);
  }
  return res.json();
}

chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  (async () => {
    switch (msg.type) {
      case 'TRACK_PRODUCT': {
        const p = msg.payload || {};
        // Upsert product, then record a price point
        const product = await api('/api/products', {
          method: 'POST',
          body: JSON.stringify({
            url: p.url,
            name: p.name || 'Untitled product',
            marketplace: p.marketplace || 'unknown',
            image: p.image || '',
            current_price: p.current_price,
          }),
        });
        return { ok: true, id: product.id, min_price: product.min_price ?? product.current_price };
      }
      case 'IS_TRACKED': {
        const data = await api('/api/products?page_size=200');
        const products = data.products || [];
        const found = products.find((it) => it.url === msg.payload.url);
        return { tracked: Boolean(found) };
      }
      case 'LIST_PRODUCTS': {
        const list = await api('/api/products');
        return { products: list };
      }
      case 'PRODUCT_HISTORY': {
        const history = await api(`/api/products/${msg.payload.id}/history`);
        return { history };
      }
      case 'GET_AFFILIATE': {
        const link = await api(`/api/products/${msg.payload.id}/affiliate`, { method: 'POST' });
        return { link };
      }
      case 'SET_TARGET': {
        const product = await api(`/api/products/${msg.payload.id}/target`, {
          method: 'PUT',
          body: JSON.stringify({ target_price: msg.payload.target_price }),
        });
        return { product };
      }
      case 'CLEAR_TARGET': {
        const product = await api(`/api/products/${msg.payload.id}/target`, { method: 'DELETE' });
        return { product };
      }
      case 'SET_BACKEND': {
        const url = msg.payload && msg.payload.url ? msg.payload.url : DEFAULT_BACKEND;
        await chrome.storage.local.set({ backendUrl: url });
        return { ok: true };
      }
      default:
        return { error: 'Unknown message type' };
    }
  })()
    .then(sendResponse)
    .catch((err) => sendResponse({ error: String(err.message || err) }));
  return true; // keep the message channel open for async response
});
