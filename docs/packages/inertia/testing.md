Source: https://inertiajs.com/docs/v3/advanced/testing.md

# Testing

There are many different ways to test an Inertia application. This page provides a quick overview of the tools available.

## End-to-end Tests

One popular approach to testing your JavaScript page components is to use an end-to-end testing tool like [Cypress](https://www.cypress.io/) or [Pest](https://pestphp.com). These are browser automation tools that allow you to run real simulations of your app in the browser. These tests are known to be slower; however, since they test your application at the same layer as your end users, they can provide a lot of confidence that your app is working correctly. And, since these tests are run in the browser, your JavaScript code is actually executed and tested as well.

## Client-Side Unit Tests

Another approach to testing your page components is to use a client-side unit testing framework, such as [Vitest](https://vitest.dev/), [Jest](https://jestjs.io/), or [Mocha](https://mochajs.org/). This approach allows you to test your JavaScript page components in isolation using Node.js.

## Endpoint Tests

In addition to testing your JavaScript page components, you will likely want to also test the Inertia responses that are returned by your server-side framework. A popular approach to doing this is using endpoint tests, where you make requests to your application and examine the responses. Laravel [provides tooling](https://laravel.com/docs/http-tests) for executing these types of tests.

However, to make this process even easier, Inertia's Laravel adapters provide additional HTTP testing tools. Let's take a look at an example.

```rust Laravel Rust icon="rust" theme={null}
use laravel::testing::prelude::*;

#[laravel::test]
async fn can_view_podcast(app: Application) {
    app.get("/podcasts/41")
        .await
        .assert_inertia()
        .component("Podcasts/Show")
        .scope("podcast", |page| {
            page.equals("id", podcast.id)
                .equals("subject", "The Laravel Podcast")
                .equals(
                    "description",
                    "The Laravel Podcast brings you Laravel development news and discussion.",
                )
                .has_count("seasons", 4)
                .has_count("seasons.4.episodes", 21)
                .scope("host", |page| {
                    page.equals("id", 1).equals("name", "Matt Stauffer")
                })
                .has_count("subscribers", 7)
                .first("subscribers", |page| {
                    page.equals("id", 2)
                        .equals("name", "Claudio Dekker")
                        .equals("platform", "Apple Podcasts")
                        .missing("email")
                        .missing("password")
                        .etc()
                })
        });
}
```

```go Laravel Go icon="golang" theme={null}
package feature_test

import (
    "testing"

    "go.laravel.com/webtest"

    "app/tests"
)

func TestCanViewPodcast(t *testing.T) {
    client := tests.New(t)

    client.Get("/podcasts/41").
        AssertInertia("Podcasts/Show").
        AssertInertiaMatches(func(page *webtest.JSON) {
            page.Scope("podcast", func(page *webtest.JSON) {
                page.Equals("id", podcast.ID).
                    Equals("subject", "The Laravel Podcast").
                    Equals("description", "The Laravel Podcast brings you Laravel and PHP development news and discussion.").
                    Count("seasons", 4).
                    Count("seasons.4.episodes", 21).
                    Scope("host", func(page *webtest.JSON) {
                        page.Equals("id", 1).Equals("name", "Matt Stauffer")
                    }).
                    Count("subscribers", 7).
                    First("subscribers", func(page *webtest.JSON) {
                        page.Equals("id", 2).
                            Equals("name", "Claudio Dekker").
                            Equals("platform", "Apple Podcasts").
                            Missing("email").
                            Missing("password").
                            Etc()
                    })
            })
        })
}
```

```php Laravel PHP icon="php" theme={null}
use Inertia\Testing\AssertableInertia as Assert;

class PodcastsControllerTest extends TestCase
{
    public function test_can_view_podcast()
    {
        $this->get('/podcasts/41')
            ->assertInertia(fn (Assert $page) => $page
                ->component('Podcasts/Show')
                ->has('podcast', fn (Assert $page) => $page
                    ->where('id', $podcast->id)
                    ->where('subject', 'The Laravel Podcast')
                    ->where('description', 'The Laravel Podcast brings you Laravel and PHP development news and discussion.')
                    ->has('seasons', 4)
                    ->has('seasons.4.episodes', 21)
                    ->has('host', fn (Assert $page) => $page
                        ->where('id', 1)
                        ->where('name', 'Matt Stauffer')
                    )
                    ->has('subscribers', 7, fn (Assert $page) => $page
                        ->where('id', 2)
                        ->where('name', 'Claudio Dekker')
                        ->where('platform', 'Apple Podcasts')
                        ->etc()
                        ->missing('email')
                        ->missing('password')
                    )
                )
            );
    }
}
```

As you can see in the example above, you may use these assertion methods to assert against the content of the data provided to the Inertia response. In addition, you may assert that array data has a given length as well as scope your assertions.

You may also retrieve the props returned in the response directly. Nested properties are supported using "dot" notation.

```rust Laravel Rust icon="rust" theme={null}
let page = app.get("/podcasts/41").await.assert_inertia();

// Returns all props...
let props = &page.page().props;

// Returns a specific prop...
let podcast = page.prop("podcast");

// Returns a nested prop using "dot" notation...
let podcast_id = page.prop("podcast.id");
```

```go Laravel Go icon="golang" theme={null}
res := client.Get("/podcasts/41")

// Returns a specific prop...
podcast := res.Prop[models.Podcast]("podcast")

// Returns a nested prop using "dot" notation...
podcastID := res.Prop[int64]("podcast.id")
```

```php Laravel PHP icon="php" theme={null}
$response = $this->get('/podcasts/41');

// Returns all props...
$response->inertiaProps();

// Returns a specific prop...
$response->inertiaProps('podcast');

// Returns a nested prop using "dot" notation...
$response->inertiaProps('podcast.id');
```

Let's dig into `assert_inertia``AssertInertia` and `AssertInertiaMatches``assertInertia` and the available assertions in detail. First, to assert that the Inertia response has a property, you may use the `has``Has``has` method.

```rust Laravel Rust icon="rust" theme={null}
response
    .assert_inertia()
    // Checking a root-level property...
    .has("podcasts")
    // Checking nested properties using "dot" notation...
    .has("podcast.subscribers");
```

```go Laravel Go icon="golang" theme={null}
res.AssertInertiaMatches(func(page *webtest.JSON) {
    // Checking a root-level property...
    page.Has("podcasts").
        // Checking nested properties using "dot" notation...
        Has("podcast.subscribers")
})
```

```php Laravel PHP icon="php" theme={null}
$response->assertInertia(fn (Assert $page) => $page
    // Checking a root-level property...
    ->has('podcasts')

    // Checking nested properties using "dot" notation...
    ->has('podcast.subscribers')
);
```

To assert that an Inertia property has a specified number of items, use `has_count`use `Count`provide the expected size as the second argument to `has`.

```rust Laravel Rust icon="rust" theme={null}
response
    .assert_inertia()
    // Checking if a root-level property has 7 items...
    .has_count("podcasts", 7)
    // Checking nested properties using "dot" notation...
    .has_count("podcast.subscribers", 7);
```

```go Laravel Go icon="golang" theme={null}
res.AssertInertiaMatches(func(page *webtest.JSON) {
    // Checking if a root-level property has 7 items...
    page.Count("podcasts", 7).
        // Checking nested properties using "dot" notation...
        Count("podcast.subscribers", 7)
})
```

```php Laravel PHP icon="php" theme={null}
$response->assertInertia(fn (Assert $page) => $page
    // Checking if a root-level property has 7 items...
    ->has('podcasts', 7)

    // Checking nested properties using "dot" notation...
    ->has('podcast.subscribers', 7)
);
```

You may also scope properties (using `scope`using `Scope``has` with a closure) in order to lessen repetition when asserting against nested properties.

```rust Laravel Rust icon="rust" theme={null}
response.assert_inertia().scope("message", |page| {
    // We can now continue chaining methods...
    page.has("subject")
        .has_count("comments", 5)
        // And can even create a deeper scope using "dot" notation...
        .scope("comments.0", |page| {
            page.has("body")
                .has_count("files", 1)
                .scope("files.0", |page| page.has("url"))
        })
});
```

```go Laravel Go icon="golang" theme={null}
res.AssertInertiaMatches(func(page *webtest.JSON) {
    // Creating a single-level property scope...
    page.Scope("message", func(page *webtest.JSON) {
        // We can now continue chaining methods...
        page.Has("subject").
            Count("comments", 5).
            // And can even create a deeper scope using "dot" notation...
            Scope("comments.0", func(page *webtest.JSON) {
                page.Has("body").
                    Count("files", 1).
                    Scope("files.0", func(page *webtest.JSON) {
                        page.Has("url")
                    })
            })
    })
})
```

```php Laravel PHP icon="php" theme={null}
$response->assertInertia(fn (Assert $page) => $page
    // Creating a single-level property scope...
    ->has('message', fn (Assert $page) => $page
        // We can now continue chaining methods...
        ->has('subject')
        ->has('comments', 5)

        // And can even create a deeper scope using "dot" notation...
        ->has('comments.0', fn (Assert $page) => $page
            ->has('body')
            ->has('files', 1)
            ->has('files.0', fn (Assert $page) => $page
                ->has('url')
            )
        )
    )
);
```

When scoping into Inertia properties that are arrays or collections, you may also assert that a specified number of items are present in addition to scoping into the first item.

```rust Laravel Rust icon="rust" theme={null}
response
    .assert_inertia()
    // Assert that there are 5 comments and scope into the first comment...
    .has_count("comments", 5)
    .first("comments", |page| {
        page.has("body")
            // ...
            .etc()
    });
```

```go Laravel Go icon="golang" theme={null}
res.AssertInertiaMatches(func(page *webtest.JSON) {
    // Assert that there are 5 comments and scope into the first comment...
    page.Count("comments", 5).
        First("comments", func(page *webtest.JSON) {
            page.Has("body").
                // ...
                Etc()
        })
})
```

```php Laravel PHP icon="php" theme={null}
$response->assertInertia(fn (Assert $page) => $page
    // Assert that there are 5 comments and automatically scope into the first comment...
    ->has('comments', 5, fn (Assert $page) => $page
        ->has('body')
        // ...
    )
);
```

To assert that an Inertia property has an expected value, use `equals``Equals` (or `AssertProp` directly on the response)`where`.

```rust Laravel Rust icon="rust" theme={null}
response.assert_inertia().scope("message", |page| {
    // Assert that the subject prop matches the given message...
    page.equals("subject", "This is an example message")
        // Or, assert against deeply nested values...
        .equals("comments.0.files.0.name", "example-attachment.pdf")
});
```

```go Laravel Go icon="golang" theme={null}
res.AssertInertiaMatches(func(page *webtest.JSON) {
    page.Scope("message", func(page *webtest.JSON) {
        // Assert that the subject prop matches the given message...
        page.Equals("subject", "This is an example message").
            // Or, assert against deeply nested values...
            Equals("comments.0.files.0.name", "example-attachment.pdf")
    })
})
```

```php Laravel PHP icon="php" theme={null}
$response->assertInertia(fn (Assert $page) => $page
    ->has('message', fn (Assert $page) => $page
        // Assert that the subject prop matches the given message...
        ->where('subject', 'This is an example message')

        // Or, assert against deeply nested values...
        ->where('comments.0.files.0.name', 'example-attachment.pdf')
    )
);
```

Inertia's testing methods will automatically fail when you haven't interacted with all of the props in a scope. While this is generally useful, you might run into situations where you're working with unreliable data (such as from an external feed), or with data that you really don't want to interact with in order to keep your test simple. For these situations, the `etc``Etc``etc` method exists.

```rust Laravel Rust icon="rust" theme={null}
response.assert_inertia().scope("message", |page| {
    page.has("subject").has("comments").etc()
});
```

```go Laravel Go icon="golang" theme={null}
res.AssertInertiaMatches(func(page *webtest.JSON) {
    page.Scope("message", func(page *webtest.JSON) {
        page.Has("subject").
            Has("comments").
            Etc()
    })
})
```

```php Laravel PHP icon="php" theme={null}
$response->assertInertia(fn (Assert $page) => $page
    ->has('message', fn (Assert $page) => $page
        ->has('subject')
        ->has('comments')
        ->etc()
    )
);
```

The `missing``Missing` (or `AssertPropMissing` directly on the response)`missing` method is the exact opposite of the `has``Has``has` method, ensuring that the property does not exist. This method makes a great companion to the `etc``Etc``etc` method.

```rust Laravel Rust icon="rust" theme={null}
response.assert_inertia().scope("message", |page| {
    page.has("subject").missing("published_at").etc()
});
```

```go Laravel Go icon="golang" theme={null}
res.AssertInertiaMatches(func(page *webtest.JSON) {
    page.Scope("message", func(page *webtest.JSON) {
        page.Has("subject").
            Missing("published_at").
            Etc()
    })
})
```

```php Laravel PHP icon="php" theme={null}
$response->assertInertia(fn (Assert $page) => $page
    ->has('message', fn (Assert $page) => $page
        ->has('subject')
        ->missing('published_at')
        ->etc()
    )
);
```

### Testing Partial Reloads

You may use `reload_only` and `reload_except``ReloadOnly` and `ReloadExcept``reloadOnly` and `reloadExcept` to test how your application responds to [partial reloads](https://inertiajs.com/docs/v3/data-props/partial-reloads.md). These methods perform a follow-up request and allow you to make assertions against the response.

```rust Laravel Rust icon="rust" theme={null}
let page = response.assert_inertia();

page.has("orders").missing("statuses");

page.reload_only(&["statuses"])
    .await
    .missing("orders")
    .has_count("statuses", 5);
```

```go Laravel Go icon="golang" theme={null}
res.AssertPropMissing("statuses").
    AssertInertiaMatches(func(page *webtest.JSON) {
        page.Has("orders")
    })

res.ReloadOnly("statuses").
    AssertPropMissing("orders").
    AssertInertiaMatches(func(page *webtest.JSON) {
        page.Count("statuses", 5)
    })
```

```php Laravel PHP icon="php" theme={null}
$response->assertInertia(fn (Assert $page) => $page
    ->has('orders')
    ->missing('statuses')
    ->reloadOnly('statuses', fn (Assert $reload) => $reload
        ->missing('orders')
        ->has('statuses', 5)
    )
);
```

Instead of passing a single prop as a string, you may also pass an array of props to `reloadOnly` or `reloadExcept`.

### Testing Deferred Props

You may use `load_deferred_props``LoadDeferredProps``loadDeferredProps` to test how your application responds to [deferred props](https://inertiajs.com/docs/v3/data-props/deferred-props.md). These methods perform a follow-up request to load the deferred props and allow you to make assertions against the response.

```rust Laravel Rust icon="rust" theme={null}
let page = response.assert_inertia();

page.has("users")
    .has("roles")
    .missing("permissions"); // Deferred prop not in initial response

page.load_deferred_props()
    .await
    .has("permissions")
    .equals("permissions.0.name", "edit users");
```

```go Laravel Go icon="golang" theme={null}
res.AssertDeferred("permissions").
    AssertPropMissing("permissions"). // Deferred prop not in initial response
    AssertInertiaMatches(func(page *webtest.JSON) {
        page.Has("users").Has("roles")
    })

res.LoadDeferredProps().
    AssertProp("permissions.0.name", "edit users")
```

```php Laravel PHP icon="php" theme={null}
$response->assertInertia(fn (Assert $page) => $page
    ->has('users')
    ->has('roles')
    ->missing('permissions') // Deferred prop not in initial response
    ->loadDeferredProps(fn (Assert $reload) => $reload
        ->has('permissions')
        ->where('permissions.0.name', 'edit users')
    )
);
```

You may also load specific deferred prop groups by calling `load_deferred_groups`calling `LoadDeferredGroups`passing the group name to `loadDeferredProps`.

```rust Laravel Rust icon="rust" theme={null}
let page = response.assert_inertia();

page.has("users").missing("teams").missing("projects");

page.load_deferred_groups(&["attributes"])
    .await
    .has_count("teams", 5)
    .has("projects")
    .missing("permissions"); // Different group
```

```go Laravel Go icon="golang" theme={null}
res.AssertDeferredIn("attributes", "teams", "projects").
    AssertPropMissing("teams").
    AssertPropMissing("projects")

res.LoadDeferredGroups("attributes").
    AssertPropMissing("permissions"). // Different group
    AssertInertiaMatches(func(page *webtest.JSON) {
        page.Count("teams", 5).Has("projects")
    })
```

```php Laravel PHP icon="php" theme={null}
$response->assertInertia(fn (Assert $page) => $page
    ->has('users')
    ->missing('teams')
    ->missing('projects')
    ->loadDeferredProps('attributes', fn (Assert $reload) => $reload
        ->has('teams', 5)
        ->has('projects')
        ->missing('permissions') // Different group
    )
);
```

You may also load multiple deferred prop groups at once.

```rust Laravel Rust icon="rust" theme={null}
response
    .assert_inertia()
    .load_deferred_groups(&["default", "attributes"])
    .await
    .has("permissions")
    .has("teams")
    .has("projects");
```

```go Laravel Go icon="golang" theme={null}
res.LoadDeferredGroups("default", "attributes").
    AssertInertiaMatches(func(page *webtest.JSON) {
        page.Has("permissions").
            Has("teams").
            Has("projects")
    })
```

```php Laravel PHP icon="php" theme={null}
$response->assertInertia(fn (Assert $page) => $page
    ->loadDeferredProps(['default', 'attributes'], fn (Assert $reload) => $reload
        ->has('permissions')
        ->has('teams')
        ->has('projects')
    )
);
```

### Testing Flash Data

You may assert against [flash data](https://inertiajs.com/docs/v3/data-props/flash-data.md) in your Inertia responses using `has_flash`, `flash`, and `missing_flash``AssertFlash` and `AssertFlashMissing``hasFlash` and `missingFlash`.

```rust Laravel Rust icon="rust" theme={null}
response
    .assert_inertia()
    // Assert flash data exists...
    .has_flash("message")
    // Assert flash data has a specific value...
    .flash("message", "Item saved!")
    // Nested values are supported using "dot" notation...
    .flash("notification.type", "success")
    // Assert flash data does not exist...
    .missing_flash("error");
```

```go Laravel Go icon="golang" theme={null}
res.
    // Assert flash data has a specific value...
    AssertFlash("message", "Item saved!").
    // Nested values are supported using "dot" notation...
    AssertFlash("notification.type", "success").
    // Assert flash data does not exist...
    AssertFlashMissing("error")
```

```php Laravel PHP icon="php" theme={null}
$response->assertInertia(fn (Assert $page) => $page
    // Assert flash data exists...
    ->hasFlash('message')

    // Assert flash data has a specific value...
    ->hasFlash('message', 'Item saved!')

    // Nested values are supported using "dot" notation...
    ->hasFlash('notification.type', 'success')

    // Assert flash data does not exist...
    ->missingFlash('error')
);
```

#### Redirect Responses

The page assertions above only work on rendered Inertia page responses. For redirect responses, follow the redirect with `follow_redirects()` and assert on the resulting Inertia pagethe test client follows redirects automatically, so you may chain `AssertRedirect` and flash assertions directly on the responseyou may use `assertInertiaFlash` and `assertInertiaFlashMissing` directly on the test response to assert against the session's flash data.

```rust Laravel Rust icon="rust" theme={null}
app.post("/users")
    .follow_redirects()
    .await
    .assert_inertia()
    .has_flash("message")
    .flash("message", "User created!")
    .flash("notification.type", "success")
    .missing_flash("error");
```

```go Laravel Go icon="golang" theme={null}
client.Post("/users", nil).
    AssertRedirect("/dashboard").
    AssertFlash("message", "User created!").
    AssertFlash("notification.type", "success").
    AssertFlashMissing("error")
```

```php Laravel PHP icon="php" theme={null}
$response = $this->post('/users');

$response->assertRedirect('/dashboard')
    ->assertInertiaFlash('message')
    ->assertInertiaFlash('message', 'User created!')
    ->assertInertiaFlash('notification.type', 'success')
    ->assertInertiaFlashMissing('error');
```

## Disabling SSR During Tests

Your application may have [SSR enabled](https://inertiajs.com/docs/v3/advanced/server-side-rendering.md) for development and production, but you might not need it during testing. New applications already set `("INERTIA_SSR", "false")` in `src/testing.rs`.New applications already set `"INERTIA_SSR": "false"` in `tests/tests.go`.Set `INERTIA_SSR_ENABLED` to `false` in your `phpunit.xml`.

```rust Laravel Rust icon="rust" src/testing.rs theme={null}
use laravel::foundation::ApplicationBuilder;

pub fn configure() -> ApplicationBuilder {
    crate::configure()
        .for_testing(env!("CARGO_MANIFEST_DIR"))
        .with_envs([
            ("INERTIA_SSR", "false"),
            // ...
        ])
        .refresh_database()
}
```

```go Laravel Go icon="golang" tests/tests.go theme={null}
func New(t testing.TB, with ...laraveltest.Option) *laraveltest.Client {
    with = append([]laraveltest.Option{
        laraveltest.Env(map[string]string{
            "INERTIA_SSR": "false",
            // ...
        }),
        laraveltest.RefreshDatabase,
    }, with...)

    return laraveltest.New(t, bootstrap.Options(), with...)
}
```

```xml Laravel PHP icon="php" phpunit.xml theme={null}
<env name="INERTIA_SSR_ENABLED" value="false" />
```

You may alternatively use the `Inertia::disableSsr()` method in your test base class.

```php Laravel PHP icon="php" theme={null}
use Inertia\Inertia;

abstract class TestCase extends BaseTestCase
{
    protected function setUp(): void
    {
        parent::setUp();

        Inertia::disableSsr();
    }
}
```

A boolean or closure may be passed to disable SSR conditionally. This is typically called from a service provider.

```php Laravel PHP icon="php" theme={null}
// Evaluated immediately...
Inertia::disableSsr(app()->runningUnitTests());

// Evaluated lazily...
Inertia::disableSsr(fn () => app()->runningUnitTests());
```
