Source: https://docs.envoyer.io/introduction.md

---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://docs.envoyer.io/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://docs.envoyer.io/llms.txt
> Use this file to discover all available pages before exploring further.

# Introduction

> Welcome to Envoyer, a zero downtime deployment service for PHP.

> [card] [Create An Account](https://envoyer.io/auth/register)
>
> Create your Envoyer account today

> [card] [Watch More](https://laracasts.com/series/envoyer)
>
> Watch the free Envoyer series on Laracasts

## What Is Envoyer?

[Envoyer](https://envoyer.io) is a zero downtime deployment service for PHP. Some highlights of Envoyer's features include:

* GitHub, GitLab & Bitbucket Integration

* GitLab Self-Hosted Integration

* Seamless Deployment Rollbacks

* Application Health Checks

* Integrated Chat Notifications

* Tuned for Laravel Apps

* Deploy any PHP Project

* Unlimited Deployments

* Deploy to Multiple Servers

* Cron Job Monitoring

* Unlimited Team Members

* Customize Your Deployments

* Import Your [Laravel Forge](https://forge.laravel.com) Servers

#### Requirements

* Envoyer supports Ubuntu and FreeBSD servers.

* The server must have `scp` installed.

## Forge Integration

[Laravel Forge](https://forge.laravel.com) now offers a first-party integration with Envoyer. [Learn more](https://blog.laravel.com/forge-zero-downtime-deployments).


## Envoyer IP Addresses

If you are restricting SSH access to your server, self-hosted GitLab, or Bitbucket workspace using IP whitelisting, you **must** whitelist the following IP addresses:

* `52.54.75.189`

* `52.86.8.22`

* `98.84.238.200`

> [!NOTE]
>
> Envoyer changed its IP addresses on December 10, 2026. Remove the previous addresses from your whitelist: `159.65.47.205`, `157.245.120.132`, `134.122.14.47`, and `144.126.248.121`.

You may also need to whitelist the [Health Check IP addresses](https://docs.envoyer.io/projects/management.md#health-check-ip-addresses).

## Envoyer API

Envoyer provides a powerful API that allows you to manage your servers programmatically, providing access to the vast majority of Envoyer features. You can find the Envoyer API documentation [here](https://envoyer.io/api-documentation).

## Limitations

Envoyer is not necessary for applications running [Laravel Octane](https://github.com/laravel/octane), as Octane already includes zero-downtime deployments out of the box.

## Legal and Compliance

Our [Terms of Service](https://envoyer.io/terms) and [Privacy Policy](https://envoyer.io/privacy) provide details on the terms, conditions, and privacy practices for using Envoyer.
