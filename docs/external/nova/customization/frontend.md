Source: https://nova.laravel.com/docs/v5/customization/frontend.md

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

# CSS / JavaScript

> Learn how to customize the CSS and JavaScript of your Nova application.

When building custom Nova tools, resource tools, cards, and fields, you may use a variety of helpers that are globally available to your JavaScript components.

### Nova Requests

You may use the `Nova.request()` method to make XHR requests to backend routes provided by your application or custom tools, cards, and fields. The `Nova.request()` method is powered by [Axios](https://github.com/axios/axios) and offers the same API. However, the `Nova.request()` method configures its own instance of Axios that has pre-configured interceptors to properly handle and redirect on `401`, `403`, and `500` level HTTP server responses:

```js theme={null}
Nova.request().get('/nova-vendor/stripe-inspector/endpoint').then(response => {
    // ...
})
```

### Manual Navigation

The global `Nova` JavaScript object offers a `visit` method that may be invoked to navigate to other URLs within your Nova dashboard:

```js theme={null}
// Navigate to User's detail page...
Nova.visit(`/resources/users/${userId}`)

// Navigate to remote URL...
Nova.visit({ url: 'https://nova.laravel.com', remote: true })
```

The `visit` method accepts an array of navigation options as its second argument. As the `visit` method uses Inertia's own `visit` method behind the scenes, all of [Inertia's `visit` options](https://legacy.inertiajs.com/manual-visits) are supported by Nova's `visit` method:

```js theme={null}
Nova.visit(`/resources/users/${userId}`, {
  onFinish: () => Nova.success(`User ${userId} detail page.`)
})
```

### Event Bus

The global `Nova` JavaScript object may be used as an event bus by your custom components. The bus provides the following methods, which correspond to and have the same behavior as the event methods provided by [tiny-emitter](https://www.npmjs.com/package/tiny-emitter):

```js theme={null}
Nova.$on(event, callback)
Nova.$once(event, callback)
Nova.$off(event, callback)
Nova.$emit(event, [...args])
```

### Notifications

You may display toast notification to users of your custom frontend components by calling the `success`, `error`, `info`, or `warning` methods on the global `Nova` object:

```js theme={null}
Nova.success('It worked!')
Nova.error('It failed!')
```

### Shortcuts

Nova provides two convenience methods for managing keyboard shortcuts, powered by [Mousetrap](https://craig.is/killing/mice). You may use these methods within your custom components to register and unregister shortcuts:

```js theme={null}
// Add a single keyboard shortcut...
Nova.addShortcut('ctrl+k', event => {
    // Callback...
})

// Add multiple keyboard shortcuts...
Nova.addShortcut(['ctrl+k', 'command+k'], event => {
    // Callback...
})

// Add a sequence shortcut...
Nova.addShortcut('* a', event => {
    // Callback...
})

// Remove a shortcut...
Nova.disableShortcut('ctrl+k')

// Remove multiple shortcuts...
Nova.disableShortcut(['ctrl+k', 'command+k'])
```

### Global Variables

The global `Nova` JavaScript object's `config` method allows you to get the current Nova `base` path and `userId` configuration values:

```js theme={null}
const userId = Nova.config('userId');
const basePath = Nova.config('base');
```

However, you are free to add additional values to this object using the `Nova::provideToScript` method. You may call this method within a `Nova::serving` listener, which should typically be registered in the `boot` method of your application or custom component's service provider:

```php app/Providers/NovaServiceProvider.php {16-18} theme={null}
use Laravel\Nova\Nova;
use Laravel\Nova\Events\ServingNova;

// ...

/**
 * Bootstrap any application services.
 *
 * @return void
 */
public function boot()
{
    parent::boot();

    Nova::serving(function (ServingNova $event) {
        Nova::provideToScript([
            'mail_driver' => config('mail.default'),
        ]);
    });
}
```

Once the variable has been provided to Nova via the `provideToScript` method, you may access it using the global `Nova` JavaScript object's `config` method:

```js theme={null}
const driver = Nova.config('mail_driver');
```

### Localizations

Localization strings can be passed to the frontend via your `NovaServiceProvider`. To learn more, please consult the [full custom localization documentation](https://nova.laravel.com/docs/v5/customization/localization.md#frontend).

### Using Nova Mixins

Custom Nova tools, resource tools, cards, and other custom packages that are being developed within a `nova-components` directory of a Laravel application can utilize `laravel-nova` mixins using [Nova Devtool](https://github.com/laravel/nova-devtool) 1.12 or later. Nova Devtool provides a Vite plugin and a Laravel Mix extension, each installed from your component's `vendor` directory as the `laravel-nova-devtool` package, along with the bundler and its dependencies:

```shell Vite theme={null}
npm install --save-dev "laravel-nova-devtool@file:vendor/laravel/nova-devtool/vite"
```

```shell Laravel Mix theme={null}
npm install --save-dev "laravel-nova-devtool@file:vendor/laravel/nova-devtool/mix"
```

Components generated by Nova already include the package and configuration for the bundler they use. Otherwise, add the plugin to your package's `vite.config.mjs` file, or the extension to its `webpack.mix.js` file:

```js vite.config.mjs {3,8-10} theme={null}
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import nova from 'laravel-nova-devtool'

export default defineConfig({
  plugins: [
    vue(),
    nova({
      input: 'resources/js/card.js',
    }),
  ],
})
```

```js webpack.mix.js {2,9} theme={null}
let mix = require('laravel-mix')
mix.extend('nova', new require('laravel-nova-devtool'))

mix
  .setPublicPath('dist')
  .js('resources/js/card.js', 'js')
  .vue({ version: 3 })
  .css('resources/css/card.css', 'css')
  .nova('acme/analytics')
```

> [!NOTE]
>
> Existing components compiled with Laravel Mix that install `laravel-nova-devtool` from `vendor/laravel/nova-devtool` do not need to change: this package still includes the Laravel Mix extension and installs Laravel Mix. Please refer to the [Nova Devtool documentation](https://github.com/laravel/nova-devtool) for more information.

> [!NOTE]
>
> Laravel Nova's assets are built using **lockfile** version `3` and require NPM 9+.

### Vue DevTools

The following feature require the `laravel/nova-devtool` Composer package to be installed:

```shell theme={null}
composer require --dev "laravel/nova-devtool:^1.12"
```

By default, Nova's JavaScript is compiled for production. As such, you will not be able to access the Vue DevTools out of the box without compiling Nova's JavaScript for development. To accomplish this, you may issue the following terminal commands from the root of your Nova project:

```shell Application theme={null}
php artisan nova:enable-vue-devtool
```

```shell Package theme={null}
php vendor/bin/testbench nova:enable-vue-devtool
```
