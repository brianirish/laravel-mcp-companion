Source: https://laravel.com/forge/docs/servers/monitoring.md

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

# Monitoring

> Learn how to configure server monitoring in Laravel Forge.

## Introduction

Laravel Forge can be configured to monitor the following metrics on your server and email you when their state changes:

* **CPU Load Average** - tracks the server's load average. This is based on the average system load over a one-minute interval.
* **Used Disk Space** - tracks the amount of disk space that has been used on the primary drive.
* **Used Memory** - tracks how much of the RAM is in active use.

> [!WARNING]
>
> Server monitoring is only available on the Business plan.

## Managing server monitors

### Creating monitors

To create a server monitor, navigate to the server's dashboard, click the "Observe" tab, and click the "Add monitor" button. Select the metric type, configure the thresholds and provide an email address to notify. Once done, click "Create server monitor".

> [!NOTE]
>
> Laravel Forge will only accept one email address to notify. If you need to notify multiple people, you should create a distribution list such as `team@example.com`.

### Deleting monitors

To delete a server monitor, navigate to the server's dashboard and click the "Observe" tab. Locate the server monitor you wish to delete, click the action dropdown next to the server monitor, and select "Delete".

## Stat collection frequencies

The CPU Load and Used Memory metric data will be collected every minute. The Disk Space metric will be collected hourly.
