Source: https://inertiajs.com/docs/v3/data-props/once-props.md

# Once Props

Some data rarely changes, is expensive to compute, or is simply large. Rather than including this data in every response, you may use once props. These props are remembered by the client and reused on subsequent pages that include the same prop. This makes them ideal for [shared data](https://inertiajs.com/docs/v3/data-props/shared-data.md).

## Creating Once Props

To create a once prop, use `Inertia::once()``inertia::once()` when returning your response. This receives a callback that returns the prop data.

```php Laravel PHP icon="php" theme={null}
return Inertia::render('Billing', [
    'plans' => Inertia::once(fn () => Plan::all()),
]);
```

```rust Laravel Rust icon="rust" theme={null}
use laravel::inertia::{self, Page, props};

use crate::models::Plan;

pub async fn index() -> Page {
    inertia::render("Billing", props! {
        plans => inertia::once(async || Plan::all().await),
    })
}
```

After the client has received this prop, subsequent requests will skip resolving the callback and exclude the prop from the response. The client only remembers once props while navigating between pages that include them.

Navigating to a page without the once prop will forget the remembered value, and it will be resolved again on the next page that has it. In practice, this is rarely an issue since once props are typically used as shared data or within a specific section of your application.

## Forcing a Refresh

You may force a once prop to be refreshed using the `fresh()` method.

```php Laravel PHP icon="php" theme={null}
return Inertia::render('Billing', [
    'plans' => Inertia::once(fn () => Plan::all())->fresh(),
]);
```

```rust Laravel Rust icon="rust" theme={null}
inertia::render("Billing", props! {
    plans => inertia::once(async || Plan::all().await).fresh(),
})
```

You may also refresh a once prop conditionally by passing a boolean to `fresh()`using `fresh_if()`.

```php Laravel PHP icon="php" theme={null}
return Inertia::render('Billing', [
    'plans' => Inertia::once(fn () => Plan::all())->fresh($condition),
]);
```

```rust Laravel Rust icon="rust" theme={null}
inertia::render("Billing", props! {
    plans => inertia::once(async || Plan::all().await).fresh_if(condition),
})
```

## Refreshing from the Client

You may refresh a once prop from the client-side using a [partial reload](https://inertiajs.com/docs/v3/data-props/partial-reloads.md). The server will always resolve a once prop when explicitly requested.

```js Vue icon="vuejs" theme={null}
import { router } from "@inertiajs/vue3";

router.reload({ only: ["plans"] });
```

```js React icon="react" theme={null}
import { router } from "@inertiajs/react";

router.reload({ only: ["plans"] });
```

```js Svelte icon="s" theme={null}
import { router } from "@inertiajs/svelte";

router.reload({ only: ["plans"] });
```

## Expiration

You may set an expiration time using the `until()` method, which accepts a `DateTimeInterface`, `DateInterval`, or an integer (seconds)a time span (such as `1.day()`) or a `std::time::Duration`. The prop will be refreshed on a subsequent visit after the expiration time has passed.

```php Laravel PHP icon="php" theme={null}
return Inertia::render('Dashboard', [
    'rates' => Inertia::once(fn () => ExchangeRate::all())->until(now()->addDay()),
]);
```

```rust Laravel Rust icon="rust" theme={null}
use laravel::inertia::{self, Page, props};
use laravel::prelude::*;

use crate::models::ExchangeRate;

pub async fn index() -> Page {
    inertia::render("Dashboard", props! {
        rates => inertia::once(async || ExchangeRate::all().await).until(1.day()),
    })
}
```

## Custom Keys

You may assign a custom key to the prop using `as()``once_as()`. This is useful when you want to share data across multiple pages while using different prop names.

```php Laravel PHP icon="php" theme={null}
// Team member list...
return Inertia::render('Team/Index', [
    'memberRoles' => Inertia::once(fn () => Role::all())->as('roles'),
]);

// Invite form...
return Inertia::render('Team/Invite', [
    'availableRoles' => Inertia::once(fn () => Role::all())->as('roles'),
]);
```

```rust Laravel Rust icon="rust" theme={null}
// Team member list...
inertia::render("Team/Index", props! {
    memberRoles => inertia::once(async || Role::all().await).once_as("roles"),
})

// Invite form...
inertia::render("Team/Invite", props! {
    availableRoles => inertia::once(async || Role::all().await).once_as("roles"),
})
```

Both pages share the same underlying data because they use the same custom key, so the prop is only resolved for whichever page you visit first.

## Sharing Once Props

You may share once props globally using `Inertia::share()``HandleInertiaRequests::share` or `inertia::share()`.

```php Laravel PHP icon="php" theme={null}
Inertia::share('countries', Inertia::once(fn () => Country::all()));
```

```rust Laravel Rust icon="rust" theme={null}
inertia::share("countries", inertia::once(async || Country::all().await))?;
```

You may also use the `shareOnce()` convenience method (which supports chaining `as()`, `fresh()`, and `until()`), or define a dedicated `shareOnce()` method in your middleware:

```php Laravel PHP icon="php" theme={null}
Inertia::shareOnce('countries', fn () => Country::all())->until(now()->addDay());
```

```php Laravel PHP icon="php" theme={null}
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

## Conditional Once Props

Some shared data is mostly stable but changes at specific moments, like the authenticated user. You may return a once prop while a user is authenticated, and `null` otherwise. Sign in and sign out usually end with a redirect to a page that does not explicitly request the `auth` prop, so a remembered once value would go stale.

Returning `null` on signed-out requests overwrites the remembered user on every response, while returning a once prop when authenticated lets the client remember the user across visits.

```php Laravel PHP icon="php" theme={null}
class HandleInertiaRequests extends Middleware
{
    public function share(Request $request): array
    {
        return [
            ...parent::share($request),
            'auth' => $request->user()
                ? Inertia::once(fn () => $request->user())
                : null,
        ];
    }
}
```

```rust Laravel Rust icon="rust" theme={null}
use laravel::inertia::{self, Props, props};
use laravel::prelude::*;

use crate::models::User;

impl inertia::Middleware for HandleInertiaRequests {
    async fn share(&self, request: &Request) -> laravel::Result<Props> {
        let auth = match request.user::<User>().await? {
            Some(user) => inertia::once(async move || user),
            None => inertia::null(),
        };

        Ok(props! { auth => auth })
    }
}
```

## Prefetching

Once props are compatible with [prefetching](https://inertiajs.com/docs/v3/data-props/prefetching.md). The client automatically includes any remembered once props in prefetched responses, so navigating to a prefetched page will already have the once props available.

Prefetched pages containing an expired once prop will be invalidated from the cache.

## Combining with Other Prop Types

The `once()` modifier may be chained onto [deferred](https://inertiajs.com/docs/v3/data-props/deferred-props.md), [merge](https://inertiajs.com/docs/v3/data-props/merging-props.md), and [optional](https://inertiajs.com/docs/v3/data-props/partial-reloads.md#lazy-data-evaluation) props.

```php Laravel PHP icon="php" theme={null}
return Inertia::render('Dashboard', [
    'permissions' => Inertia::defer(fn () => Permission::all())->once(),
    'activity' => Inertia::merge(fn () => $user->recentActivity())->once(),
    'categories' => Inertia::optional(fn () => Category::all())->once(),
]);
```

```rust Laravel Rust icon="rust" theme={null}
inertia::render("Dashboard", props! {
    permissions => inertia::defer(async || Permission::all().await).once(),
    activity => inertia::lazy(async move || user.recent_activity().await).merge().once(),
    categories => inertia::optional(async || Category::all().await).once(),
})
```
