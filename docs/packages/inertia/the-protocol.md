Source: https://laravel.com/inertia/docs/3.x/the-protocol.md

# The Protocol

This page specifies the Inertia protocol, which defines the requests and responses exchanged between the Inertia client and your server. The [how it works](https://laravel.com/inertia/docs/how-it-works) page gives a high-level overview.

The protocol is framework-agnostic, so any backend that speaks HTTP may implement it. The official Laravel adapters (for Laravel Rust, Laravel Go, and Laravel PHP) are the reference implementations, and the requests and responses on this page show their output. Placeholders such as `...` and comments shorten the longer examples. The [building an adapter](https://laravel.com/inertia/docs/building-an-adapter) guide explains how to structure an implementation around this specification.

## Sections (38.2 KB full document)

This document is split into addressable verbatim sections (< 35 KB each). The complete unsplit document is available at [full document (38.2 KB)](https://laravel.com/inertia/docs/the-protocol/full.md).

### 1. Request Lifecycle Diagram (0.8 KB)
First visits return HTML with the page object in a script tag, while subsequent Inertia requests use XHR with X-Inertia headers to fetch JSON and swap components without full-page reloads.
Mentions: `request lifecycle`, `lifecycle`, `sequence diagram`, `page object`, `xhr requests`, `full-page navigation`, `skeleton`, `client`, `inertia`, `ssr`, `xhr`, `html`, `markup`, `page component`, `json`, `object`
[Section 1 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/1-request-lifecycle-diagram.md)

### 2. HTML Responses (1.9 KB)
Initial requests receive complete HTML documents with CSS, JavaScript, and a JSON-encoded page object in a script tag that the client uses to boot and render the first component.
Mentions: `html`, `responses`, `page object`, `html entity escaping`, `json parsing`, `initial page`, `script`, `div`, `full-page navigation`, `attribute`, `document`, `escaping`, `encoding`, `client-side`, `inertia`, `parsing`
[Section 2 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/2-html-responses.md)

### 3. Inertia Responses (1.0 KB)
Inertia requests detected by the X-Inertia header return the page object as JSON instead of HTML, containing component name, props, URL, asset version, and control flags.
Mentions: `inertia responses`, `inertia`, `responses`, `full-page visit`, `xmlhttprequest`, `encrypt history`, `full-page navigation`, `header`, `page object`, `boots`, `xhr`, `content-type`, `event`, `document`, `detects`, `props`
[Section 3 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/3-inertia-responses.md)

### 4. How the Client Handles Responses (1.4 KB)
Client handles Inertia responses by applying the page object, processes 409 conflicts with location or redirect headers for navigation, and fires exception events for other response types.
Mentions: `client`, `responses`, `window.location`, `redirect`, `exception`, `inertia`, `redirects`, `event`, `asset version`, `page object`, `canceling`, `request headers`, `asset`, `error page`, `listener`, `therefore`
Symbols: `X-Inertia: true`, `GET`
[Section 4 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/4-how-the-client-handles-responses.md)

### 5. Request Headers (2.5 KB)
Inertia requests include X-Inertia, X-Requested-With, X-Inertia-Version, partial reload headers, reset, error bag, infinite scroll, socket ID, and once-props headers.
Mentions: `request headers`, `headers`, `comma-separated`, `xmlhttprequest`, `xsrf token`, `same-origin`, `precognition validation`, `precognition`, `partial reload`, `partial`, `prefetch`, `props`, `string`, `live props`, `client sends`, `error bag`
Symbols: `XMLHttpRequest`, `GET`
[Section 5 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/5-request-headers.md)

### 6. Response Headers (1.3 KB)
Inertia responses set X-Inertia, Vary, and on 409 conflicts include X-Inertia-Location, X-Inertia-Redirect, and X-Inertia-Version headers.
Mentions: `response headers`, `headers`, `redirect`, `precognition`, `inertia json`, `window.location`, `precognition validation`, `asset version`, `json response`, `validation responses`, `inertia`, `full-page navigation`, `asset`, `string`, `url`, `validation`
Symbols: `GET`
[Section 6 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/6-response-headers.md)

### 7. The Page Object (3.6 KB)
Page object contains component name, props, URL, version, and optional fields for history encryption, big integers, deferred, once, live, flash data, and merge/scroll metadata.
Mentions: `page object`, `object`, `prop`, `preserve big integers`, `integers outside`, `javascript safe`, `safe range`, `preserve fragment`, `redirect`, `prepend props`, `expires at`, `refresh`, `props`, `asset version`, `encrypt history`, `infinite scroll pagination`
Symbols: `encryptHistory`, `clearHistory`, `preserveBigIntegers`, `BigInt`, `preserveFragment`, `mergeProps`, `prependProps`, `deepMergeProps`, `matchPropsOn`, `scrollProps`
[Section 7 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/7-the-page-object.md)

### 8. Prop Evaluation Model (4.4 KB)
Props resolve based on categories (regular, always, optional, deferred) with different rules for full visits versus partial reloads, emitting metadata fields conditionally.
Subheadings: Always Props · Composing Categories
Mentions: `prop evaluation`, `prop`, `evaluation`, `model`, `deferredprops`, `merge`, `deepmergeprops`, `prepend props`, `matchpropson`, `scrollprops`, `liveprops`, `rescuedprops`, `always props`, `merge props`, `partial reload`, `deep merge`
Symbols: `deferredProps`, `mergeProps`, `deepMergeProps`, `prependProps`, `matchPropsOn`, `onceProps`, `scrollProps`, `liveProps`, `rescuedProps`
[Section 8 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/8-prop-evaluation-model.md)

### 9. Partial Reloads (2.4 KB)
Partial reloads via X-Inertia-Partial-Component and X-Inertia-Partial-Data/Except headers request subsets of props on same-component revisits, with reset header support for pagination.
Subheadings: Resetting Props
Mentions: `partial reloads`, `partial`, `xmlhttprequest`, `scrollprops`, `nested prop`, `props`, `page component`, `partial reload`, `resetting props`, `client sends`, `component`, `scroll`, `events`, `lists`, `client-side`, `covers`
Symbols: `scrollProps[path].reset`
[Section 9 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/9-partial-reloads.md)

### 10. Deferred and Optional Props (1.6 KB)
Deferred props load in follow-up partial reloads grouped by request group with deferredProps metadata, while optional props are never announced and only resolve on explicit partial reload requests.
Subheadings: Rescued Deferred Props
Mentions: `optional props`, `deferred`, `props`, `optional`, `deferredprops`, `rescuedprops`, `relatedposts`, `deferred component`, `deferred props`, `partial reload`, `client sends`, `partial`, `client`, `component`, `analytics`, `error handling`
Symbols: `deferredProps`, `rescuedProps`
[Section 10 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/10-deferred-and-optional-props.md)

### 11. Merging Props (1.8 KB)
Merge props combine new data with existing page data via mergeProps, prependProps, or deepMergeProps labels, with matchPropsOn identifying fields for item-level updates.
Subheadings: Matching Items
Mentions: `merging props`, `merging`, `props`, `prepend props`, `deepmergeprops`, `matchpropson`, `matching items`, `merge props`, `proppath`, `deep merge`, `client`, `prepend`, `item`, `matching`, `notifications`, `page object`
Symbols: `mergeProps`, `prependProps`, `deepMergeProps`, `matchPropsOn`
[Section 11 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/11-merging-props.md)

### 12. Once Props (2.4 KB)
Once props resolve on first use and client reuses them across pages until expiry, tracked via onceProps object with prop name and expiresAt timestamp.
Subheadings: Force-Fresh and Partial Reloads
Mentions: `once props`, `props`, `expires at`, `xmlhttprequest`, `custom keys`, `expiry`, `client sends`, `partial`, `partial reloads`, `client`, `page object`, `lists`, `null`, `partial reload`, `component`, `content-type`
Symbols: `onceProps`, `expiresAt`
[Section 12 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/12-once-props.md)

### 13. Live Props (1.4 KB)
Live props refresh on broadcast events via liveProps metadata listing channels, events, and optional throttle in milliseconds, supporting inline payload updates and socket ID skipping.
Mentions: `live props`, `props`, `liveprops`, `broadcast`, `event`, `client`, `listen`, `orderupdated`, `events`, `page object`, `partial reload`, `keyed`, `connection`, `listeners`, `partial`, `channels`
Symbols: `liveProps`, `__inertia.props`
[Section 13 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/13-live-props.md)

### 14. Infinite Scroll (1.2 KB)
Infinite scroll builds on merge props with scrollProps metadata containing pageName, pagination state, and reset flag for handling pagination across appended or prepended data.
Mentions: `infinite scroll`, `scroll`, `infinite scrolling`, `infinite`, `scrollprops`, `merge props`, `previous page`, `pagination`, `merging props`, `page object`, `props`, `merging`, `client`, `path`, `component`, `builds`
Symbols: `scrollProps`, `scrollProps[path].reset`
[Section 14 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/14-infinite-scroll.md)

### 15. Asset Versioning (1.6 KB)
Asset version field identifies when site assets change, sending 409 Conflict with X-Inertia-Location and new version on mismatch, triggering full-page or background reload handling.
Mentions: `versioning`, `asset versioning`, `asset`, `redirect`, `site assets`, `full-page visit`, `xmlhttprequest`, `background requests`, `redirect route`, `client sends`, `full-page navigation`, `client`, `assets`, `header`, `page object`, `holds`
Symbols: `GET`
[Section 15 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/15-asset-versioning.md)

### 16. Redirects (1.0 KB)
HTTP redirects convert POST/PUT/PATCH/DELETE 302s to 303 See Other, return 409 for external redirects with X-Inertia-Location, and 409 for fragment redirects with X-Inertia-Redirect.
Mentions: `redirects`, `redirect`, `inertia request headers`, `window.location`, `preserve fragment`, `prefetch requests`, `inertia`, `server-side`, `page object`, `url`, `inertia app`, `xhr`, `prefetch`, `request headers`, `header`, `client`
Symbols: `PUT`, `PATCH`, `DELETE`, `QUERY`, `GET`, `preserveFragment`
[Section 16 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/16-redirects.md)

### 17. Validation Errors (1.1 KB)
Validation errors appear in errors prop as single messages or arrays keyed by field, with error bag header support for multiple forms and Laravel middleware handling.
Mentions: `validation errors`, `error`, `validation`, `bags`, `error bags`, `error bag`, `adapters`, `header`, `receives`, `page object`, `inertia`, `overrides`, `client`, `rendered`, `therefore`, `object`
[Section 17 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/17-validation-errors.md)

### 18. HTTP Status Codes (2.4 KB)
Inertia uses 200 for success, 302/303 for redirects, 409 for version/redirect conflicts, 204 for precognition validation pass, and 422 for validation failures.
Mentions: `http status codes`, `status codes`, `status`, `http`, `redirect`, `status code`, `inertia json`, `redirects`, `statuscode`, `asset version`, `asset versioning`, `validation`, `inertia`, `description`, `asset`, `responses`
Symbols: `PUT`, `PATCH`, `DELETE`, `QUERY`, `GET`
[Section 18 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/18-http-status-codes.md)

### 19. Server-Side Rendering (3.7 KB)
SSR adapter POSTs page object to Node SSR server which returns rendered markup and head elements, with error responses reporting browser-api, component-resolution, or render issues.
Mentions: `ssr`, `server-side`, `rendering`, `ssr server`, `browserapi`, `sourcelocation`, `process runs`, `dev server`, `referenceerror`, `page object`, `markup`, `template variables`, `ssrrenderfailed`, `laravel head`, `document`, `content-type`
Symbols: `POST`, `{{ inertia_head }}`, `<x-inertia::head>`, `<x-inertia::app>`, `GET`, `inertia:stop-ssr`, `sourceLocation`, `browserApi`, `inertia.ssr.throw_on_error`, `SsrRenderFailed`
[Section 19 verbatim](https://laravel.com/inertia/docs/the-protocol/sections/19-server-side-rendering.md)
