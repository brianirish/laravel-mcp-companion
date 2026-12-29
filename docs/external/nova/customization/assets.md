Source: https://nova.laravel.com/docs/v5/customization/assets.md

---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://nova.laravel.com/docs/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://nova.laravel.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Assets

> Learn how to extend or add additional functionality to Nova.

## Overview

Assets allow you to extend or add additional functionality to Nova without the overhead of cards or resource tools. For example, you may wish to override a custom error component to match your branding or intercept Inertia interactions and provide additional data to routes.

## Defining Assets

Assets may be generated using the `nova:asset` Artisan command. By default, all new assets will be placed in the `nova-components` directory of your application. When generating an asset using the `nova:asset` command, the asset name you pass to the command should follow the Composer `vendor/package` format:

```shell theme={null}
php artisan nova:asset acme/analytics
```

When generating an asset, Nova will prompt you to install the assets NPM dependencies, compile its dependencies, and update your application's `composer.json` file. All custom assets are registered with your application as a Composer ["path" repository](https://getcomposer.org/doc/05-repositories#path).

Nova assets include all of the scaffolding necessary to build your asset. Each asset even contains its own `composer.json` file and is ready to be shared with the world on GitHub or the source control provider of your choice.

## Registering Assets

Nova assets are automatically loaded through the use of Laravel's auto-loader, so no additional registration is required.

## Compiling Assets

Nova compiles your asset using either [Vite](https://vite.dev) or [Laravel Mix](https://laravel-mix.com). When generating an asset, Nova asks which one to use, defaulting to Vite. You may also choose using the `--vite` or `--mix` option. When the command runs without interaction, such as in CI, Vite is used:

```shell theme={null}
php artisan nova:asset acme/analytics --vite

php artisan nova:asset acme/analytics --mix
```

An asset compiled with Vite contains a `vite.config.mjs` file, while an asset compiled with Laravel Mix contains a `webpack.mix.js` file. With Vite, the asset's stylesheet is imported from its JavaScript entry instead of being compiled separately. You may build your asset using the following NPM commands:

```shell Vite theme={null}
# Start the Vite development server...
npm run dev

# Compile and minify your assets...
npm run build
```

```shell Laravel Mix theme={null}
# Compile your assets for local development...
npm run dev

# Compile and minify your assets...
npm run prod

# Auto-compile your assets when they are changed...
npm run watch
```

While the Vite development server is running, Nova loads your asset from it. Style changes are applied without reloading the page, while other changes reload it unless [Vue DevTools](https://nova.laravel.com/docs/v5/customization/frontend.md#vue-devtools) is enabled. Before deploying your application, stop the development server and run `npm run build`.

### Migrating From Laravel Mix to Vite

Components compiled with Laravel Mix continue to work. If you would like to migrate an existing tool, resource tool, card, field, filter, or asset to Vite, install [Nova Devtool](https://github.com/laravel/nova-devtool) 1.12 or later in the component and run its `migrate-to-vite` command from the component's directory:

```shell theme={null}
composer require --dev "laravel/nova-devtool:^1.12"

php vendor/bin/testbench nova:devtool migrate-to-vite
```

> [!NOTE]
>
> The `Nova::vite` method requires Nova 5.13 or later. If you distribute your component as a package, you should update its `laravel/nova` version constraint to `^5.13`.

## Caching Assets

By default, Nova reads the manifest of each component registered with `Nova::vite` or `Nova::mix` on every request. When deploying your application to production, you may cache the registered assets using the `nova:cache` Artisan command:

```shell theme={null}
php artisan nova:cache
```

You should run this command during each deployment. To clear the cache, you may use the `nova:clear` command:

```shell theme={null}
php artisan nova:clear
```

Laravel's `optimize` and `optimize:clear` Artisan commands also run these commands for you.
