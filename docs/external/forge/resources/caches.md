Source: https://laravel.com/forge/docs/resources/caches.md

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

# Caches

> Learn how to connect to Redis™ and Memcached on your Laravel Forge server.

## Introduction

Laravel Forge automatically installs both [Memcached](https://www.memcached.org/) and [Redis™](https://redis.io/) when provisioning [App Servers](https://forge.laravel.com/docs/servers/types.md#app-servers) or [Cache Servers](https://forge.laravel.com/docs/servers/types.md#cache-servers). Both services are secured by default, remaining inaccessible from external networks and only available for local server connections.

## Connecting to Redis and Memcached

Both caching services are accessible via localhost using their standard ports:

```bash theme={null}
MEMCACHED_HOST=127.0.0.1
MEMCACHED_PORT=11211

REDIS_HOST=127.0.0.1
REDIS_PASSWORD=null
REDIS_PORT=6379
```

## Managing cache services

Both Redis and Memcached run as system services and can be managed through standard service commands if needed. Laravel Forge handles the initial configuration and setup automatically, ensuring optimal performance for your applications.

### Configuring Redis password

To configure the Redis password, navigate to the server's settings page. Then, click "Recipes" in the sidebar. Click the "Set password" button under the Redis section. After entering and confirming your desired password, click the "Add password" button to apply the changes.

## Network connectivity

When connecting your applications to Redis or Memcached from another server within your infrastructure, you can utilize [Laravel Forge's server network feature](https://forge.laravel.com/docs/resources/network.md#server-network) to establish secure internal connections between servers.

### External connections

Laravel Forge servers require SSH key authentication and don't support password-based access. When connecting to Redis through external clients, ensure you use your **private SSH key** for authentication.

For example, when connecting via [TablePlus](https://tableplus.com/):
