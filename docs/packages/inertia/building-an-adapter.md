Source: https://laravel.com/inertia/docs/3.x/building-an-adapter.md

# Building an Adapter

Inertia speaks plain HTTP and JSON, so you may bring it to any server-side framework by writing an adapter that implements the [Inertia protocol](https://laravel.com/inertia/docs/the-protocol). Before you start, check the [community adapters](https://laravel.com/inertia/docs/community-adapters) to see whether your framework already has one.

This page outlines how an adapter is structured and which practices to follow, while the protocol specifies every header and field mentioned here.

## The Reference Implementation

The official [Laravel PHP adapter](https://github.com/inertiajs/inertia-laravel) is the reference implementation of the protocol. Where the protocol leaves a choice to the server, follow it unless your framework has a strong reason to differ.

| Concern | Laravel PHP Source |
| :--- | :--- |
| Rendering responses | [`Response.php`](https://github.com/inertiajs/inertia-laravel/blob/3.x/src/Response.php), [`ResponseFactory.php`](https://github.com/inertiajs/inertia-laravel/blob/3.x/src/ResponseFactory.php) |
| Resolving props | [`PropsResolver.php`](https://github.com/inertiajs/inertia-laravel/blob/3.x/src/PropsResolver.php) |
| Middleware | [`Middleware.php`](https://github.com/inertiajs/inertia-laravel/blob/3.x/src/Middleware.php) |
| Root template | [`View/Components/App.php`](https://github.com/inertiajs/inertia-laravel/blob/3.x/src/View/Components/App.php), [`View/Components/Head.php`](https://github.com/inertiajs/inertia-laravel/blob/3.x/src/View/Components/Head.php) |
| Server-side rendering | [`Ssr/HttpGateway.php`](https://github.com/inertiajs/inertia-laravel/blob/3.x/src/Ssr/HttpGateway.php) |
| Testing helpers | [`Testing/AssertableInertia.php`](https://github.com/inertiajs/inertia-laravel/blob/3.x/src/Testing/AssertableInertia.php) |

The adapter's [test suite](https://github.com/inertiajs/inertia-laravel/tree/3.x/tests) covers edge cases that the protocol describes only briefly, so porting the relevant tests is a quick way to confirm that your adapter behaves the same way.

## The Basics

A basic Inertia application needs a render function, a root template helper, and a middleware from your adapter.

The render function accepts a component name and props, builds the [page object](https://laravel.com/inertia/docs/the-protocol#the-page-object), and returns either an [HTML response](https://laravel.com/inertia/docs/the-protocol#html-responses) or an [Inertia response](https://laravel.com/inertia/docs/the-protocol#inertia-responses). A minimal version looks like this.

```php
public function toResponse($request)
{
    $page = [
        'component' => $this->component,
        'props' => array_merge($this->sharedProps, $this->props),
        'url' => $request->getRequestUri(),
        'version' => $this->version,
    ];

    if ($request->header('X-Inertia')) {
        return new JsonResponse($page, 200, ['X-Inertia' => 'true']);
    }

    return view($this->rootView, ['page' => $page]);
}
```

Prop types such as deferred and merge props add their own metadata fields to the page object. You may add those [later](#additional-features).

The root template helper renders the page object script and the root element into the application's layout, like the Laravel adapter's `<x-inertia::app>` and `<x-inertia::head>` Blade components. These helpers also print the output of [server-side rendering](https://laravel.com/inertia/docs/the-protocol#server-side-rendering).

The middleware handles most cross-cutting protocol behavior. The Laravel adapter's [`Middleware::handle()`](https://github.com/inertiajs/inertia-laravel/blob/3.x/src/Middleware.php) method does the following:

- Sets the `Vary: X-Inertia` header on every response.
- Returns a `409` on an [asset version](https://laravel.com/inertia/docs/the-protocol#asset-versioning) mismatch for Inertia `GET` requests.
- Converts a `302` [redirect](https://laravel.com/inertia/docs/the-protocol#redirects) after a `PUT`, `PATCH`, `DELETE`, or `QUERY` request into a `303`.
- Converts a redirect to a URL fragment into an `X-Inertia-Redirect` response.
- Redirects back when a controller returns an empty `200 OK` response.
- Reflashes the session's flash data on redirects and version mismatches.
- Registers [shared data](https://laravel.com/inertia/docs/shared-data), including the [validation errors](https://laravel.com/inertia/docs/the-protocol#validation-errors) from the session.

Your adapter also needs to handle [partial reloads](https://laravel.com/inertia/docs/the-protocol#partial-reloads). Apply the partial reload filters before invoking any prop closures, so excluded props never run their queries.

### Verifying Your Adapter

Unit tests confirm that your adapter emits the right headers and page objects, but not that the official client accepts them. Build a small application with one of the official client-side adapters and check the following:

1. The first page load renders the page component.
2. Clicking a [`<Link>`](https://laravel.com/inertia/docs/links) swaps the component without a full page reload.
3. Submitting a form with invalid data redirects back and shows the validation errors.
4. A [partial reload](https://laravel.com/inertia/docs/partial-reloads) returns only the requested props and the `errors` prop.
5. Changing the asset version makes the next visit reload the full page.

For broader coverage, you may port the controllers of the [demo application](https://laravel.com/inertia/docs/demo-application) to your framework and run its Vue frontend against your adapter. Its pages cover most of the features in this documentation, including forms, prefetching, deferred props, and error handling.

## Additional Features

Once the basics work, you may add any of the following features.

| Feature | Laravel PHP API | Specification |
| :--- | :--- | :--- |
| Optional and deferred props | `Inertia::optional()`, `Inertia::defer()` | [Deferred and optional props](https://laravel.com/inertia/docs/the-protocol#deferred-and-optional-props) |
| Always props | `Inertia::always()` | [Always props](https://laravel.com/inertia/docs/the-protocol#always-props) |
| Rescued deferred props | `Inertia::defer(..., rescue: true)` | [Rescued deferred props](https://laravel.com/inertia/docs/the-protocol#rescued-deferred-props) |
| Merge props | `Inertia::merge()`, `Inertia::deepMerge()` | [Merging props](https://laravel.com/inertia/docs/the-protocol#merging-props) |
| Once props | `Inertia::once()` | [Once props](https://laravel.com/inertia/docs/the-protocol#once-props) |
| Infinite scroll | `Inertia::scroll()` | [Infinite scroll](https://laravel.com/inertia/docs/the-protocol#infinite-scroll) |
| Live props | `Inertia::live()` | [Live props](https://laravel.com/inertia/docs/the-protocol#live-props) |
| External redirects | `Inertia::location()` | [Redirects](https://laravel.com/inertia/docs/the-protocol#redirects) |
| Flash data | `Inertia::flash()` | [The page object](https://laravel.com/inertia/docs/the-protocol#the-page-object) |
| History encryption | `Inertia::encryptHistory()` | [The page object](https://laravel.com/inertia/docs/the-protocol#the-page-object) |
| Server-side rendering | | [Server-side rendering](https://laravel.com/inertia/docs/the-protocol#server-side-rendering) |
| Big integers | `preserveBigIntegers()` | [The page object](https://laravel.com/inertia/docs/the-protocol#the-page-object) |
| Precognition | | [Request headers](https://laravel.com/inertia/docs/the-protocol#request-headers) |
| Testing helpers | `assertInertia()` | [Testing](https://laravel.com/inertia/docs/testing#endpoint-tests) |
| DevTools | | [DevTools protocol](https://laravel.com/inertia/docs/devtools-protocol) |

## Best Practices

### Follow Your Framework's Conventions

Follow your framework's naming, configuration style, and extension points, so a Rails adapter reads like Rails and a Django adapter reads like Django. Keep the concepts close to the Laravel adapter's, such as `render`, `share`, `defer`, and `merge`, so this documentation stays useful to your users.

### Build Both Responses From One Code Path

Build the page object for the HTML document and for the JSON response in one code path. Any difference between the two causes bugs that appear only on the first visit or only after navigation.

### Compose Prop Types

A single prop may be both deferred and mergeable, or once and deferred. Modeling each behavior as an independent flag or trait, rather than as one class per combination, keeps these combinations simple.

### Encode Empty Errors as Objects

Encode the `errors` prop and each error bag as JSON objects, even when they are empty. Languages that use one type for lists and maps, such as PHP, encode an empty one as `[]` by default, but the protocol expects `{}`.

### Render Error Pages Through Inertia

Exceptions such as `404` and `500` errors are often rendered outside your middleware, so they lose shared data. Provide a way to render them as Inertia responses with the middleware's shared data, like Laravel Rust's `HandleInertiaRequests::error_page()` method, Laravel Go's `inertia.Middleware.ErrorPage` field, or Laravel PHP's [`Inertia::handleExceptionsUsing()`](https://laravel.com/inertia/docs/error-handling) method.

### Run Post-Response Work for Client Redirects

A `409` for an external redirect or a fragment redirect is a successful request, because the client completes the navigation. Some frameworks skip post-response work, such as after-response callbacks, for `4xx` statuses, so make sure your adapter still runs it for these responses.

### Document Your Coverage

Users assume that every feature in this documentation works with your adapter. State which Inertia version your adapter targets and which protocol features it implements, and review the [Laravel adapter's releases](https://github.com/inertiajs/inertia-laravel/releases) to keep it current. Once your adapter is ready, you may [list it](https://laravel.com/inertia/docs/community-adapters#listing-your-adapter) on the community adapters page.
