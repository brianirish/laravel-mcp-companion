Source: https://laravel.com/forge/docs/resources/network.md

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

# Network

> Learn how to manage your server network and firewall.

## Introduction

Laravel Forge provides comprehensive network management capabilities. This includes firewall configuration and server-to-server connectivity management, allowing you to control traffic flow and establish secure connections between your infrastructure components.

> [!NOTE]
>
> Manually created `ufw` rules on your server won't appear in the Laravel Forge dashboard. Forge only displays and manages rules created through its interface.

## Managing server networks and firewalls

### Server networks

Server networks simplify the process of connecting servers for dedicated database, cache, or queue functionality. To establish internal network connections, servers must meet these requirements:

* Created by the same server provider
* Using identical server provider credentials
* Owned by the same user account
* Located within the same geographical region and VPC

Once network access is granted between servers, you can connect using private IP addresses for secure, high-performance internal communication.

> [!NOTE]
>
> Laravel VPS servers created within the same organization are automatically placed on a shared VPC that is private to that organisation, so traffic between them is routed internally even when using public IP addresses. No private IP is provided in the Forge UI as a result.

## Firewall management

Laravel Forge provides complete firewall control, allowing you to open specific ports to internet traffic. Common use cases include opening port `21` for FTP services or custom application ports.

### Creating firewall rules

To create a firewall rule, navigate to your server's settings page and click the "Network" tab. Then, click the "Add rule" button. Configure the rule by specifying the port or port range, type, and optionally restrict access to specific IP addresses. Click the "Create rule" button to apply the new firewall configuration.

When creating rules, you can specify port ranges using the format `8000:8010` to open multiple consecutive ports, or provide multiple IP addresses as a comma-separated list for enhanced security.

### Deleting firewall rules

To delete a firewall rule, navigate to your server's "Network" tab. Then, click on the dropdown next to the rule you want to remove. Click the "Delete" dropdown item and confirm the deletion.

**Warning:** Never delete the SSH rule (typically port 22) as this will prevent Laravel Forge from connecting to and managing your server.

### Enhanced security options

You can restrict port access to specific IP addresses for additional security. The "From IP Address" field accepts multiple addresses as a comma-separated list: `192.168.1.1,192.168.1.2,192.168.1.3`.

If you restrict the SSH rule (typically port 22), you must allow the [Laravel Forge IP addresses](https://forge.laravel.com/docs/introduction.md#laravel-forge-ip-addresses).

### Allow and deny rules

Configure traffic permissions by selecting allow or deny actions for each rule. Deny rules prevent matching traffic from reaching services and are automatically prioritized above allow rules for proper security enforcement.

> [!NOTE]
>
> New IPv4 deny rules are positioned above existing deny rules for optimal priority handling. IPv6 rules currently don't support first-priority positioning in UFW.

## Default firewall configuration

Laravel Forge automatically configures essential firewall rules during server provisioning:

* **SSH:** Port 22 access from any IP address
* **HTTP:** Port 80 access from any IP address
* **HTTPS:** Port 443 access from any IP address

While port 22 remains open for SSH connections, only SSH key-based authentication is accepted, preventing brute force attacks. **Never delete the SSH rule—doing so will break Forge's ability to connect to and manage your server.**

Mail ports (25, 465, 587) are blocked by default on Laravel VPS servers to prevent abuse. If you need to send email from your server, use an HTTP / API based service like [Resend](https://resend.com), or contact [Laravel Forge support](https://forge.laravel.com/docs/support.md) to request these ports be unblocked.

### Health check service IP addresses

If you have enabled [deployment health checks](https://forge.laravel.com/docs/sites/deployments.md#deployment-health-checks) for your sites, you should ensure that the health check IP addresses are allowed through your HTTP and HTTPS firewall rules. Health check requests are made from these addresses to verify your application is accessible after deployments. These IPs will **not make** SSH connections to the server.

See [health check service IP addresses](https://forge.laravel.com/docs/sites/deployments.md#health-check-service-ip-addresses) for the current list, grouped by region. Forge changed these addresses on December 10, 2026, so remove the previous addresses (`209.38.170.132`, `206.189.255.228`, and `139.59.222.70`) from your firewall rules.

Alternatively, you can allow the health check service by its `User-Agent` header value: `Laravel-Healthcheck/1.0`.

### Recovering from deleted SSH rules

If you accidentally delete the SSH firewall rule (typically port 22), Forge loses server connectivity and cannot restore the rule automatically. To resolve this issue:

1. Access your server directly through your cloud provider's console (such as DigitalOcean's remote access feature)
2. Connect as the `root` user
3. Restore SSH access by running: `ufw allow 22`

This will re-establish Forge's connection capability to your server.
