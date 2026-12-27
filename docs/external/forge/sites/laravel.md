Source: https://laravel.com/forge/docs/sites/laravel.md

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

# Laravel

> Laravel Forge provides first-class support for Laravel applications.

## Introduction

Laravel Forge provides first-class support for applications running [Laravel](https://laravel.com), allowing you to quickly toggle and configure:

* Laravel's Task Scheduler
* Laravel's Maintenance Mode
* Laravel Horizon
* Laravel Octane
* Laravel Reverb
* Laravel Nightwatch
* Inertia.js Server Side Rendering (SSR)

To accomplish this, Laravel Forge parses the `composer.lock` file from your application and inspects for the presence and version of the packages above.

### Requirements

Laravel Forge will only show the application panel in the site's Overview tab for Laravel framework installations of version `5.0` or later. In addition, the panel's supported packages must meet the following version requirements:

| Dependency | Minimum Version |
| - | - |
| `laravel/framework` | `5.0` |
| `laravel/horizon` | `1.0` |
| `laravel/octane` | `1.0` |
| `laravel/pulse` | `1.0` |
| `laravel/reverb` | `*` |
| `inertiajs/inertia-laravel` | `0.6.6` |

## Laravel Scheduler

You may quickly enable or disable the Laravel scheduler via the "Laravel Scheduler" toggle. Laravel Forge will create the required [Scheduler](https://forge.laravel.com/docs/resources/scheduler.md) for you.

> [!NOTE]
>
> Laravel Forge will automatically configure the scheduler to run every minute using the site's configured PHP version.

## Maintenance mode

If you have deployed a Laravel application, Laravel Forge allows you to make use of Laravel's maintenance mode feature. To enable it, click the "Maintenance mode" toggle in the "Laravel" section of the site's Overview tab, then confirm in the dialog. Laravel Forge will run the `php artisan down` Artisan command within your application, which will make your site unavailable. When the site is in maintenance mode, click the toggle again and confirm to make your site available again.

### Maintenance mode "secret"

Laravel 8.0+ applications can make use of the "secret" option to bypass maintenance mode. Using this option with older versions of Laravel is not supported.

## Laravel Horizon

You may quickly enable or disable the Laravel Horizon daemon via the "Laravel Horizon" toggle. Laravel Forge will create the required Horizon daemon for you.

If the site's deploy script does not contain the `horizon:terminate` command, Laravel Forge will automatically append it for you.

### Converting existing daemons

If your server is already configured with a daemon that runs Laravel Horizon, Laravel Forge will offer to convert the daemon for you. This process links the site's ID and the daemon's ID together, allowing Forge to manage the daemon for you.

## Laravel Octane

You may quickly enable or disable the Laravel Octane daemon via the "Laravel Octane" toggle. Laravel Forge will create the required Octane daemon and install Octane dependencies for you.

When enabling the Octane daemon, Laravel Forge will ask you to provide the port number you would like to use for the Octane server as well as your Octane server of choice.

If the site's deploy script does not contain the `octane:reload` command, Laravel Forge will automatically append it for you.

> [!NOTE]
>
> Before enabling Laravel Octane, you must set the `OCTANE_SERVER` environment variable to the Octane server you choose.

### Converting existing daemons

If your server is already configured with a daemon that runs Laravel Octane, Laravel Forge will offer to convert the daemon for you. This process links the site's ID and the daemon's ID together, allowing Forge to manage the daemon for you.

## Laravel Reverb

Determining the correct server type for hosting Laravel Reverb depends on your configuration requirements. You may use the table below to help inform your decision:

| Configuration | App Server | Web Server |
| - | :-: | :-: |
| Reverb server alongside Laravel application | ⊙ | |
| Dedicated Reverb server | | ⊙ |
| Dedicated Reverb server with Pulse | ⊙ | |
| Dedicated Reverb server with Pulse (separate ingest and / or database) | | ⊙ |

Once your preferred server has been provisioned, you should [add a new site](https://forge.laravel.com/docs/sites/the-basics.md#creating-sites) and [install your Reverb-enabled Laravel application](https://forge.laravel.com/docs/sites/the-basics.md#apps-projects) from your version control provider of choice.

Now, you may quickly enable or disable Laravel Reverb via the "Laravel Reverb" toggle within Laravel Forge's application panel in the site's Overview tab. When enabling Reverb, Forge will create the Reverb daemon, install the required dependencies, and configure the server for optimum performance.

Additionally, Laravel Forge will prompt for additional information required to setup the server per your requirements.

* **Public Hostname:** Used to update the Nginx configuration of the site, allowing Reverb connections to be accepted by the server on the given hostname. Laravel Forge will default to a subdomain of the site's current hostname, but you are free to customize this value. For example, if the site's hostname is `example.com`, Forge will default Reverb's hostname to `ws.example.com`.
* **Port:** Used to instruct the Reverb daemon which server port it should run on. Laravel Forge will proxy requests for the given public hostname to this port.
* **Maximum Concurrent Connections:** The number of connections your Reverb server can handle will depend on a combination of the resources available on the server and the amount of connections and messages being processed. You should enter the number of connections the server can manage before it should prevent new connections. This option will update the server's allowed open file limit, Nginx's allowed open file and connection limit, and install the `ev` event loop if required.

> [!WARNING]
>
> Laravel Forge ensures the hostname provided during Reverb's installation process is publicly accessible by adding a new server block to your existing site's Nginx configuration. This server block is contained within a new file and is not available to edit from the Forge UI dashboard.

If the site's deploy script does not contain the `reverb:restart` command, Laravel Forge will automatically append it for you.

### SSL

If an SSL certificate exists for your site which protects Reverb's configured hostname, Laravel Forge will automatically install it when enabling Reverb, ensuring your Reverb server is accessible via secure WebSockets (`wss`).

If Reverb is installed before a valid certificate is available, you may request a new certificate for Reverb's configured hostname from your site's "SSL" tab. Laravel Forge will automatically configure secure WebSockets for Reverb as soon as the certificate is activated. Forge will also pre-populate the "Domains" SSL form input with Reverb's hostname when requesting a certificate.

After activating SSL on a Reverb-enabled site, you should ensure the following environment variables are properly defined before redeploying your site:

```
REVERB_PORT=443
REVERB_SCHEME=https

VITE_REVERB_PORT="${REVERB_PORT}"
VITE_REVERB_SCHEME="${REVERB_SCHEME}"

MIX_REVERB_PORT="${REVERB_PORT}"
MIX_REVERB_SCHEME="${REVERB_SCHEME}"
```

### Converting existing daemons

If your server is already configured with a daemon that runs Laravel Reverb, Laravel Forge will manage the daemon for you. This process links the site's ID and the daemon's ID together, allowing Forge to manage the daemon on your behalf.

> [!WARNING]
>
> When disabling Reverb, Laravel Forge will remove the daemon and ensure the public hostname is no longer accessible. However, any settings Forge updated when enabling Reverb, such as open file and connection limits, will not be reset and any PHP extensions installed will not be removed.

## Inertia server-side rendering (SSR)

You may quickly enable or disable the Inertia SSR daemon via the "Inertia SSR" toggle. Laravel Forge will create the required Inertia SSR daemon for you.

When enabling the Inertia daemon, Laravel Forge will ask you to provide a few more details. You may also choose whether Forge should update your deploy script to append the Inertia SSR stop command.

### Converting existing daemons

If your server is already configured with a daemon that runs Inertia SSR, Laravel Forge will offer to convert the daemon for you. This process links the site's ID and the daemon's ID together, allowing Forge to manage the daemon for you.
