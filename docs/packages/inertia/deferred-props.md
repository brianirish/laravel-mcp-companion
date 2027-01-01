Source: https://laravel.com/inertia/docs/3.x/deferred-props.md

# Deferred Props

Inertia's deferred props feature allows you to defer the loading of certain page data until after the initial page render. This can be useful for improving the perceived performance of your app by allowing the initial page render to happen as quickly as possible.

## Server-Side

To defer a prop, you can use `inertia::defer()` / `inertia.Defer()` / `Inertia::defer()` when returning your response. This receives a callback that returns the prop data. The callback will be executed in a separate request after the initial page render.

**Laravel Rust**

```rust
use laravel::inertia::{self, Page, props};

use crate::models::{Permission, Role, User};

pub async fn index() -> laravel::Result<Page> {
    let users = User::all().await?;
    let roles = Role::all().await?;

    Ok(inertia::render("Users/Index", props! {
        users,
        roles,
        permissions => inertia::defer(async || Permission::all().await),
    }))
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
    users, err := model.Query[models.User]().Get(r.Context())
    if err != nil {
        return web.Fail(err)
    }

    roles, err := model.Query[models.Role]().Get(r.Context())
    if err != nil {
        return web.Fail(err)
    }

    return inertia.Render("Users/Index", inertia.Props{
        "users":       users,
        "roles":       roles,
        "permissions": inertia.Defer(model.Query[models.Permission]().Get),
    })
}
```

**Laravel PHP**

```php
Route::get('/users', function () {
    return Inertia::render('Users/Index', [
        'users' => User::all(),
        'roles' => Role::all(),
        'permissions' => Inertia::defer(fn () => Permission::all()),
    ]);
});
```

### Grouping Requests

By default, all deferred props are fetched in a single request after the initial page is rendered. However, you may fetch props in parallel by grouping them. Chain `.group(...)` onto `inertia::defer()`. / Pass the group name as the second argument to `inertia.Defer()`. / Pass the group name as the second argument to `Inertia::defer()`.

**Laravel Rust**

```rust
use laravel::inertia::{self, Page, props};

use crate::models::{Permission, Project, Role, Task, Team, User};

pub async fn index() -> laravel::Result<Page> {
    let users = User::all().await?;
    let roles = Role::all().await?;

    Ok(inertia::render("Users/Index", props! {
        users,
        roles,
        permissions => inertia::defer(async || Permission::all().await),
        teams => inertia::defer(async || Team::all().await).group("attributes"),
        projects => inertia::defer(async || Project::all().await).group("attributes"),
        tasks => inertia::defer(async || Task::all().await).group("attributes"),
    }))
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
    users, err := model.Query[models.User]().Get(r.Context())
    if err != nil {
        return web.Fail(err)
    }

    roles, err := model.Query[models.Role]().Get(r.Context())
    if err != nil {
        return web.Fail(err)
    }

    return inertia.Render("Users/Index", inertia.Props{
        "users":       users,
        "roles":       roles,
        "permissions": inertia.Defer(model.Query[models.Permission]().Get),
        "teams":       inertia.Defer(model.Query[models.Team]().Get, "attributes"),
        "projects":    inertia.Defer(model.Query[models.Project]().Get, "attributes"),
        "tasks":       inertia.Defer(model.Query[models.Task]().Get, "attributes"),
    })
}
```

**Laravel PHP**

```php
Route::get('/users', function () {
    return Inertia::render('Users/Index', [
        'users' => User::all(),
        'roles' => Role::all(),
        'permissions' => Inertia::defer(fn () => Permission::all()),
        'teams' => Inertia::defer(fn () => Team::all(), 'attributes'),
        'projects' => Inertia::defer(fn () => Project::all(), 'attributes'),
        'tasks' => Inertia::defer(fn () => Task::all(), 'attributes'),
    ]);
});
```

In the example above, the `teams`, `projects`, and `tasks` props will be fetched in one request, while the `permissions` prop will be fetched in a separate request in parallel. Group names are arbitrary strings and can be anything you choose.

## Client-Side

On the client side, Inertia provides the `Deferred` component to help you manage deferred props. This component will automatically wait for the specified deferred props to be available before rendering its children.

**Vue**

```vue
<script setup>
import { Deferred } from "@inertiajs/vue3";
</script>

<template>
  <Deferred data="permissions">
    <template #fallback>
      <div>Loading...</div>
    </template>

    <div v-for="permission in permissions">
      <!-- ... -->
    </div>
  </Deferred>
</template>
```

**React**

```jsx
import { Deferred } from "@inertiajs/react";

export default () => (
  <Deferred data="permissions" fallback={<div>Loading...</div>}>
    <PermissionsChildComponent />
  </Deferred>
);
```

**Svelte**

```svelte
<script>
    import { Deferred } from '@inertiajs/svelte'

    let { permissions } = $props()
</script>

<Deferred data="permissions">
    {#snippet fallback()}
        <div>Loading...</div>
    {/snippet}

    {#each permissions as permission}
        <!-- ... -->
    {/each}
</Deferred>
```

## Multiple Deferred Props

If you need to wait for multiple deferred props to become available, you can specify an array to the `data` prop.

**Vue**

```vue
<script setup>
import { Deferred } from "@inertiajs/vue3";
</script>

<template>
  <Deferred :data="['teams', 'users']">
    <template #fallback>
      <div>Loading...</div>
    </template>

    <!-- Props are now loaded -->
  </Deferred>
</template>
```

**React**

```jsx
import { Deferred } from "@inertiajs/react";

export default () => (
  <Deferred data={["teams", "users"]} fallback={<div>Loading...</div>}>
    <ChildComponent />
  </Deferred>
);
```

**Svelte**

```svelte
<script>
    import { Deferred } from '@inertiajs/svelte'

    let { teams, users } = $props()
</script>

<Deferred data={['teams', 'users']}>
    {#snippet fallback()}
        <div>Loading...</div>
    {/snippet}

    <!-- Props are now loaded -->
</Deferred>
```

## Reloading Indicator

When deferred props are being reloaded via a partial reload, the `Deferred` component exposes a `reloading` boolean through its slot. This allows you to show a loading indicator while still displaying the previously loaded data.

**Vue**

```vue
<script setup>
import { Deferred } from "@inertiajs/vue3";
</script>

<template>
  <Deferred data="permissions" #default="{ reloading }">
    <template #fallback>
      <div>Loading...</div>
    </template>

    <div :class="{ 'opacity-50': reloading }">
      <div v-for="permission in permissions">
        <!-- ... -->
      </div>
    </div>
  </Deferred>
</template>
```

**React**

```jsx
import { Deferred } from "@inertiajs/react";

export default () => (
  <Deferred data="permissions" fallback={<div>Loading...</div>}>
    {({ reloading }) => (
      <div className={reloading ? "opacity-50" : ""}>
        <PermissionsChildComponent />
      </div>
    )}
  </Deferred>
);
```

**Svelte**

```svelte
<script>
    import { Deferred } from '@inertiajs/svelte'

    let { permissions } = $props()
</script>

<Deferred data="permissions">
    {#snippet fallback()}
        <div>Loading...</div>
    {/snippet}

    {#snippet children({ reloading })}
        <div class:opacity-50={reloading}>
            {#each permissions as permission}
                <!-- ... -->
            {/each}
        </div>
    {/snippet}
</Deferred>
```

The `reloading` prop is `false` on the initial load and becomes `true` whenever a partial reload is in progress for the deferred keys. It returns to `false` once the reload completes.

## Error Handling

By default, errors raised while resolving a deferred prop result in an error response. You may instruct Inertia to rescue these errors by chaining `.rescue()` onto `inertia::defer()` / chaining `.Rescue()` onto `inertia.Defer()` / passing `rescue: true` to `Inertia::defer()`.

**Laravel Rust**

```rust
use laravel::inertia::{self, Page, props};

use crate::models::Permission;

pub async fn index() -> Page {
    inertia::render("Users/Index", props! {
        permissions => inertia::defer(async || Permission::all().await).rescue(),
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
        "permissions": inertia.Defer(model.Query[models.Permission]().Get).Rescue(),
    })
}
```

**Laravel PHP**

```php
Route::get('/users', function () {
    return Inertia::render('Users/Index', [
        'permissions' => Inertia::defer(fn () => Permission::all(), rescue: true),
    ]);
});
```

When a deferred prop is rescued, it is omitted from the response and the error is reported via Laravel's error handler.

On the client side, you may provide a `rescue` slot to the `Deferred` component to render a fallback UI when a prop fails to load.

**Vue**

```vue
<script setup>
import { Deferred, router } from "@inertiajs/vue3";
</script>

<template>
  <Deferred data="permissions">
    <template #fallback>
      <div>Loading...</div>
    </template>

    <template #rescue="{ reloading }">
      <div>
        <p>Failed to load permissions.</p>
        <button :disabled="reloading" @click="router.reload({ only: ['permissions'] })">Retry</button>
      </div>
    </template>

    <div v-for="permission in permissions">
      <!-- ... -->
    </div>
  </Deferred>
</template>
```

**React**

```jsx
import { Deferred, router } from "@inertiajs/react";

export default () => (
  <Deferred
    data="permissions"
    fallback={<div>Loading...</div>}
    rescue={({ reloading }) => (
      <div>
        <p>Failed to load permissions.</p>
        <button disabled={reloading} onClick={() => router.reload({ only: ["permissions"] })}>Retry</button>
      </div>
    )}
  >
    <PermissionsChildComponent />
  </Deferred>
);
```

**Svelte**

```svelte
<script>
    import { Deferred, router } from '@inertiajs/svelte'

    let { permissions } = $props()
</script>

<Deferred data="permissions">
    {#snippet fallback()}
        <div>Loading...</div>
    {/snippet}

    {#snippet rescue({ reloading })}
        <div>
            <p>Failed to load permissions.</p>
            <button disabled={reloading} onclick={() => router.reload({ only: ['permissions'] })}>Retry</button>
        </div>
    {/snippet}

    {#each permissions as permission}
        <!-- ... -->
    {/each}
</Deferred>
```

The rescue state is preserved until you explicitly reload the rescued prop. The `rescue` slot receives a `reloading` boolean, allowing you to disable the retry button or show a loading indicator while the reload is in progress.

## Combining with Once Props

You may chain the `once()` / `Once()` / `once()` modifier onto a deferred prop to ensure the data is resolved only once and remembered by the client across subsequent navigations.

**Laravel Rust**

```rust
inertia::render("Dashboard", props! {
    stats => inertia::defer(async || Stats::generate().await).once(),
})
```

**Laravel Go**

```go
return inertia.Render("Dashboard", inertia.Props{
    "stats": inertia.Defer(stats.Generate).Once(),
})
```

**Laravel PHP**

```php
return Inertia::render('Dashboard', [
    'stats' => Inertia::defer(fn () => Stats::generate())->once(),
]);
```

For more information on once props, see the [once props](https://laravel.com/inertia/docs/once-props) documentation.
