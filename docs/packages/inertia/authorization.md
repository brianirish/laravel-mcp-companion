Source: https://inertiajs.com/docs/v3/security/authorization.md

# Authorization

When using Inertia, authorization is best handled server-side in your application's authorization policies. You may still need to perform authorization checks in your Inertia page components, where your framework's server-side helpers are unavailable.

The simplest approach is to pass the results of your authorization checks directly to your page components as props.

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

```go Laravel Go icon="golang" theme={null}
package users

import (
	"go.laravel.com/auth"
	"go.laravel.com/inertia"
	"go.laravel.com/model"
	"go.laravel.com/web"

	"app/models"
	"app/policies"
)

func Index(r *web.Request) *web.Response {
	canCreate, err := auth.Can(r, policies.CreateUser())
	if err != nil {
		return web.Fail(err)
	}

	allUsers, err := model.Query[models.User]().Get(r)
	if err != nil {
		return web.Fail(err)
	}

	users := make([]map[string]any, 0, len(allUsers))
	for _, user := range allUsers {
		canEdit, err := auth.Can(r, policies.EditUser(&user))
		if err != nil {
			return web.Fail(err)
		}

		users = append(users, map[string]any{
			"first_name": user.FirstName,
			"last_name":  user.LastName,
			"email":      user.Email,
			"can": map[string]bool{
				"edit_user": canEdit,
			},
		})
	}

	return inertia.Render("Users/Index", inertia.Props{
		"can": map[string]bool{
			"create_user": canCreate,
		},
		"users": users,
	})
}
```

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
