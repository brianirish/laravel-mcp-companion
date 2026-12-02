Source: https://inertiajs.com/docs/v3/security/history-encryption.md

# History Encryption

Imagine a scenario where your user is authenticated, browses privileged information on your site, then logs out. If they press the back button, they can still see the privileged information that is stored in the window's history state. This is a security risk. To prevent this, Inertia.js provides a history encryption feature.

## How It Works

When you instruct Inertia to encrypt your app's history, it uses the browser's built-in [`Crypto` API](https://developer.mozilla.org/en-US/docs/Web/API/Crypto) to encrypt the current page's data before pushing it to the history state. We store the corresponding key in the browser's session storage. When the user navigates back to a page, we decrypt the data using the key stored in the session storage.

Once you instruct Inertia to clear your history state, it clears the existing key from session storage and generates a new one. If it attempts to decrypt the history state with the new key, it will fail and Inertia will make a fresh request back to your server for the page data.

History encryption relies on `window.crypto.subtle` which is only available in secure environments (sites with SSL enabled).

## Opting in

History encryption is an opt-in feature. There are several methods for enabling it:

### Global Encryption

If you'd like to enable history encryption globally, set the `inertia.history.encrypt` configuration value to `true`call `config.encrypt_history(true)` in `HandleInertiaRequests::configure`.

```php Laravel PHP icon="php" config/inertia.php theme={null}
'history' => [
    'encrypt' => true,
],
```

```rust Laravel Rust icon="rust" theme={null}
use laravel::inertia;

impl inertia::Middleware for HandleInertiaRequests {
    fn configure(&self, config: inertia::Config) -> inertia::Config {
        config.encrypt_history(true)
    }
}
```

You are able to opt out of encryption on specific pages by passing `false` to `Inertia::encryptHistory()`calling `inertia::encrypt_history(false)?` or chaining `.encrypt_history(false)` onto `inertia::render()`.

```php Laravel PHP icon="php" theme={null}
Inertia::encryptHistory(false);
```

```rust Laravel Rust icon="rust" theme={null}
inertia::render("Dashboard", ()).encrypt_history(false)
```

### Per-request Encryption

To encrypt the history of an individual request, call `Inertia::encryptHistory()` before returning the responsecall `inertia::encrypt_history(true)?` or chain `.encrypt_history(true)` onto `inertia::render()`.

```php Laravel PHP icon="php" theme={null}
Inertia::encryptHistory();
```

```rust Laravel Rust icon="rust" theme={null}
inertia::render("Billing/Invoices", props! { invoices }).encrypt_history(true)
```

### Encrypt Middleware

To encrypt a group of routes, you may use Inertia's included `EncryptHistory` middleware.

```php Laravel PHP icon="php" theme={null}
Route::middleware([Inertia\Middleware\EncryptHistory::class])->get('/', function() {
    //
});

Route::middleware(['inertia::encrypt'])->get('/', function() {
    //
});
```

In Laravel Rust, you can enable history encryption globally in `HandleInertiaRequests::configure` and opt out on specific pages with `.encrypt_history(false)`, or enable it per-request with `.encrypt_history(true)`.

## Clearing History

To clear the history state, call `Inertia::clearHistory()``inertia::clear_history()?` before returning the response.

```php Laravel PHP icon="php" theme={null}
Inertia::clearHistory();
```

```rust Laravel Rust icon="rust" theme={null}
use laravel::inertia;
use laravel::prelude::*;

pub async fn logout() -> laravel::Result<Redirect> {
    inertia::clear_history()?;

    Ok(Redirect::to("/"))
}
```

Once the response has rendered on the client, the encryption key will be rotated, rendering the previous history state unreadable.

You can also clear history on the client side by calling `router.clearHistory()`.
