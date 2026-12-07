# Post de LinkedIn · Un solo backend (Glik)

Lo publica Favio desde su cuenta. Sugerencia: el enlace va en el primer comentario
(se suele recomendar para no perder alcance; no está verificado con datos, conviene probar).

## Español

Bajé ~40% el costo de un proyecto con una decisión que no tenía nada de comercial: dónde iba a vivir la lógica.

En Glik, una fintech de arrendamiento de motos, el negocio pasó de vender en tienda propia a vender con concesionarios aliados. La plataforma que había (una sucesión de landings) no aguantaba eso: varios dispositivos, vendedores externos y ningún margen para el fraude.

Lo intuitivo era armar tres productos: app, web y punto de venta. Propuse uno solo en el medio, un BFF (backend-for-frontend), con los tres canales encima, reusando por APIs lo que ya se le había pagado al proveedor y dejando nativo solo lo sensible: anti-fraude, sesiones y verificación de identidad.

El presupuesto pasó de ~USD 50k a ~USD 30k, y sumar un vertical o un país nuevo ahora es agregar un canal sobre la misma base.

Conté el caso completo en mi blog. El enlace está en el primer comentario.

#ProductManagement #Arquitectura #Fintech #LatAm

**Primer comentario:** https://faviofm.com/blog/un-solo-backend-40-menos-costo/

## English

I cut a project's cost by ~40% with a decision that had nothing to do with sales: where the logic would live.

At Glik, a motorcycle leasing fintech, the business moved from selling in its own store to selling through partner dealerships. The existing platform (a string of landing pages) couldn't carry that: several devices, external sellers and no room for fraud.

The intuitive move was three products: app, web and point of sale. I proposed one layer in the middle, a BFF (backend-for-frontend), with the three channels on top, reusing what had already been paid to the vendor through APIs and keeping only the sensitive parts native: anti-fraud, sessions and identity verification.

The budget went from ~USD 50k to ~USD 30k, and adding a new vertical or country now means adding a channel on the same base.

I wrote up the full case on my blog. Link in the first comment.

#ProductManagement #SoftwareArchitecture #Fintech #LatAm

**First comment:** https://faviofm.com/en/blog/one-backend-40-percent-lower-cost/
