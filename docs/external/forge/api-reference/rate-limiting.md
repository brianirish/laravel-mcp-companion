Source: https://laravel.com/forge/docs/api-reference/rate-limiting.md

---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://forge.laravel.com/docs/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://forge.laravel.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Rate Limiting

> Learn about rate limiting in the Laravel Forge API.

The Laravel Forge API implements rate limiting to ensure fair usage and protect against abuse.
The default rate limit is set to **60 requests per minute** per authenticated user.

API responses include the `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and `X-RateLimit-Reset` headers to provide information about the rate limit.

## Requesting a higher rate limit

If the default rate limit is insufficient for your workflow, you can request an adjustment by contacting our support team at [forge@laravel.com](mailto:forge@laravel.com). Please include a description of your use-case so we can properly review your request.
