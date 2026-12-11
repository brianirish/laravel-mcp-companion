Source: https://herd.laravel.com/docs/windows/advanced-usage/shortcuts.md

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

# Shortcuts

# Shortcuts

Herd comes with global shortcuts that integrate with your system and make accessing your current project easier than ever.

You can set up these global shortcuts in the settings.


Herd supports the following shortcuts:

* Open `php artisan tinker` or [Tinkerwell](https://tinkerwell.app) for the active project
* Open the path of the active project in your terminal
* Open the [Applications window](https://herd.laravel.com/docs/windows/sites/managing-sites.md)
* Open [Insights](https://herd.laravel.com/docs/windows/debugging/insights.md)
* Toggle runtime context
* Clear Insights
* Open Mails
* Open Log Viewer
* Create a new application

Every time you serve a site by opening the site in your browser, this site becomes the active project and Herd remembers this URL.
