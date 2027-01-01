Source: https://laravel.com/inertia/docs/3.x/big-integers.md

# Big Integers

`v3.8.0+` `Laravel Adapter v3.5.0+`

Sometimes you may wish to pass integers that exceed JavaScript's safe integer range, such as IDs from a 64-bit database column. JavaScript rounds those values while parsing JSON, so `900719925474099988` reaches your components as `900719925474100000`. Big integer support keeps them exact by delivering them as native `BigInt` values, following the JSON convention [documented on MDN](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/BigInt#use_within_json).

## Enabling Big Integers

Big integer support is disabled by default and is enabled entirely on the server, so there is nothing to configure on the client. You may enable it for every response via `HandleInertiaRequests::configure` / by setting `PreserveBigIntegers: true` on `inertia.Middleware` / in your `config/inertia.php` file (or through the `INERTIA_PRESERVE_BIG_INTEGERS` environment variable).

**Laravel Rust**

```rust
use laravel::inertia;

impl inertia::Middleware for HandleInertiaRequests {
    fn configure(&self, config: inertia::Config) -> inertia::Config {
        config.preserve_big_integers(true)
    }
}
```

**Laravel Go**

```go
m.Web.Append(inertia.Middleware{
    PreserveBigIntegers: true,
})
```

**Laravel PHP** (`config/inertia.php`)

```php
'preserve_big_integers' => true,
```

Alternatively, you may enable it for a single response using `preserve_big_integers(true)` / `inertia.PreserveBigIntegers(r)` / `preserveBigIntegers()`. This is useful when only a few pages of your application deal with large integers.

**Laravel Rust**

```rust
inertia::render("Orders/Show", props! { order })
    .preserve_big_integers(true)
```

**Laravel Go**

```go
inertia.PreserveBigIntegers(r)

return inertia.Render("Orders/Show", inertia.Props{
    "order": order,
})
```

**Laravel PHP**

```php
return Inertia::render('Orders/Show', [
    'order' => $order,
])->preserveBigIntegers();
```

**Laravel Rust:**

Passing `false` opts a single response out, which is useful once the feature is enabled globally.

```rust Laravel Rust icon="rust"
inertia::render("Reports/Index", props! { reports })
    .preserve_big_integers(false)
```

**Laravel PHP:**

Passing `false` opts a single response out, which is useful once the feature is enabled globally.

```php Laravel PHP icon="php"
return Inertia::render('Reports/Index', $props)->preserveBigIntegers(false);
```

## How Values Are Transported

Integers outside the safe range are wrapped in a marker object before the response is encoded. The client turns that marker back into a `BigInt`, so your component receives the exact value.

**Laravel Rust**

```rust
inertia::render("Users/Show", props! {
    id => 900719925474099988_i64,
})

// The response carries {"$bigint": "900719925474099988"}
```

**Laravel Go**

```go
return inertia.Render("Users/Show", inertia.Props{
    "id": int64(900719925474099988),
})

// The response carries {"$bigint": "900719925474099988"}
```

**Laravel PHP**

```php
return Inertia::render('Users/Show', [
    'id' => 900719925474099988,
]);

// The response carries {"$bigint": "900719925474099988"}
```

**Vue**

```vue
<script setup>
defineProps({ id: BigInt });
</script>

<template>
  <p>User {{ id }}</p>
  <!-- User 900719925474099988 -->
</template>
```

**React**

```jsx
export default function Show({ id }) {
  return <p>User {String(id)}</p>;
  // User 900719925474099988
}
```

**Svelte**

```svelte
<script>
  let { id } = $props();
</script>

<p>User {id}</p>
<!-- User 900719925474099988 -->
```

Integers within the safe range are left as regular numbers, so only the values that need it become a `BigInt`. The same prop may therefore arrive as a number or a `BigInt`, depending on its value. [Flash data](https://laravel.com/inertia/docs/flash-data) receives the same treatment as props.

Markers are only revived on pages that enable big integer support, so applications that already send their own `{"$bigint": "..."}` objects continue to receive them as plain objects everywhere else.

## Objects and Classes

**Laravel Rust:**

Any prop value that implements `serde::Serialize`—including models, structs, maps, and vectors—is inspected for 64-bit integers outside JavaScript's safe range.

**Laravel Go:**

Any prop value that encodes to JSON—including models, structs, maps, and slices—is inspected for integers outside JavaScript's safe range.

**Laravel PHP:**

Arrays, plain objects, Eloquent models, collections, API resources, and values implementing `JsonSerializable` are all inspected for large integers, as are the public properties of your own classes. Built-in PHP classes such as `DateTime`, along with classes extending them, are passed through untouched, since they serialize through their own handlers.

## Submitting Big Integers

A `BigInt` submitted through the router, a form, or [Precognition](https://laravel.com/inertia/docs/forms#precognition) is sent as its digits, the same way form data and query strings send numbers. Your controller or handler receives a numeric value, which validation handles as usual.

```js
router.post("/orders", { id: props.order.id });
```

**Laravel Rust**

```rust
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

**Laravel Go**

```go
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

**Laravel PHP**

```php
public function store(Request $request)
{
    $request->validate(['id' => ['required', 'integer']]);

    $request->integer('id'); // 900719925474099988
}
```

The [`useHttp`](https://laravel.com/inertia/docs/http-requests) hook does not handle `BigInt` values, since it is commonly used to call third-party APIs. Convert those values to a string before sending them.

## Testing

Inertia's [testing helpers](https://laravel.com/inertia/docs/testing#endpoint-tests) turn markers back into integers, so you may assert against the same values you passed to the response. / In tests, big integers are encoded as `{"$bigint": "..."}` marker objects in the page payload, so you may assert against the marker with `AssertProp`. / Inertia's [testing helpers](https://laravel.com/inertia/docs/testing#endpoint-tests) turn markers back into integers, so you may assert against the same values you passed to the response.

**Laravel Rust**

```rust
let page = app.get("/orders/1").await.assert_inertia();

page.equals("order.id", 900719925474099988_i64);
```

**Laravel Go**

```go
client.Get("/orders/1").
    AssertInertia("Orders/Show").
    AssertProp("order.id", map[string]any{"$bigint": "900719925474099988"})
```

**Laravel PHP**

```php
$response->assertInertia(fn (Assert $page) => $page
    ->where('order.id', 900719925474099988)
);

$response->inertiaProps('order.id'); // 900719925474099988
```
