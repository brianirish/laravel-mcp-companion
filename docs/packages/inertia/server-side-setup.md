Source: https://inertiajs.com/docs/v3/installation/server-side-setup.md

# Server-Side Setup

The first step when installing Inertia is to configure your server-side framework. Inertia maintains official server-side adapters for [Laravel](https://laravel.com/) (Rust, Go, and PHP), and the community maintains [adapters](#other-frameworks) for Rails, Django, Phoenix, and many other frameworks.

Inertia is fine-tuned for Laravel, so the documentation examples on this website utilize Laravel Rust, Laravel Go, and Laravel PHP. For examples of using Inertia with other server-side frameworks, please refer to the framework-specific documentation maintained by the relevant adapter.

## Installation

**1. Install dependencies**

Inertia support is built into the framework via the `inertia` Cargo feature, which is enabled by default. New Laravel Rust applications created with `laravel new --rust` come pre-configured with Inertia, React, TypeScript, Tailwind, Vite Plus, `HandleInertiaRequests` in `src/http/middleware`, and `resources/views/app.html`, so no separate installation is required.

Inertia support is built into the framework in the `go.laravel.com/inertia` package. New Laravel Go applications created with `laravel new --go` come pre-configured with Inertia, React, TypeScript, Tailwind, Vite Plus, `inertia.Middleware` in `bootstrap/app.go`, and `resources/views/app.html`, so no separate installation is required.

Install the Inertia server-side adapter using the Composer package manager.

```bash theme={null}
composer require inertiajs/inertia-laravel
```

**2. Setup root template**

Next, create your `resources/views/app.html``resources/views/app.html``resources/views/app.blade.php` root template. This root template will be loaded on the first page visit to your application.

```html Laravel Rust icon="rust" resources/views/app.html theme={null}
<!DOCTYPE html>
<html lang="en">
    <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1">
        {{ vite_react_refresh() }}
        {{ vite("resources/js/app.tsx", "resources/js/pages/" ~ page.component ~ ".tsx") }}
        {{ inertia_head }}
    </head>
    <body>
        {{ inertia }}
    </body>
</html>
```

```html Laravel Go icon="golang" resources/views/app.html theme={null}
<!DOCTYPE html>
<html lang="en">
    <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1">
        {{viteReactRefresh}}
        {{vite "resources/js/app.tsx" (print "resources/js/pages/" .Component ".tsx")}}
        {{.Head}}
    </head>
    <body>
        {{.Body}}
    </body>
</html>
```

```blade Laravel PHP icon="php" resources/views/app.blade.php theme={null}
<html>
    <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1">
        @vite('resources/js/app.js')
        <x-inertia::head />
    </head>
    <body>
        <x-inertia::app />
    </body>
</html>
```

For React applications, `{{ vite_react_refresh() }}` enables Fast Refresh in development, and passing the current page component to `{{ vite(...) }}` [preloads the initial page](https://inertiajs.com/docs/v3/advanced/code-splitting.md#preloading-the-initial-page).

For React applications, `{{viteReactRefresh}}` enables Fast Refresh in development, and passing the current page component to `{{vite ...}}` [preloads the initial page](https://inertiajs.com/docs/v3/advanced/code-splitting.md#preloading-the-initial-page).

For React applications, it's recommended to include the `@viteReactRefresh` directive before the `@vite` directive to enable Fast Refresh in development, and you may pass the current page component to `@vite` to [preload the initial page](https://inertiajs.com/docs/v3/advanced/code-splitting.md#preloading-the-initial-page).

By default, Inertia renders a `<div>` element with an `id` of `app` as the mounting point for your JavaScript application. You may customize the `id` via `HandleInertiaRequests::configure`the `RootID` field of `inertia.Middleware`the `<x-inertia::app>` component.

```rust Laravel Rust icon="rust" theme={null}
use laravel::inertia;

impl inertia::Middleware for HandleInertiaRequests {
    fn configure(&self, config: inertia::Config) -> inertia::Config {
        config.root_id("custom-app-id")
    }
}
```

```go Laravel Go icon="golang" theme={null}
m.Web.Append(inertia.Middleware{
    RootID: "custom-app-id",
})
```

```blade Laravel PHP icon="php" theme={null}
<x-inertia::app id="custom-app-id" />
```

If you change the `id` of the root element, be sure to update it [client-side](https://inertiajs.com/docs/v3/installation/client-side-setup.md#defining-a-root-element) as well.

The `<x-inertia::head>` component also accepts [fallback content](https://inertiajs.com/docs/v3/the-basics/title-and-meta.md#ssr-fallback) via its slot for managing head elements when [SSR](https://inertiajs.com/docs/v3/advanced/server-side-rendering.md) is not active.

By default, Inertia assumes your root template is named `app` (`resources/views/app.html``resources/views/app.html``resources/views/app.blade.php`). You may change this by overriding `root_view` on `HandleInertiaRequests`via the `RootView` field of `inertia.Middleware`using `Inertia::setRootView()`.

```rust Laravel Rust icon="rust" theme={null}
use laravel::inertia::{self, RootPage};
use laravel::view::Html;

impl inertia::Middleware for HandleInertiaRequests {
    fn root_view(&self, page: &RootPage<'_>) -> laravel::Result<Html> {
        page.view("layouts.inertia").render()
    }
}
```

```go Laravel Go icon="golang" theme={null}
m.Web.Append(inertia.Middleware{
    RootView: "layouts.inertia",
})
```

```php Laravel PHP icon="php" theme={null}
Inertia::setRootView('layouts.inertia');
```

**3. Register middleware**

Next, set up the `HandleInertiaRequests` middleware. New applications already include `HandleInertiaRequests` in `src/http/middleware` implementing the `inertia::Middleware` trait:

```rust src/http/middleware/handle_inertia_requests.rs theme={null}
use laravel::inertia::{self, Props, props};
use laravel::prelude::*;

pub struct HandleInertiaRequests;

impl inertia::Middleware for HandleInertiaRequests {
    async fn share(&self, _request: &Request) -> laravel::Result<Props> {
        Ok(props! {
            name => laravel::config().app.name.clone(),
        })
    }

    fn error_page(&self) -> Option<&str> {
        Some("Error")
    }
}
```

In Laravel Go, you configure Inertia by appending `inertia.Middleware` directly to the `web` middleware group in `bootstrap/app.go` (after authentication middleware). New applications already include this middleware with a `share` function and an `ErrorPage` component configured.

Next, publish the `HandleInertiaRequests` middleware to your application with Artisan:

```sh theme={null}
php artisan inertia:middleware
```

Once the middleware is in place, append `HandleInertiaRequests` to the `web` middleware group in `src/app.rs`.Append `inertia.Middleware` to the `web` middleware group in `bootstrap/app.go`.Once the middleware is in place, append `HandleInertiaRequests` to the `web` middleware group in `bootstrap/app.php`.

```rust Laravel Rust icon="rust" src/app.rs theme={null}
use laravel::inertia;

use crate::http::middleware::HandleInertiaRequests;

.with_middleware(|middleware, _| {
    middleware.web(|web| {
        web.append(inertia::middleware(HandleInertiaRequests));
    });
})
```

```go Laravel Go icon="golang" bootstrap/app.go theme={null}
import (
    laravel "go.laravel.com"
    "go.laravel.com/config"
    "go.laravel.com/inertia"
    "go.laravel.com/web"
)

Middleware: func(m *laravel.Middleware, cfg *config.Config) {
    m.Web.Append(inertia.Middleware{
        Share: func(r *web.Request) (inertia.Props, error) {
            return inertia.Props{
                "name": config.From(r).App.Name,
            }, nil
        },
        ErrorPage: "Error",
    })
},
```

```php Laravel PHP icon="php" bootstrap/app.php theme={null}
use App\Http\Middleware\HandleInertiaRequests;

->withMiddleware(function (Middleware $middleware) {
    $middleware->web(append: [
        HandleInertiaRequests::class,
    ]);
})
```

This middleware provides a `version()` method for setting your [asset version](https://inertiajs.com/docs/v3/advanced/asset-versioning.md), as well as a `share()` method for defining [shared data](https://inertiajs.com/docs/v3/data-props/shared-data.md).a `Version` field for setting your [asset version](https://inertiajs.com/docs/v3/advanced/asset-versioning.md), as well as a `Share` field for defining [shared data](https://inertiajs.com/docs/v3/data-props/shared-data.md).a `version()` method for setting your [asset version](https://inertiajs.com/docs/v3/advanced/asset-versioning.md), as well as a `share()` method for defining [shared data](https://inertiajs.com/docs/v3/data-props/shared-data.md).

**4. Create your first response**

That's it, you're ready to start creating Inertia [pages](https://inertiajs.com/docs/v3/the-basics/pages.md) and rendering them via [responses](https://inertiajs.com/docs/v3/the-basics/responses.md).

```rust Laravel Rust icon="rust" theme={null}
use laravel::inertia::{self, Page, props};

use crate::models::Event;

pub async fn show(event: Event) -> Page {
    inertia::render("Event/Show", props! { event })
}
```

```go Laravel Go icon="golang" theme={null}
package events

import (
    "go.laravel.com/inertia"
    "go.laravel.com/model"
    "go.laravel.com/web"

    "app/models"
)

func Show(r *web.Request) *web.Response {
    event, err := model.FromRoute[models.Event](r, "event")
    if err != nil {
        return web.Fail(err)
    }

    return inertia.Render("Event/Show", inertia.Props{"event": event})
}
```

```php Laravel PHP icon="php" theme={null}
use Inertia\Inertia;

class EventsController extends Controller
{
    public function show(Event $event)
    {
        return Inertia::render('Event/Show', [
            'event' => $event->only(
                'id',
                'title',
                'start_date',
                'description',
            ),
        ]);
    }
}
```

## Blade Directives

In Laravel PHP, prior to v3, Inertia used `@inertiaHead` and `@inertia` Blade directives to render head and body content. These directives are still supported but do not offer SSR head [fallback content](https://inertiajs.com/docs/v3/the-basics/title-and-meta.md#ssr-fallback). The Blade components above are recommended for new Laravel PHP applications.

```blade resources/views/app.blade.php theme={null}
<html>
    <head>
        @vite('resources/js/app.js')
        @inertiaHead
    </head>
    <body>
        @inertia
    </body>
</html>
```

You may customize the root element `id` by passing a value to the directive: `@inertia('custom-app-id')`.

## Other Frameworks

Inertia works with any server-side framework that implements the [Inertia protocol](https://inertiajs.com/docs/v3/core-concepts/the-protocol.md). You may use one of the community adapters or build your own.

> [card] [Community Adapters](https://inertiajs.com/docs/v3/installation/community-adapters.md)
>
> Adapters for Rails, Django, Phoenix, Symfony, and more.

> [card] [Building an Adapter](https://inertiajs.com/docs/v3/advanced/building-an-adapter.md)
>
> Bring Inertia to a framework that doesn't have an adapter yet.
