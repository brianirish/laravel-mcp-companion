Source: https://laravel.com/inertia/docs/3.x/once-props.md

# Once Props

Some data rarely changes, is expensive to compute, or is simply large. Rather than including this data in every response, you may use once props. These props are remembered by the client and reused on subsequent pages that include the same prop. This makes them ideal for [shared data](https://laravel.com/inertia/docs/shared-data).

## Creating Once Props

To create a once prop, use `inertia::once()` / `inertia.Once()` / `Inertia::once()` when returning your response. This receives a callback that returns the prop data.

**Laravel Rust**

```rust
use laravel::inertia::{self, Page, props};

use crate::models::Plan;

pub async fn index() -> Page {
    inertia::render("Billing", props! {
        plans => inertia::once(async || Plan::all().await),
    })
}
```

**Laravel Go**

```go
package billing

import (
	"go.laravel.com/inertia"
	"go.laravel.com/model"
	"go.laravel.com/web"

	"app/models"
)

func Index(r *web.Request) *web.Response {
	return inertia.Render("Billing", inertia.Props{
		"plans": inertia.Once(model.Query[models.Plan]().Get),
	})
}
```

**Laravel PHP**

```php
return Inertia::render('Billing', [
    'plans' => Inertia::once(fn () => Plan::all()),
]);
```

After the client has received this prop, subsequent requests will skip resolving the callback and exclude the prop from the response. The client only remembers once props while navigating between pages that include them.

Navigating to a page without the once prop will forget the remembered value, and it will be resolved again on the next page that has it. In practice, this is rarely an issue since once props are typically used as shared data or within a specific section of your application.

## Forcing a Refresh

You may force a once prop to be refreshed using the `fresh()` / `Fresh()` / `fresh()` method.

**Laravel Rust**

```rust
inertia::render("Billing", props! {
    plans => inertia::once(async || Plan::all().await).fresh(),
})
```

**Laravel Go**

```go
return inertia.Render("Billing", inertia.Props{
	"plans": inertia.Once(model.Query[models.Plan]().Get).Fresh(),
})
```

**Laravel PHP**

```php
return Inertia::render('Billing', [
    'plans' => Inertia::once(fn () => Plan::all())->fresh(),
]);
```

You may also refresh a once prop conditionally using `fresh_if()` / by calling `Fresh()` inside an `if` statement / by passing a boolean to `fresh()`.

**Laravel Rust**

```rust
inertia::render("Billing", props! {
    plans => inertia::once(async || Plan::all().await).fresh_if(condition),
})
```

**Laravel Go**

```go
plans := inertia.Once(model.Query[models.Plan]().Get)
if condition {
	plans.Fresh()
}

return inertia.Render("Billing", inertia.Props{
	"plans": plans,
})
```

**Laravel PHP**

```php
return Inertia::render('Billing', [
    'plans' => Inertia::once(fn () => Plan::all())->fresh($condition),
]);
```

## Refreshing from the Client

You may refresh a once prop from the client-side using a [partial reload](https://laravel.com/inertia/docs/partial-reloads). The server will always resolve a once prop when explicitly requested.

**Vue**

```js
import { router } from "@inertiajs/vue3";

router.reload({ only: ["plans"] });
```

**React**

```js
import { router } from "@inertiajs/react";

router.reload({ only: ["plans"] });
```

**Svelte**

```js
import { router } from "@inertiajs/svelte";

router.reload({ only: ["plans"] });
```

## Expiration

You may set an expiration time using the `until()` / `Until()` / `until()` method, which accepts a time span (such as `1.day()`) or a `std::time::Duration` / a `time.Time` / a `DateTimeInterface`, `DateInterval`, or an integer (seconds). The prop will be refreshed on a subsequent visit after the expiration time has passed.

**Laravel Rust**

```rust
use laravel::inertia::{self, Page, props};
use laravel::prelude::*;

use crate::models::ExchangeRate;

pub async fn index() -> Page {
    inertia::render("Dashboard", props! {
        rates => inertia::once(async || ExchangeRate::all().await).until(1.day()),
    })
}
```

**Laravel Go**

```go
package dashboard

import (
	"time"

	"go.laravel.com/inertia"
	"go.laravel.com/model"
	"go.laravel.com/web"

	"app/models"
)

func Index(r *web.Request) *web.Response {
	return inertia.Render("Dashboard", inertia.Props{
		"rates": inertia.Once(model.Query[models.ExchangeRate]().Get).
			Until(time.Now().Add(24 * time.Hour)),
	})
}
```

**Laravel PHP**

```php
return Inertia::render('Dashboard', [
    'rates' => Inertia::once(fn () => ExchangeRate::all())->until(now()->addDay()),
]);
```

## Custom Keys

You may assign a custom key to the prop using `once_as()` / `As()` / `as()`. This is useful when you want to share data across multiple pages while using different prop names.

**Laravel Rust**

```rust
// Team member list...
inertia::render("Team/Index", props! {
    memberRoles => inertia::once(async || Role::all().await).once_as("roles"),
})

// Invite form...
inertia::render("Team/Invite", props! {
    availableRoles => inertia::once(async || Role::all().await).once_as("roles"),
})
```

**Laravel Go**

```go
// Team member list...
return inertia.Render("Team/Index", inertia.Props{
	"memberRoles": inertia.Once(model.Query[models.Role]().Get).As("roles"),
})

// Invite form...
return inertia.Render("Team/Invite", inertia.Props{
	"availableRoles": inertia.Once(model.Query[models.Role]().Get).As("roles"),
})
```

**Laravel PHP**

```php
// Team member list...
return Inertia::render('Team/Index', [
    'memberRoles' => Inertia::once(fn () => Role::all())->as('roles'),
]);

// Invite form...
return Inertia::render('Team/Invite', [
    'availableRoles' => Inertia::once(fn () => Role::all())->as('roles'),
]);
```

Both pages share the same underlying data because they use the same custom key, so the prop is only resolved for whichever page you visit first.

## Sharing Once Props

You may share once props globally using `HandleInertiaRequests::share` or `inertia::share()` / the `Share` function on `inertia.Middleware` / `Inertia::share()`.

**Laravel Rust**

```rust
inertia::share("countries", inertia::once(async || Country::all().await))?;
```

**Laravel Go**

```go
func share(r *web.Request) (inertia.Props, error) {
	return inertia.Props{
		"countries": inertia.Once(model.Query[models.Country]().Get),
	}, nil
}
```

**Laravel PHP**

```php
Inertia::share('countries', Inertia::once(fn () => Country::all()));
```

**Laravel PHP:**

You may also use the `shareOnce()` convenience method (which supports chaining `as()`, `fresh()`, and `until()`), or define a dedicated `shareOnce()` method in your middleware:

```php Laravel PHP icon="php"
Inertia::shareOnce('countries', fn () => Country::all())->until(now()->addDay());
```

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

## Conditional Once Props

Some shared data is mostly stable but changes at specific moments, like the authenticated user. You may return a once prop while a user is authenticated, and `null` otherwise. Sign in and sign out usually end with a redirect to a page that does not explicitly request the `auth` prop, so a remembered once value would go stale.

Returning `null` on signed-out requests overwrites the remembered user on every response, while returning a once prop when authenticated lets the client remember the user across visits.

**Laravel Rust**

```rust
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

**Laravel Go**

```go
package bootstrap

import (
	"go.laravel.com/inertia"
	"go.laravel.com/web"

	"app/models"
)

func share(r *web.Request) (inertia.Props, error) {
	var auth any
	if user := models.CurrentUser(r); user != nil {
		auth = inertia.Once(user)
	}

	return inertia.Props{
		"auth": auth,
	}, nil
}
```

**Laravel PHP**

```php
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

## Prefetching

Once props are compatible with [prefetching](https://laravel.com/inertia/docs/prefetching). The client automatically includes any remembered once props in prefetched responses, so navigating to a prefetched page will already have the once props available.

Prefetched pages containing an expired once prop will be invalidated from the cache.

## Combining with Other Prop Types

The `once()` / `Once()` / `once()` modifier may be chained onto [deferred](https://laravel.com/inertia/docs/deferred-props), [merge](https://laravel.com/inertia/docs/merging-props), and [optional](https://laravel.com/inertia/docs/partial-reloads#lazy-data-evaluation) props.

**Laravel Rust**

```rust
inertia::render("Dashboard", props! {
    permissions => inertia::defer(async || Permission::all().await).once(),
    activity => inertia::lazy(async move || user.recent_activity().await).merge().once(),
    categories => inertia::optional(async || Category::all().await).once(),
})
```

**Laravel Go**

```go
return inertia.Render("Dashboard", inertia.Props{
	"permissions": inertia.Defer(model.Query[models.Permission]().Get).Once(),
	"activity": inertia.Lazy(func(ctx context.Context) ([]models.Activity, error) {
		return model.Query[models.Activity]().
			WhereEq("user_id", user.ID).
			Latest("created_at").
			Get(ctx)
	}).Merge().Once(),
	"categories": inertia.Optional(model.Query[models.Category]().Get).Once(),
})
```

**Laravel PHP**

```php
return Inertia::render('Dashboard', [
    'permissions' => Inertia::defer(fn () => Permission::all())->once(),
    'activity' => Inertia::merge(fn () => $user->recentActivity())->once(),
    'categories' => Inertia::optional(fn () => Category::all())->once(),
]);
```
