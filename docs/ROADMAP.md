# Roadmap

Status: version 0.3.0 (2026-08-12)

## v0.4 — Reliability & data

- [ ] Migrate from SQLite to PostgreSQL (Supabase/Railway-compatible) for
      multi-instance deployments and larger datasets.
- [ ] Store price snapshots with timezone-aware timestamps and UTC
      normalization.
- [x] Configurable retention policies per product (`retention_days` column;
      the global prune window applies when unset).
- [x] Export with date-range filter (`date_from` / `date_to`); scheduled
      exports (cron/webhook) still open.

## v0.5 — Smarter alerts

- [ ] Price prediction: linear regression on recent history to flag
      "likely to drop" products before the drop happens.
- [x] Velocity alerts: notify when a product drops X% within Y hours
      (`VELOCITY_PCT`, `VELOCITY_HOURS`, `services/velocity.py`).
- [x] Per-product alert threshold (`alert_threshold_pct`); the cooldown stays
      per product with the global window.
- [x] Digest builder summarising the last 24 hours (`services/digest.py`);
      scheduled delivery still open.

## v0.6 — Ecosystem

- [ ] Official Chrome Web Store release of the extension (CI-signed CRX).
- [ ] Multi-marketplace support: Tokopedia, Blibli, Lazada via the same
      fetcher/plugin interface.
- [ ] Plugin architecture for new marketplaces (contributor-friendly).
- [ ] Public REST API with scoped API keys and usage quotas.

## v0.7 — Mobile & UX

- [ ] PWA frontend for the dashboard (offline-ready, installable).
- [ ] Push notifications via Web Push in addition to Telegram.
- [ ] Product "watchlist" folders/collections.
- [ ] i18n: full English and Indonesian UI.

## Ideas backlog

- Browser extension tracking history sync across devices.
- CSV import of wishlist products (bulk tracking).
- Shareable drop alerts (public links per product).
- Affiliate earnings dashboard with click attribution.
