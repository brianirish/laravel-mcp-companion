Source: https://inertiajs.com/docs/v3/security/authorization.md

# Authorization

When using Inertia, authorization is best handled server-side in your application's authorization policies. You may still need to perform authorization checks in your Inertia page components, where your framework's server-side helpers are unavailable.

The simplest approach is to pass the results of your authorization checks directly to your page components as props.

```php Laravel PHP icon="php" theme={null}
class UsersController extends Controller
{
    public function index()
    {
        return Inertia::render('Users/Index', [
            'can' => [
                'create_user' => Auth::user()->can('create', User::class),
            ],
            'users' => User::all()->map(function ($user) {
                return [
                    'first_name' => $user->first_name,
                    'last_name' => $user->last_name,
                    'email' => $user->email,
                    'can' => [
                        'edit_user' => Auth::user()->can('edit', $user),
                    ]
                ];
            }),
        ]);
    }
}
```

```rust Laravel Rust icon="rust" theme={null}
use laravel::inertia::{self, Page, props};
use laravel::prelude::*;
use serde_json::json;

use crate::models::User;
use crate::policies::UserPolicy;

pub async fn index(current_user: Authenticated<User>) -> laravel::Result<Page> {
    let mut users = Vec::new();

    for user in User::all().await? {
        let edit_user = current_user.can(UserPolicy::edit, &user).await?;

        users.push(json!({
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "can": {
                "edit_user": edit_user,
            },
        }));
    }

    Ok(inertia::render("Users/Index", props! {
        can => json!({
            "create_user": current_user.can(UserPolicy::create, ()).await?,
        }),
        users,
    }))
}
```
