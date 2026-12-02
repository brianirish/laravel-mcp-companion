Source: https://inertiajs.com/docs/v3/the-basics/routing.md

# Routing

## Defining Routes

When using Inertia, all of your application's routes are defined server-side. This means that you don't need Vue Router or React Router. Instead, you can simply define Laravel routes and return [Inertia responses](https://inertiajs.com/docs/v3/the-basics/responses.md) from those routes.

## Shorthand Routes

If you have a [page](https://inertiajs.com/docs/v3/the-basics/pages.md) that doesn't need a corresponding controller method or handler, like an "FAQ" or "about" page, you can route directly to a component via `Route::inertia()``route.inertia()`.

```php Laravel PHP icon="php" theme={null}
Route::inertia('/about', 'About');
```

```rust Laravel Rust icon="rust" theme={null}
use laravel::prelude::*;

pub fn routes(route: &mut Router) {
    route.inertia("/about", "About");
}
```

## Generating URLs

Some server-side frameworks allow you to generate URLs from named routes or handlers. However, you will not have access to those helpers client-side. Here are a couple ways to still generate route URLs with Inertia.

The first option is to generate URLs server-side and include them as props. Notice in this example how we're passing the `edit_url` and `create_url` to the `Users/Index` component.

```php Laravel PHP icon="php" theme={null}
class UsersController extends Controller
{
    public function index()
    {
        return Inertia::render('Users/Index', [
            'users' => User::all()->map(fn ($user) => [
                'id' => $user->id,
                'name' => $user->name,
                'email' => $user->email,
                'edit_url' => route('users.edit', $user),
            ]),
            'create_url' => route('users.create'),
        ]);
    }
}
```

```rust Laravel Rust icon="rust" theme={null}
use laravel::inertia::{self, Page, props};
use laravel::prelude::*;
use serde_json::json;

use crate::models::User;

pub async fn index() -> laravel::Result<Page> {
    let users = User::all()
        .await?
        .into_iter()
        .map(|user| {
            Ok(json!({
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "edit_url": route!(edit, &user)?,
            }))
        })
        .collect::<laravel::Result<Vec<_>>>()?;

    Ok(inertia::render("Users/Index", props! {
        users,
        create_url => route!(create)?,
    }))
}
```

When using Laravel PHP, you also have several options to make your server-side routes available to your client-side code:

### Wayfinder

When using [Wayfinder](https://github.com/laravel/wayfinder), you can pass the generated TypeScript method directly to the [Link component](https://inertiajs.com/docs/v3/the-basics/links.md#wayfinder), [form helpers](https://inertiajs.com/docs/v3/the-basics/forms.md#wayfinder), or [router methods](https://inertiajs.com/docs/v3/the-basics/manual-visits.md#wayfinder) and Inertia understands how to handle it. In fact, if you are developing an application using one of Laravel's [starter kits](https://laravel.com/docs/starter-kits), Wayfinder is already configured for you.

### Ziggy

The [Ziggy](https://github.com/tighten/ziggy) library can make your named, server-side routes available to you via a global `route()` function. If you're using the Vue plugin included with Ziggy, you may use the `route()` function directly in your templates.

```vue theme={null}
<Link :href="route('users.create')">Create User</Link>
```

When [server-side rendering](https://inertiajs.com/docs/v3/advanced/server-side-rendering.md) is enabled, you may pass an options object to the Ziggy plugin in your `ssr.js` file. This should include the route definitions and current location.

```js theme={null}
.use(ZiggyVue, {
    ...page.props.ziggy,
    location: new URL(page.props.ziggy.location),
});
```

## Customizing the Page URL

The [page object](https://inertiajs.com/docs/v3/core-concepts/the-protocol.md#the-page-object) includes a `url` that represents the current page's URL. By default, Inertia resolves this as a relative URL from the incoming request.

If you need to customize how the URL is resolved, you may provide a custom URL resolver in your `HandleInertiaRequests` middleware.

```php Laravel PHP icon="php" theme={null}
class HandleInertiaRequests extends Middleware
{
    public function urlResolver()
    {
        return function (Request $request) {
            // Return the URL for the request...
        };
    }
}
```

```rust Laravel Rust icon="rust" theme={null}
use laravel::inertia;

impl inertia::Middleware for HandleInertiaRequests {
    fn configure(&self, config: inertia::Config) -> inertia::Config {
        config.resolve_url_using(|request| {
            // Return the URL for the request...
            request.url().to_owned()
        })
    }
}
```

You may also define the resolver using the `Inertia::resolveUrlUsing()` method.

```php theme={null}
Inertia::resolveUrlUsing(function (Request $request) {
    // Return the URL for the request...
});
```
