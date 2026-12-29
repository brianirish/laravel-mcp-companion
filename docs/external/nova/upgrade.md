Source: https://nova.laravel.com/docs/v5/upgrade.md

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

# Upgrade Guide

> Learn how to upgrade your Laravel Nova installation to the latest version.

## Upgrading to 5.13 From 5.12

### Updated Requirements

Nova 5.13 requires PHP 8.2+ and Laravel 12.x or 13.x. If your application uses PHP 8.1, Laravel 10.x, or Laravel 11.x, you should continue using Nova 5.12.

The following dependencies have also changed:

* Update to `nesbot/carbon` v3
* Update to `laravel/fortify` v1.37+
* Removed `spatie/once`
* Removed `symfony/polyfill-php82`

If your application uses `spatie/once` directly, you should add it to your own `composer.json` file.

### Updating Nova

To upgrade, update Nova and publish its latest assets:

```shell theme={null}
composer update laravel/nova --with-all-dependencies

php artisan nova:publish
php artisan view:clear
```

If your application caches its routes, you should also run the `route:cache` Artisan command again.

Your published translation files are not overwritten. New strings are displayed in English until you add them to your translations.

### High Impact Changes

#### Fortify Features

Nova now only uses the features and options passed to `Nova::fortify()->features()` when registering its **User Security** page and routes. Previously, some of these were read from your application's `config/fortify.php` configuration file. If you do not call the `features` method, your application's Fortify configuration is still used.

If your application's `App\Providers\NovaServiceProvider` class calls the `features` method, you should review the following:

* Features that are only enabled in `config/fortify.php` must be added to Nova's features.
* The two-factor authentication and passkey routes require password confirmation when the `confirmPassword` option is enabled in Nova's features, even if it is not enabled in `config/fortify.php`.
* Nova's options no longer affect your application's own Fortify routes.

#### Relationship Authorization and Scopes

Searching a relationship field and retrieving its current value now follow the same rules as the related resource's index:

* Searching a resource returns a `403` response if the user is not authorized to `viewAny` the resource.
* A field's current value is retrieved using the related resource's global scopes, so a record hidden by a scope is no longer returned. Soft deleted records are still returned.
* A filterable `BelongsTo` field no longer adds its filter if the user is not authorized to `viewAny` the related resource.

If a relationship field no longer displays its value after upgrading, you should review the related model's global scopes and the `viewAny` method of its policy.

#### Pivot Field Authorization

Nova now checks your policies before returning or saving the pivot fields of the attach and edit attached forms, using the same methods that determine whether their buttons are displayed. For example, for a user's roles:

* Attaching a role uses the `attachAnyRole` method of the user's policy.
* Editing an attached role uses the `attachRole` method of the user's policy.

If the user's policy does not define these methods, the `attachAnyUser` and `attachUser` methods of the role's policy are used. A user who is not authorized receives a `403` response. Policies that do not define any of these methods continue to allow these requests.

#### Dependent Field Authorization

Updating the dependent fields of a create, replicate, or update form now requires the same authorization as viewing the form. Previously, a user who was not authorized to create or update a resource could still send these requests to Nova's API. These requests now receive a `403` response.

#### Card and Resource Tool Routes

The routes of newly generated cards and resource tools now use the `nova:api` middleware, so they may only be called by users who are authorized to view Nova. Previously, they were generated with the `nova` middleware, which does not authenticate the user.

Your existing components are not updated automatically. If you have generated a card or resource tool that defines routes in its `routes/api.php` file, you should update the middleware in its service provider, unless its routes already perform their own authentication and authorization:

```diff theme={null}
- Route::middleware(['nova'])
+ Route::middleware(['nova:api'])
      ->prefix('nova-vendor/stripe-inspector')
      ->group(__DIR__.'/../routes/api.php');
```

Newly generated tools also use `nova:api`, in place of the `nova` and `nova.auth` middleware. The routes of existing tools already require authentication, but you should make the same change if you would like them to follow all of Nova's API middleware, such as [requiring two-factor authentication](https://nova.laravel.com/docs/v5/customization/authentication.md#requiring-two-factor-authentication). You should keep the tool's own `Authorize` middleware.

### Medium Impact Changes

#### Component Generators

The `nova:tool`, `nova:resource-tool`, `nova:card`, `nova:field`, `nova:custom-filter`, and `nova:asset` commands now ask whether to compile the component using Vite or Laravel Mix. When they run with the `--no-interaction` option, Vite is used. If your scripts rely on Laravel Mix, you should pass the `--mix` option.

Existing components compiled with Laravel Mix continue to work without changes. If you would like to migrate them, please refer to the [Vite migration documentation](https://nova.laravel.com/docs/v5/customization/assets.md#migrating-from-laravel-mix-to-vite).

#### Nova Devtool

Components that use `laravel/nova-devtool` should be updated to version `^1.12`, which supports both Vite and Laravel Mix and requires Node.js 22.12+:

```shell theme={null}
composer require --dev "laravel/nova-devtool:^1.12"
```

Components compiled with Laravel Mix do not need any other changes. However, the `laravel-nova-devtool` NPM package no longer installs `prettier-plugin-tailwindcss`. If your component's Prettier configuration uses this plugin, you should add it to the component's own `package.json` file.

#### JSON Code Fields

`Code` fields using the `json` method now treat an empty value as `null` instead of the text `null`. Submitting an empty editor stores `null`, so the column must be nullable if the field is optional.

### Low Impact Changes

#### Dependent Fields

Fields that depend on the same value are now synced using a single request. Custom fields using the `DependentFormField` mixin only need to be updated if they rely on its internals:

* The `dependentFieldDebouncer` and `canceller` data properties have been removed.
* Synced fields are now handled by the `applySyncedField(field)` method. You should override this method instead of `syncField` to customize how a response is handled.

#### Search Columns

Searches using `Column::exact()` now match the exact search term. In addition, search columns now use Laravel's `whereLike` method. If you extend the `Laravel\Nova\Query\Search\Column` class and override `resolveWhereOperatorFrom`, you should override `__invoke` instead.

#### Empty Filters

Filters without a value or default are no longer included in the `filters` query string parameter. Code that decodes this parameter should not expect every filter to be present.

#### Action Events

Older action events are now pruned after the response is sent, so a resource may briefly have more than 25 action events.

## Upgrading to 5.0 From 4.x

The remainder of this guide describes how to upgrade from Nova 4.x to Nova 5.0. If you are upgrading directly to the latest version of Nova, you should also review the 5.13 changes above, including its updated requirements.

## Dependency Upgrades

Nova's upstream dependencies have been upgraded. You will find a complete list of our dependency upgrades below:

#### Server

* PHP 8.1+
* Laravel Framework 10.34+ and 11.0+
* Inertia Laravel 1.3+ and 2.0+
* Replaced `laravel/ui` with `laravel/fortify` v1.21+
* Removed `doctrine/dbal`

#### Client

* Update to `@inertiajs/vue3` v2
* Update to Heroicons v2
* Update to `trix` v2
* Remove deprecated `form-backend-validation`
* Remove deprecated `places.js`

### Updating Composer Dependencies

You should update your `laravel/nova` dependency to `^5.0` in your application's `composer.json` file:

```diff composer.json theme={null}
    "require": {
-       "laravel/nova": "^4.0",
+       "laravel/nova": "^5.0",
    }
```

Next, install your updated Composer dependencies:

```shell theme={null}
composer update mirrors

composer update
```

### Updating Assets and Translations

Next, you should update your application's Nova assets and translation files. To get started, you may run the following commands to update your assets and translations.

**You may wish to store a copy of your current translation file before running this command so you can easily port any custom translations back into the new file after running these commands.**:

```shell theme={null}
php artisan vendor:publish --tag=nova-assets --force
php artisan vendor:publish --tag=nova-lang --force
```

### Updating Third-Party Nova Packages ​

If your application relies on Nova tools or packages developed by third-parties, it is possible that these packages are not yet compatible with Nova 5.0 and will require an update from their maintainers.

## Upgrading Authentication Features

Next, you will need to update your Nova configuration file. Ensure that the `api_middleware` configuration option within your application's `nova` configuration file appears as follows:

```php config/nova.php {8} theme={null}
return [

    // ...

    'api_middleware' => [
        'nova',
        \Laravel\Nova\Http\Middleware\Authenticate::class,
        // \Laravel\Nova\Http\Middleware\EnsureEmailIsVerified::class,
        \Laravel\Nova\Http\Middleware\Authorize::class,
    ],

];
```

Next, update the `register` method in your application's `App\Providers\NovaServiceProvider` class to call the parent's `register` method. The `parent::register()` method should be invoked before any other code in the method:

```php app/Nova/NovaServiceProvider.php {6} theme={null}
/**
 * Register any application services.
 */
public function register(): void 
{
    parent::register();

    //
}
```

## Updating Nova Components (Custom Tool, Cards, Fields, Filters)

### Inertia 2 Compatibility

In Nova 5, Nova's frontend JavaScript now utilizes Inertia.js 2.x, which will affect any projects that directly import from `@inertiajs/inertia` or `@inertiajs/inertia-vue3`. You should inspect your custom components and packages to ensure all references have been updated as suggested in [Inertia's upgrade guide](https://inertiajs.com/upgrade-guide).

```diff theme={null}
<script>
-import { usePage } from '@inertiajs/inertia-vue3'
-import { Inertia } from '@inertiajs/inertia'
+import { router as Inertia, usePage } from '@inertiajs/vue3'

// ...

</script>
```

### Replacing `form-backend-validation`

The `form-backend-validation` repository has been archived and should no longer be used by third-party packages or components. Instead, you may simply import `Errors` from `laravel-nova`:

```diff theme={null}
<script>
-import { Errors } from 'form-backend-validation'
+import { Errors } from 'laravel-nova'

// ...

</script>
```

Then, you may remove `form-backend-validation` from your component's `package.json`:

```shell theme={null}
npm remove form-backend-validation
```

## Medium Impact Changes

### Form Abandonment (Using Browser Navigation)

With the introduction of Inertia.js 2.x, we are no longer able to provide form abandonment warnings when using the browser's back button.

### Algolia Place Field Removed

Algolia [retired their "Places" API](https://www.algolia.com/blog/product/sunsetting-our-places-feature/) on May 31, 2022; therefore, the `Place` field was deprecated on Nova 4 and is now removed in Nova 5.

## Low Impact Changes

### Update Published Stubs

Due to various changes in Nova 5.x, you should re-publish the Nova "stubs" if you have previously published them. You can accomplish this by executing the `nova:stubs` Artisan command with the `--force` option:

```shell theme={null}
php artisan nova:stubs --force
```
