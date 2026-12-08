# Diamond Inventory Pipeline

<!-- Plantilla: reemplaza cada comentario con tu contenido y bórralos al terminar.
     Escribe corto y concreto. El lector es un ingeniero ocupado. -->

A small pipeline that ingests diamond inventory from three suppliers with different
formats, normalizes and validates it, picks the best offer per stone, prices it, and
publishes changes idempotently to a local store (SQLite standing in for Shopify).

## Quick start

```bash
python -m pipeline data/run1 --db store.db
python -m pipeline data/run2 --db store.db
pytest
```

<!-- Pega aquí un ejemplo real del reporte que imprime tu pipeline. -->

## How it works

First to-do should be to identify each provider

<!-- 4–6 líneas o un diagrama simple:
     parse (per supplier) → normalize & validate → pick best offer → price → diff against store → publish → report -->

## Design decisions and tradeoffs

<!-- La sección más importante. 4–6 decisiones, cada una con: qué decidiste, qué alternativa
     descartaste y por qué. Ideas:
     - SKU por certificado en vez de por ID del proveedor.
     - Rechazar el registro y seguir, en vez de fallar la corrida completa.
     - Archivar en vez de borrar.
     - Decimal en vez de float para dinero.
     - Cómo detectas "cambió algo" para que la publicación sea idempotente.
     - Cualquier ambigüedad del enunciado y cómo la interpretaste. -->

## Data quality

<!-- Qué problemas trae cada proveedor y cómo los manejas. Qué harías con los rechazos en
     producción (¿alertar?, ¿avisar al proveedor?, ¿umbral para detener la publicación?). -->

## Running this in production

<!-- Cómo lo llevarías a su stack, sin construirlo:
     - Los feeds llegan a S3 → un evento dispara una tarea (Lambda o ECS según el tamaño).
     - Shopify: límites de la API, reintentos con backoff, publicar en lotes, idempotencia.
     - Qué pasa si un feed llega vacío o con la mitad de filas (¿archivas todo? probablemente no).
     - Monitoreo: qué métricas y alertas pondrías.
     - Cómo evitar que dos corridas se pisen. -->

## How I used AI coding agents

<!-- Concreto, no genérico. 2–3 ejemplos de tus NOTES.md:
     - "Asked Claude Code to ... It produced ... I caught ... and changed it to ..."
     - Qué delegaste, qué revisaste siempre, cuándo no confiaste en el resultado. -->

## What I'd do next

<!-- 3–5 bullets: lo que dejaste fuera a propósito y por qué. -->
