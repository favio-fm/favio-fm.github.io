---
titulo: Un solo backend para todas las apps: cómo bajamos ~40% el costo
descripcion: Glik pivotó a concesionarios aliados. En vez de construir tres productos, pusimos tres canales sobre un solo backend y el presupuesto bajó de ~USD 50k a ~USD 30k.
fecha: 2026-12-07
slug: un-solo-backend-40-menos-costo
par: one-backend-40-percent-lower-cost
caso: Glik
imagen: /blog/img/un-solo-backend.webp
imagen_alt: Diorama en pixel art: tres canales (App, PWA y POS) conectados a un solo backend BFF, que a su vez usa ERP, OCR y Auth, con Favio señalando el centro.
estado: borrador
---

Entre marzo y mayo de 2026 trabajé con Glik, una fintech de arrendamiento de motos con la mira puesta en LatAm, como líder de proyectos y consultor de producto. El reto venía de un cambio de rumbo: el negocio dejó de vender en tienda propia y pasó a vender a través de concesionarios aliados.

Parecía un cambio comercial y terminó cambiando el producto completo.

## Lo que había no aguantaba el modelo nuevo

La plataforma existente era una sucesión de landings. El modelo con concesionarios pedía otra cosa:

- **Varios dispositivos.** El cliente en su teléfono, el vendedor del concesionario y un punto de venta.
- **Vendedores externos.** Gente que no es de Glik y que opera con datos sensibles.
- **Ningún margen para el fraude.** Se entrega una moto en arrendamiento, así que validar la identidad de quien la recibe es obligatorio.

Lo primero fue un impact analysis del cambio de alcance: qué se podía conservar, qué había que rehacer y cuánto costaba cada camino.

## La tentación: tres productos

Con tres canales (app, web y punto de venta), lo intuitivo es armar tres productos, cada uno con su propia lógica. Así se ven pantallas antes, pero cada regla de negocio termina escrita tres veces, y cada cambio hay que hacerlo y probarlo en tres lugares.

## La decisión: un BFF como capa única

Propuse un solo backend-for-frontend (BFF) en el medio:

- **Arriba**, los canales: una app en Flutter, una PWA y el POS.
- **En el medio**, el BFF, con las reglas de negocio en un solo lugar.
- **Abajo**, los servicios compartidos: el ERP (Odoo), el OCR y la autenticación.

Otras dos decisiones pesaron en el costo:

1. **Reusar lo que ya se había pagado.** El proveedor tenía piezas que podían seguir sirviendo, así que las conectamos por APIs headless en vez de rehacerlas.
2. **Nativo solo donde hace falta.** Anti-fraude, sesiones y eKYC (la verificación de identidad) se hicieron nativos. El resto pasa por la capa común.

## El resultado

El presupuesto bajó de ~USD 50k a ~USD 30k, alrededor de un 40% menos, sin tirar el trabajo previo.

La base además quedó lista para crecer. Sumar un vertical nuevo (carros, e-bikes) o abrir otro país es agregar un canal o un servicio encima de lo que ya existe.

Lo organizamos en un roadmap por fases, del MVP a la plataforma completa, con el equipo de Flutter, backend y QA trabajando sobre la misma arquitectura.

## Lo que me llevo

Cuando el negocio pivota, lo primero que reviso es dónde vive la lógica. Si está en un solo lugar, cada canal nuevo cuesta poco. Si está repartida, cada cambio se paga varias veces.

En Glik esa decisión de arquitectura fijó cuánto iban a costar las ideas que vinieran después, y por eso la trato como una decisión de producto.
