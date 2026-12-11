Source: https://laravel.com/forge/docs/servers/load-balancing.md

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

# Load Balancing

> Learn how to horizontally scale your application using load balancers.

## Introduction

Load balancers are used to distribute web traffic amongst two or more servers and are often used for websites which receive high volumes of traffic.

## Creating load balanced sites

Load balanced sites can only be created on [load balancer servers](https://forge.laravel.com/docs/servers/types.md#load-balancers).

To create a new load balanced site, navigate to the server’s dashboard, and click New site. Next, provide the name of the site, the balancing method and add the servers you want to balance the traffic to.

> [!WARNING]
>
> The selected servers must have a site with a matching domain, otherwise traffic will not be routed correctly. Forge domains (`on-forge.com`) are not available for load balancers.

## Load balancer methods

Laravel Forge allows you to select one of three load balancer methods:

1. **Round-robin** - the default method, where requests are distributed evenly across all servers.
2. **Least connections** - requests are sent to the server with the least connections.
3. **IP hash** - the server to which a request is sent is determined by the client IP address. This means that requests from the same address are always handled by the same server unless it is unavailable.

You may switch load balancers method at any time.

> [!NOTE]
>
> You can learn more about how Nginx load balancers work by [consulting the Nginx documentation](https://docs.nginx.com/nginx/admin-guide/load-balancer/http-load-balancer/#method).

## Server configurations

### Server weights

Each server balanced by the load balancer can be configured with different weights, indicating that some servers should serve more traffic than others. For example, if you have two servers in your load balancer, one with a weight of 5 and the other with 1, then the first server would be sent five out of every six requests made to the load balancer.

### Backup servers

Individual servers can be marked as a **backup**. Backup servers will receive no traffic unless all other servers managed by the load balancer are not responding.

### Pausing traffic

You may pause traffic to a specific server being managed by the balancer. While paused, the selected server will no longer serve incoming traffic. You may unpause the server at any time.

## SSL

Typically, SSL certificates are installed on the individual application servers. However, when using load balancing, the certificate should be configured on the load balancer itself. You should consult the [SSL documentation](https://forge.laravel.com/docs/sites/domains.md#certificates) for more information on managing SSL certificates for your servers, including load balancers.

When using SSL on a load balancer, you will likely need to configure the "trusted proxies" for your application. For Laravel applications, consult the [trusted proxies documentation](https://laravel.com/docs/requests#configuring-trusted-proxies).
