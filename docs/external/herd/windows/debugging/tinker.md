Source: https://herd.laravel.com/docs/windows/debugging/tinker.md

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

# Tinker

# Launching Tinker

Laravel Tinker is a REPL for Laravel, and it allows you to interact with your application via the command line. While you usually start it via the terminal by running `php artisan tinker` or `herd tinker`, Herd provides a convenient Tinker button in the Applications window as well as a global shortcut that instantly opens the active project automatically.

> [!NOTE]
>
> Herd integrates natively with [Tinkerwell](https://tinkerwell.app) and gives you a fantastic tinker experience with multi-line code editing, autocompletion, and SSH access to your applications.

## Open Tinker from the Applications window

Select a Laravel application in the [Applications window](https://herd.laravel.com/docs/windows/sites/managing-sites.md) and click "Tinker" in the inspector to start a new tinker or Tinkerwell session directly in your site.


## Open Tinker with a global shortcut

Herd allows you to define global system shortcuts and Tinker is part of this configuration. By pressing the global tinker shortcut, Herd starts a tinker session for the last site that you visited via your browser.


# Tinkerwell Integration

[Tinkerwell](https://tinkerwell.app) users benefit from the deep integration between both tools, so if you are running `herd tinker`, click the Tinker button in the Applications window or press the global shortcut and Herd detects Tinkerwell on your machine, Tinkerwell opens a new tab with the most recent Herd project automatically.

This allows you to quickly iterate on complex Eloquent queries or debug some code. It also provides autocompletion and a familiar multi-line code editor experience that goes beyond a simple REPL.

[](https://tinkerwell.app)

Tinkerwell ships with support for all of Herds PHP versions and automatically loads the correct configuration files.

# Tinker in Herd Studio

[Herd Pro](https://herd.laravel.com/checkout) users can also run PHP code in the Tinker tab of [Herd Studio](https://herd.laravel.com/docs/windows/herd-studio/overview.md). The Tinker tab runs your snippets in the context of the site and supports autocompletion, right next to a live preview of your application.
