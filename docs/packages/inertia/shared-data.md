Source: https://laravel.com/inertia/docs/3.x/shared-data.md

# Shared Data

Sometimes you need to access specific pieces of data on numerous pages within your application. For example, you may need to display the current user in the site header. Passing this data manually in each response across your entire application is cumbersome. Thankfully, there is a better option: shared data.

## Sharing Data

All of Inertia's server-side adapters provide a method to make shared data available for every request. This is typically done outside of your controllers. Shared data is automatically merged with the page props provided in your controller.

In Laravel applications, this is typically handled by the `HandleInertiaRequests` middleware / the `Share` function on `inertia.Middleware` / the `HandleInertiaRequests` middleware configured during [server-side setup](https://laravel.com/inertia/docs/server-side-setup#middleware).

**Laravel Rust**

```rust
use laravel::inertia::{self, Props, props};
use laravel::prelude::*;

use crate::models::User;

pub struct HandleInertiaRequests;

impl inertia::Middleware for HandleInertiaRequests {
    async fn share(&self, request: &Request) -> laravel::Result<Props> {
        let user: Option<User> = request.user().await?;
        let session = request.session()?.clone();

        Ok(props! {
            // Synchronously...
            appName => laravel::config().app.name.clone(),
            "auth.user" => user,

            // Lazily...
            cartCount => inertia::lazy(async move || {
                session.get::<Vec<String>>("cart").unwrap_or_default().len()
            }),
        })
    }
}
```

**Laravel Go**

```go
package bootstrap

import (
    "context"

    "go.laravel.com/config"
    "go.laravel.com/inertia"
    "go.laravel.com/web"

    "app/models"
)

func share(r *web.Request) (inertia.Props, error) {
    return inertia.Props{
        // Synchronously...
        "appName":   config.From(r).App.Name,
        "auth.user": models.CurrentUser(r),

        // Lazily...
        "cartCount": inertia.Lazy(func(context.Context) (int, error) {
            cart, _ := r.Session().Value[[]string]("cart")

            return len(cart), nil
        }),
    }, nil
}
```

**Laravel PHP**

```php
class HandleInertiaRequests extends Middleware
{
    public function share(Request $request)
    {
        return array_merge(parent::share($request), [
            // Synchronously...
            'appName' => config('app.name'),

            // Lazily...
            'auth.user' => fn () => $request->user()
                ? $request->user()->only('id', 'name', 'email')
                : null,
        ]);
    }
}
```

**Laravel Rust:**

Alternatively, you can manually share data using `inertia::share()`.

```rust Laravel Rust icon="rust"
use laravel::inertia::{self, Page};
use laravel::prelude::*;

pub async fn index(request: Request) -> laravel::Result<Page> {
    let session = request.session()?.clone();

    // Synchronously...
    inertia::share("appName", laravel::config().app.name.clone())?;

    // Lazily...
    inertia::share("cartCount", inertia::lazy(async move || {
        session.get::<Vec<String>>("cart").unwrap_or_default().len()
    }))?;

    Ok(inertia::render("Dashboard", ()))
}
```

**Laravel Go:**

Register your `share` function on `inertia.Middleware` in `bootstrap/app.go`:

```go Laravel Go icon="golang"
m.Web.Append(inertia.Middleware{
    Share:     share,
    ErrorPage: "Error",
})
```

**Laravel PHP:**

Alternatively, you can manually share data using `Inertia::share()`.

```php Laravel PHP icon="php"
use Inertia\Inertia;

// Synchronously...
Inertia::share('appName', config('app.name'));

// Lazily...
Inertia::share('user', fn (Request $request) => $request->user()
    ? $request->user()->only('id', 'name', 'email')
    : null
);
```

Shared data should be used sparingly as all shared data is included with every response.

Page props and shared data are merged together, so be sure to namespace your shared data appropriately to avoid collisions.

## Sharing Once Props

You may share data that is resolved only once and remembered by the client across subsequent navigations using [once props](https://laravel.com/inertia/docs/once-props).

**Laravel Rust**

```rust
use laravel::inertia::{self, Props, props};
use laravel::prelude::*;

use crate::models::Country;

impl inertia::Middleware for HandleInertiaRequests {
    async fn share(&self, _request: &Request) -> laravel::Result<Props> {
        Ok(props! {
            countries => inertia::once(async || Country::all().await),
        })
    }
}
```

**Laravel Go**

```go
package bootstrap

import (
    "go.laravel.com/inertia"
    "go.laravel.com/model"
    "go.laravel.com/web"

    "app/models"
)

func share(r *web.Request) (inertia.Props, error) {
    return inertia.Props{
        "countries": inertia.Once(model.Query[models.Country]().Get),
    }, nil
}
```

**Laravel PHP**

```php
class HandleInertiaRequests extends Middleware
{
    public function share(Request $request)
    {
        return array_merge(parent::share($request), [
            'countries' => Inertia::once(fn () => Country::all()),
        ]);
    }
}
```

**Laravel PHP:**

Alternatively, you may define a dedicated `shareOnce()` method in the middleware. The middleware will evaluate both `share()` and `shareOnce()`, merging the results.

```php Laravel PHP icon="php"
class HandleInertiaRequests extends Middleware
{
    public function shareOnce(Request $request): array
    {
        return array_merge(parent::shareOnce($request), [
            'countries' => fn () => Country::all(),
        ]);
    }
}
```

**Laravel Rust:**

You may also share once props manually by passing `inertia::once()` to `inertia::share()`.

```rust Laravel Rust icon="rust"
inertia::share("countries", inertia::once(async || Country::all().await))?;
```

**Laravel PHP:**

You may also share once props manually using `Inertia::shareOnce()`.

```php Laravel PHP icon="php"
Inertia::shareOnce('countries', fn () => Country::all());
```

## Accessing Shared Data

Once you have shared the data server-side, you will be able to access it within any of your pages or components. Here's an example of how to access shared data in a layout component.

**Vue**

```vue
<script setup>
import { computed } from "vue";
import { usePage } from "@inertiajs/vue3";

const page = usePage();

const user = computed(() => page.props.auth.user);
</script>

<template>
  <main>
    <header>You are logged in as: {{ user.name }}</header>
    <article>
      <slot />
    </article>
  </main>
</template>
```

**React**

```jsx
import { usePage } from "@inertiajs/react";

export default function Layout({ children }) {
  const { auth } = usePage().props;

  return (
    <main>
      <header>You are logged in as: {auth.user.name}</header>
      <article>{children}</article>
    </main>
  );
}
```

**Svelte**

```svelte
<script>
    import { page } from '@inertiajs/svelte'
</script>

<main>
    <header>
        You are logged in as: {page.props.auth.user.name}
    </header>
    <article>
        <slot />
    </article>
</main>
```

## TypeScript

You may configure the shared props type globally using [TypeScript's declaration merging](https://laravel.com/inertia/docs/typescript#shared-page-props).

## Flash Data

For one-time notifications like toast messages or success alerts, you may use [flash data](https://laravel.com/inertia/docs/flash-data). Unlike shared data, flash data is not persisted in the browser's history state, so it won't reappear when navigating through history.
