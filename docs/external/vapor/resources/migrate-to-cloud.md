Source: https://docs.vapor.build/resources/migrate-to-cloud.md

---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://docs.vapor.build/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://docs.vapor.build/llms.txt
> Use this file to discover all available pages before exploring further.

# Migrate to Cloud

> Learn how to migrate your application from Laravel Vapor to Laravel Cloud

While Vapor and Cloud serve similar use cases, Laravel Cloud provides a simpler operational model and a more predictable runtime environment. Migrating allows you to keep the same Laravel application while reducing infrastructure complexity.

## How to migrate

If you’re running applications on Laravel Vapor, the migration process focuses on mapping your existing configuration and deployment workflows to Laravel Cloud equivalents. The [Vapor to Cloud migration guide](https://cloud.laravel.com/migration-vapor-cloud) explains why teams migrate and how to move an existing application.
