Source: https://laravel.com/forge/docs/servers/types.md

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

# Server Types

> Learn about the different types of servers you can provision with Laravel Forge.

## Introduction

Laravel Forge supports provisioning several different types of servers:

* Application Servers
* Web Servers
* Worker Servers
* Load Balancers
* Database Servers
* Cache Servers

Below, we will discuss each of these server types in more detail.

## Server Types

For reference, here is a breakdown of what is offered by each server type:

<table>
  <thead>
    <tr>
      <th>Type</th>
      <th>Nginx</th>
      <th>PHP</th>
      <th>MySQL / Postgres / MariaDB</th>
      <th>Redis, Memcached</th>
      <th>Node.js</th>
      <th>Meilisearch</th>
    </tr>
  </thead>

  <tbody>
    <tr>
      <td scope="col">App Server</td>
      <td align="middle">✅</td>
      <td align="middle">✅</td>
      <td align="middle">✅</td>
      <td align="middle">✅</td>
      <td align="middle">✅</td>

      <td align="middle" />
    </tr>

    <tr>
      <td scope="col">Web Server</td>
      <td align="middle">✅</td>
      <td align="middle">✅</td>

      <td align="middle" />

      <td align="middle" />

      <td align="middle">✅</td>

      <td align="middle" />
    </tr>

    <tr>
      <td scope="col">Database Server</td>

      <td align="middle" />

      <td align="middle" />

      <td align="middle">✅</td>

      <td align="middle" />

      <td align="middle" />

      <td align="middle" />
    </tr>

    <tr>
      <td scope="col">Cache Server</td>

      <td align="middle" />

      <td align="middle" />

      <td align="middle" />

      <td align="middle">✅</td>

      <td align="middle" />

      <td align="middle" />
    </tr>

    <tr>
      <td scope="col">Worker Server</td>

      <td align="middle" />

      <td align="middle">✅</td>

      <td align="middle" />

      <td align="middle" />

      <td align="middle" />

      <td align="middle" />
    </tr>

    <tr>
      <td scope="col">MeiliSearch Server</td>

      <td align="middle" />

      <td align="middle" />

      <td align="middle" />

      <td align="middle" />

      <td align="middle" />

      <td align="middle">✅</td>
    </tr>

    <tr>
      <td scope="col">Load Balancer</td>
      <td align="middle">✅</td>

      <td align="middle" />

      <td align="middle" />

      <td align="middle" />

      <td align="middle" />

      <td align="middle" />
    </tr>
  </tbody>
</table>

### App Servers

Application servers are designed to include everything you need to deploy a typical Laravel / PHP application within a single server. Therefore, they are provisioned with the following software:

* PHP
* Nginx
* MySQL / Postgres / MariaDB (if selected)
* Redis
* Memcached
* Node.js
* Supervisor

Application servers are the most typical type of server provisioned on Laravel Forge. If you're unsure which server type you need, most likely you should provision an application server. As you need to scale your application, you may look at provisioning dedicated servers for services such as your database or caching, but starting with an App server is recommended.

### Web Servers

Web servers contain the web server software you need to deploy a typical Laravel / PHP application, but they do not contain a database or cache. Therefore, these servers are meant to be [networked to](https://forge.laravel.com/docs/resources/network.md) other dedicated database and cache servers. Web servers are provisioned with the following software:

* PHP
* Nginx
* Node.js
* Supervisor

### Database Servers

Database servers are intended to function as dedicated MySQL / Postgres / MariaDB servers for your application. These servers are meant to be accessed by a dedicated application or web server via Laravel Forge's [network management features](https://forge.laravel.com/docs/resources/network.md). Database servers are provisioned with the following software, based on your selections during the server's creation:

* MySQL, MariaDB, or PostgreSQL

> [!WARNING]
>
> Laravel VPS does not support installing MariaDB.

### Cache Servers

Cache servers are intended to function as dedicated Redis / Memcached servers for your application. These servers are meant to be accessed by a dedicated application or web server via Laravel Forge's [network management features](https://forge.laravel.com/docs/resources/network.md). Cache servers are provisioned with the following software:

* Redis
* Memcached

### Worker Servers

Worker servers are intended to function as dedicated PHP queue workers for your application. These servers are intended to be networked to your web servers, do not include Nginx, and are not accessible via HTTP. Worker servers are provisioned with the following software:

* PHP
* Supervisor

### Meilisearch Servers

Meilisearch servers install [Meilisearch](https://meilisearch.com) to provide a blazingly fast search service to your application. They are intended to be connected to another server, and communicate via a [private network](https://forge.laravel.com/docs/resources/network.md#server-network).

A Meilisearch server will only display and manage one [Site](https://forge.laravel.com/docs/sites/the-basics.md). You cannot create or delete other sites on this server. When connecting to the Meilisearch server from a web or application server, you should connect to it via its private IP address.

### Load Balancers

Load balancers are meant to distribute incoming web traffic across your servers. To do so, load balancers use Nginx as a "reverse proxy" to evenly distribute the incoming traffic. Therefore, load balancers are only provisioned with Nginx.

Once provisioned you may [configure your load balancer](https://forge.laravel.com/docs/servers/load-balancing.md) to meet your needs.

### OpenClaw Servers

OpenClaw servers provide a minimal environment for running [OpenClaw](https://openclaw.ai) AI agents. These servers only install Homebrew and OpenClaw, and after provisioning, you are dropped straight into the shell to begin configuration.

> [!NOTE]
>
> OpenClaw servers are only available on [Laravel VPS](https://forge.laravel.com/docs/servers/laravel-vps.md).

For more information on configuring and managing OpenClaw servers, see the [OpenClaw integration](https://forge.laravel.com/docs/integrations/openclaw.md) documentation.
