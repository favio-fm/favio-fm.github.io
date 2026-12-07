---
titulo: One backend for every app: how we cut cost by ~40%
descripcion: Glik pivoted to partner dealerships. Instead of building three products, we put three channels on a single backend and the budget went from ~USD 50k to ~USD 30k.
fecha: 2026-12-07
slug: one-backend-40-percent-lower-cost
par: un-solo-backend-40-menos-costo
caso: Glik
imagen: /blog/img/un-solo-backend.webp
imagen_alt: Pixel art diorama: three channels (App, PWA and POS) connected to a single BFF backend that uses ERP, OCR and Auth, with Favio pointing at the hub.
estado: borrador
---

From March to May 2026 I worked with Glik, a motorcycle leasing fintech aiming at LatAm, as project lead and product consultant. The challenge came from a change of direction: the business stopped selling through its own store and started selling through partner dealerships.

It looked like a sales change, and it ended up changing the whole product.

## What existed couldn't carry the new model

The existing platform was a string of landing pages. The dealership model needed something else:

- **Several devices.** The customer on their phone, the dealership's salesperson and a point of sale.
- **External sellers.** People who don't work for Glik, handling sensitive data.
- **No room for fraud.** A motorcycle is handed over on a lease, so verifying the identity of whoever receives it is mandatory.

The first step was an impact analysis of the scope change: what could be kept, what had to be rebuilt and what each path would cost.

## The temptation: three products

With three channels (app, web and point of sale), the intuitive move is to build three products, each with its own logic. You see screens sooner, but every business rule ends up written three times, and every change has to be made and tested in three places.

## The decision: a BFF as the single layer

I proposed a single backend-for-frontend (BFF) in the middle:

- **On top**, the channels: a Flutter app, a PWA and the POS.
- **In the middle**, the BFF, with the business rules in one place.
- **Underneath**, the shared services: the ERP (Odoo), OCR and authentication.

Two more decisions weighed on cost:

1. **Reuse what had already been paid for.** The vendor had pieces that could keep working, so we connected them through headless APIs instead of rebuilding them.
2. **Native only where it's needed.** Anti-fraud, sessions and eKYC (identity verification) were built natively. Everything else goes through the common layer.

## The result

The budget went from ~USD 50k to ~USD 30k, about 40% less, without throwing away prior work.

The base was also ready to grow. Adding a new vertical (cars, e-bikes) or opening another country means adding a channel or a service on top of what already exists.

We organized it as a phased roadmap, from MVP to the full platform, with the Flutter, backend and QA team working on the same architecture.

## What I take from it

When the business pivots, the first thing I check is where the logic lives. If it lives in one place, every new channel is cheap. If it's scattered, every change gets paid for several times.

At Glik that architecture decision set how much every later idea would cost, which is why I treat it as a product decision.
