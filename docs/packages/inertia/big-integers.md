Source: https://inertiajs.com/docs/v3/advanced/big-integers.md

# Big Integers

v3.8.0+Laravel Adapter v3.5.0+

Sometimes you may wish to pass integers that exceed JavaScript's safe integer range, such as IDs from a 64-bit database column. JavaScript rounds those values while parsing JSON, so `900719925474099988` reaches your components as `900719925474100000`. Big integer support keeps them exact by delivering them as native `BigInt` values, following the JSON convention [documented on MDN](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/BigInt#use_within_json).

## Enabling Big Integers

Big integer support is disabled by default and is enabled entirely on the server, so there is nothing to configure on the client. You may enable it for every response via `HandleInertiaRequests::configure`by setting `PreserveBigIntegers: true` on `inertia.Middleware`in your `config/inertia.php` file (or through the `INERTIA_PRESERVE_BIG_INTEGERS` environment variable).

```rust Laravel Rust icon="rust" theme={null}
use laravel::inertia;

impl inertia::Middleware for HandleInertiaRequests {
    fn configure(&self, config: inertia::Config) -> inertia::Config {
        config.preserve_big_integers(true)
    }
}
```

```go Laravel Go icon="golang" theme={null}
m.Web.Append(inertia.Middleware{
    PreserveBigIntegers: true,
})
```

```php Laravel PHP icon="php" config/inertia.php theme={null}
'preserve_big_integers' => true,
```

Alternatively, you may enable it for a single response using `preserve_big_integers(true)``inertia.PreserveBigIntegers(r)``preserveBigIntegers()`. This is useful when only a few pages of your application deal with large integers.

```rust Laravel Rust icon="rust" theme={null}
inertia::render("Orders/Show", props! { order })
    .preserve_big_integers(true)
```

```go Laravel Go icon="golang" theme={null}
inertia.PreserveBigIntegers(r)

return inertia.Render("Orders/Show", inertia.Props{
    "order": order,
})
```

```php Laravel PHP icon="php" theme={null}
return Inertia::render('Orders/Show', [
    'order' => $order,
])->preserveBigIntegers();
```

Passing `false` opts a single response out, which is useful once the feature is enabled globally.

```rust Laravel Rust icon="rust" theme={null}
inertia::render("Reports/Index", props! { reports })
    .preserve_big_integers(false)
```

Passing `false` opts a single response out, which is useful once the feature is enabled globally.

```php Laravel PHP icon="php" theme={null}
return Inertia::render('Reports/Index', $props)->preserveBigIntegers(false);
```

## How Values Are Transported

Integers outside the safe range are wrapped in a marker object before the response is encoded. The client turns that marker back into a `BigInt`, so your component receives the exact value.

```rust Laravel Rust icon="rust" theme={null}
inertia::render("Users/Show", props! {
    id => 900719925474099988_i64,
})

// The response carries {"$bigint": "900719925474099988"}
```

```go Laravel Go icon="golang" theme={null}
return inertia.Render("Users/Show", inertia.Props{
    "id": int64(900719925474099988),
})

// The response carries {"$bigint": "900719925474099988"}
```

```php Laravel PHP icon="php" theme={null}
return Inertia::render('Users/Show', [
    'id' => 900719925474099988,
]);

// The response carries {"$bigint": "900719925474099988"}
```

```vue Vue icon="vuejs" theme={null}
<script setup>
defineProps({ id: BigInt });
</script>

<template>
  <p>User {{ id }}</p>
  <!-- User 900719925474099988 -->
</template>
```

```jsx React icon="react" theme={null}
export default function Show({ id }) {
  return <p>User {String(id)}</p>;
  // User 900719925474099988
}
```

```svelte Svelte icon="s" theme={null}
<script>
  let { id } = $props();
</script>

<p>User {id}</p>
<!-- User 900719925474099988 -->
```

Integers within the safe range are left as regular numbers, so only the values that need it become a `BigInt`. The same prop may therefore arrive as a number or a `BigInt`, depending on its value. [Flash data](https://inertiajs.com/docs/v3/data-props/flash-data.md) receives the same treatment as props.

Markers are only revived on pages that enable big integer support, so applications that already send their own `{"$bigint": "..."}` objects continue to receive them as plain objects everywhere else.

## Objects and Classes

Any prop value that implements `serde::Serialize`—including models, structs, maps, and vectors—is inspected for 64-bit integers outside JavaScript's safe range.

Any prop value that encodes to JSON—including models, structs, maps, and slices—is inspected for integers outside JavaScript's safe range.

Arrays, plain objects, Eloquent models, collections, API resources, and values implementing `JsonSerializable` are all inspected for large integers, as are the public properties of your own classes. Built-in PHP classes such as `DateTime`, along with classes extending them, are passed through untouched, since they serialize through their own handlers.

## Submitting Big Integers

A `BigInt` submitted through the router, a form, or [Precognition](https://inertiajs.com/docs/v3/the-basics/forms.md#precognition) is sent as its digits, the same way form data and query strings send numbers. Your controller or handler receives a numeric value, which validation handles as usual.

```js theme={null}
router.post("/orders", { id: props.order.id });
```

```rust Laravel Rust icon="rust" theme={null}
use laravel::prelude::*;

#[laravel::input]
#[validate(authenticated)]
pub struct StoreOrder {
    #[validate(required)]
    pub id: i64,
}

pub async fn store(Valid(input): Valid<StoreOrder>) -> laravel::Result<Redirect> {
    let id: i64 = input.id; // 900719925474099988

    Ok(Redirect::back())
}
```

```go Laravel Go icon="golang" theme={null}
type StoreOrder struct {
    ID int64 `json:"id"`
}

func (f *StoreOrder) Rules() validation.Rules {
    return validation.For(f,
        rule.Field(&f.ID, rule.Required),
    )
}

func Store(r *web.Request) *web.Response {
    form, err := r.Validate[StoreOrder]()
    if err != nil {
        return web.Fail(err)
    }

    id := form.ID // 900719925474099988

    return web.Back()
}
```

```php Laravel PHP icon="php" theme={null}
public function store(Request $request)
{
    $request->validate(['id' => ['required', 'integer']]);

    $request->integer('id'); // 900719925474099988
}
```

The [`useHttp`](https://inertiajs.com/docs/v3/the-basics/http-requests) hook does not handle `BigInt` values, since it is commonly used to call third-party APIs. Convert those values to a string before sending them.

## Testing

Inertia's [testing helpers](https://inertiajs.com/docs/v3/advanced/testing.md#endpoint-tests) turn markers back into integers, so you may assert against the same values you passed to the response.In tests, big integers are encoded as `{"$bigint": "..."}` marker objects in the page payload, so you may assert against the marker with `AssertProp`.Inertia's [testing helpers](https://inertiajs.com/docs/v3/advanced/testing.md#endpoint-tests) turn markers back into integers, so you may assert against the same values you passed to the response.

```rust Laravel Rust icon="rust" theme={null}
let page = app.get("/orders/1").await.assert_inertia();

page.equals("order.id", 900719925474099988_i64);
```

```go Laravel Go icon="golang" theme={null}
client.Get("/orders/1").
    AssertInertia("Orders/Show").
    AssertProp("order.id", map[string]any{"$bigint": "900719925474099988"})
```

```php Laravel PHP icon="php" theme={null}
$response->assertInertia(fn (Assert $page) => $page
    ->where('order.id', 900719925474099988)
);

$response->inertiaProps('order.id'); // 900719925474099988
```
