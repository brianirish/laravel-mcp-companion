Source: https://herd.laravel.com/docs/macos/herd-pro-services/service-versions.md

---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://herd.laravel.com/docs/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://herd.laravel.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Version Matrix

# Services Version List

This page provides an overview of available Herd services on macOS in different versions. New versions are available regularly and they work great for general purpose development, but you can always install very specific versions by downloading them from their vendor or by using Brew or Docker.

## Databases

| Service | Version |
| :- | - |
| MariaDB | 10.11.6 |
| MariaDB | 11.8.x |
| MongoDB | 7.0.x |
| MySQL | 8.0.x |
| MySQL | 8.4.x |
| MySQL | 9.4.x |
| MySQL | 9.7.x |
| PostgreSQL | 14.x |
| PostgreSQL | 15.x |
| PostgreSQL | 16.x |
| PostgreSQL | 17.x |
| PostgreSQL | 18.x |

## Caches & Queues

| Service | Version |
| :- | - |
| Redis | 7.0.x |
| Redis | 7.4.x |
| Valkey | 7.2.x |
| Valkey | 8.0.x |
| Valkey | 8.1.x |

## Broadcasting

| Service | Version |
| :- | - |
| Reverb | 1.x |

## Search

| Service | Version |
| :- | - |
| Meilisearch | 1.x |
| Typesense | 0.26 |
| Typesense | 29.x |
| Typesense | 30.x |

## Storage

| Service | Version |
| :- | - |
| MinIO | RELEASE.2024-XX-XX |
| MinIO | RELEASE.2025-XX-XX |
| RustFS | 1.x |
