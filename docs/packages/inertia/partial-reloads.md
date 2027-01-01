Source: https://laravel.com/inertia/docs/3.x/partial-reloads.md

# Partial Reloads

When making visits to the same page you are already on, it's not always necessary to re-fetch all of the page's data from the server. In fact, selecting only a subset of the data can be a helpful performance optimization if it's acceptable that some page data becomes stale. Inertia makes this possible via its "partial reload" feature.

As an example, consider a "user index" page that includes a list of users, as well as an option to filter the users by their company. On the first request to the page, both the `users` and `companies` props are passed to the page component. However, on subsequent visits to the same page (maybe to filter the users), you can request only the `users` data from the server without requesting the `companies` data. Inertia will then automatically merge the partial data returned from the server with the data it already has in memory client-side.

Partial reloads only work for visits made to the same page component.

## Only Certain Props

To perform a partial reload, use the `only` visit option to specify which data the server should return. This option should be an array of keys which correspond to the keys of the props.

**Vue**

```js
import { router } from "@inertiajs/vue3";

router.visit(url, {
  only: ["users"],
});
```

**React**

```js
import { router } from "@inertiajs/react";

router.visit(url, {
  only: ["users"],
});
```

**Svelte**

```js
import { router } from "@inertiajs/svelte";

router.visit(url, {
  only: ["users"],
});
```

## Except Certain Props

In addition to the `only` visit option you can also use the `except` option to specify which data the server should exclude. This option should also be an array of keys which correspond to the keys of the props.

**Vue**

```js
import { router } from "@inertiajs/vue3";

router.visit(url, {
  except: ["users"],
});
```

**React**

```js
import { router } from "@inertiajs/react";

router.visit(url, {
  except: ["users"],
});
```

**Svelte**

```js
import { router } from "@inertiajs/svelte";

router.visit(url, {
  except: ["users"],
});
```

## Router Shorthand

Since partial reloads can only be made to the same page component the user is already on, it almost always makes sense to just use the `router.reload()` method, which automatically uses the current URL.

**Vue**

```js
import { router } from "@inertiajs/vue3";

router.reload({ only: ["users"] });
```

**React**

```js
import { router } from "@inertiajs/react";

router.reload({ only: ["users"] });
```

**Svelte**

```js
import { router } from "@inertiajs/svelte";

router.reload({ only: ["users"] });
```

## Using Links

It's also possible to perform partial reloads with Inertia links using the `only` property.

**Vue**

```vue
import { Link } from '@inertiajs/vue3'

<Link href="/users?active=true" :only="['users']">Show active</Link>
```

**React**

```jsx
import { Link } from "@inertiajs/react";

<Link href="/users?active=true" only={["users"]}>
  Show active
</Link>;
```

**Svelte**

```svelte
import { inertia, Link } from '@inertiajs/svelte'

<a href="/users?active=true" use:inertia={{ only: ['users'] }}>Show active</a>

<Link href="/users?active=true" only={['users']}>Show active</Link>
```

## Lazy Data Evaluation

For partial reloads to be most effective, be sure to also use lazy data evaluation when returning props from your server-side routes or controllers. This can be accomplished by wrapping optional page data in `inertia::lazy()` / `inertia.Lazy()` (or a `func(context.Context) (T, error)` function) / a closure.

**Laravel Rust**

```rust
use laravel::inertia::{self, Page, props};

use crate::models::{Company, User};

pub async fn index() -> Page {
    inertia::render("Users/Index", props! {
        users => inertia::lazy(async || User::all().await),
        companies => inertia::lazy(async || Company::all().await),
    })
}
```

**Laravel Go**

```go
package users

import (
    "go.laravel.com/inertia"
    "go.laravel.com/model"
    "go.laravel.com/web"

    "app/models"
)

func Index(r *web.Request) *web.Response {
    return inertia.Render("Users/Index", inertia.Props{
        "users":     inertia.Lazy(model.Query[models.User]().Get),
        "companies": inertia.Lazy(model.Query[models.Company]().Get),
    })
}
```

**Laravel PHP**

```php
return Inertia::render('Users/Index', [
    'users' => fn () => User::all(),
    'companies' => fn () => Company::all(),
]);
```

When Inertia performs a request, it will determine which data is required and only then will it evaluate the callback. This can significantly increase the performance of pages that contain a lot of optional data.

Additionally, Inertia provides `inertia::optional()` / `inertia.Optional()` / `Inertia::optional()` to specify that a prop should never be included unless explicitly requested using the `only` option:

**Laravel Rust**

```rust
inertia::render("Users/Index", props! {
    users => inertia::optional(async || User::all().await),
})
```

**Laravel Go**

```go
return inertia.Render("Users/Index", inertia.Props{
    "users": inertia.Optional(model.Query[models.User]().Get),
})
```

**Laravel PHP**

```php
return Inertia::render('Users/Index', [
    'users' => Inertia::optional(fn () => User::all()),
]);
```

On the inverse, you can use `inertia::always()` / `inertia.Always()` / `Inertia::always()` to specify that a prop should always be included, even if it has not been explicitly required in a partial reload.

**Laravel Rust**

```rust
inertia::render("Users/Index", props! {
    users => inertia::always(User::all().await?),
})
```

**Laravel Go**

```go
users, err := model.Query[models.User]().Get(r.Context())
if err != nil {
    return web.Fail(err)
}

return inertia.Render("Users/Index", inertia.Props{
    "users": inertia.Always(users),
})
```

**Laravel PHP**

```php
return Inertia::render('Users/Index', [
    'users' => Inertia::always(User::all()),
]);
```

Here's a summary of each approach:

**Laravel Rust:**

| Syntax | Standard Visits | Partial Reloads | Evaluated |
| :-- | :-- | :-- | :-- |
| `User::all().await?` | Always | Optionally | Always |
| `inertia::lazy(async \|\| User::all().await)` | Always | Optionally | Only when needed |
| `inertia::optional(async \|\| User::all().await)` | Never | Optionally | Only when needed |
| `inertia::always(inertia::lazy(async \|\| User::all().await))` | Always | Always | Always |

**Laravel Go:**

| Syntax | Standard Visits | Partial Reloads | Evaluated |
| :-- | :-- | :-- | :-- |
| `users` | Always | Optionally | Always |
| `inertia.Lazy(model.Query[models.User]().Get)` | Always | Optionally | Only when needed |
| `inertia.Optional(model.Query[models.User]().Get)` | Never | Optionally | Only when needed |
| `inertia.Always(model.Query[models.User]().Get)` | Always | Always | Always |

**Laravel PHP:**

| Syntax | Standard Visits | Partial Reloads | Evaluated |
| :-- | :-- | :-- | :-- |
| `User::all()` | Always | Optionally | Always |
| `fn () => User::all()` | Always | Optionally | Only when needed |
| `Inertia::optional(fn () => User::all())` | Never | Optionally | Only when needed |
| `Inertia::always(fn () => User::all())` | Always | Always | Always |

## Preserving Errors

Since the Laravel adapter shares errors as an always prop (`inertia::always()` / `inertia.Always()` / `Inertia::always()`), they are included in every response, even partial reloads where no validation runs. This means an empty error bag from the server will overwrite any existing client-side validation errors. You may use the `preserveErrors` option to keep existing errors when the server doesn't return new ones.

**Vue**

```js
import { router } from '@inertiajs/vue3'

router.reload({
    only: ['posts'],
    preserveErrors: true,
})
```

**React**

```js
import { router } from '@inertiajs/react'

router.reload({
    only: ['posts'],
    preserveErrors: true,
})
```

**Svelte**

```js
import { router } from '@inertiajs/svelte'

router.reload({
    only: ['posts'],
    preserveErrors: true,
})
```

## Combining with Once Props

You may chain the `once()` / `Once()` / `once()` modifier onto an optional prop to ensure the data is resolved only once and remembered by the client across subsequent navigations.

**Laravel Rust**

```rust
inertia::render("Users/Index", props! {
    users => inertia::optional(async || User::all().await).once(),
})
```

**Laravel Go**

```go
return inertia.Render("Users/Index", inertia.Props{
    "users": inertia.Optional(model.Query[models.User]().Get).Once(),
})
```

**Laravel PHP**

```php
return Inertia::render('Users/Index', [
    'users' => Inertia::optional(fn () => User::all())->once(),
]);
```

For more information on once props, see the [once props](https://laravel.com/inertia/docs/once-props) documentation.
