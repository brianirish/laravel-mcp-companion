Source: https://laravel.com/inertia/docs/3.x/infinite-scroll.md

# Infinite Scroll

Inertia's infinite scroll feature loads additional pages of content as users scroll, replacing traditional pagination controls. This is great for applications like chat interfaces, social feeds, photo grids, and product listings.

## Sections (34.3 KB full document)

This document is split into addressable verbatim sections (< 35 KB each). The complete unsplit document is available at [full document (34.3 KB)](https://laravel.com/inertia/docs/infinite-scroll/full.md).

### 1. Server-Side (1.6 KB)
Configure paginated data for infinite scrolling using inertia::scroll_with() or inertia::scroll() in Laravel Rust, Laravel Go, and Laravel PHP, supporting paginate(), simple_paginate(), cursor_paginate(), and Eloquent API resources.
Mentions: `server-side`, `paginate`, `cursorpaginate`, `scroll`, `simplepaginate`, `pagination metadata`, `simple paginate`, `cursor paginate`, `inertia`, `props`, `pagination`, `api resources`, `ctx`, `infinite scrolling`, `async`, `func`
Symbols: `inertia::scroll_with()`, `inertia::scroll()`, `inertia.Scroll()`, `simple_paginate`, `cursor_paginate`, `SimplePaginate`, `CursorPaginate`
[Section 1 verbatim](https://laravel.com/inertia/docs/infinite-scroll/sections/1-server-side.md)

### 2. Client-Side (1.4 KB)
Use the InfiniteScroll component in Vue, React, and Svelte to automatically load additional pages via intersection observers, merging new data with existing content instead of replacing it.
Mentions: `client-side`, `infinitescroll`, `observers`, `div`, `script`, `component`, `svelte`, `import`, `vue`, `scroll`, `detect`, `replacing`, `script setup`, `export default`, `props`, `react`
Symbols: `<InfiniteScroll>`
[Section 2 verbatim](https://laravel.com/inertia/docs/infinite-scroll/sections/2-client-side.md)

### 3. Loading Buffer (0.7 KB)
Control early content loading with the buffer prop (in pixels) to trigger requests before reaching the end of content, trading off between user experience and unnecessary loading.
Mentions: `buffer`, `loading`, `infinitescroll`, `eager loading`, `svelte`, `vue`, `begin`, `react`, `javascript`
[Section 3 verbatim](https://laravel.com/inertia/docs/infinite-scroll/sections/3-loading-buffer.md)

### 4. URL Synchronization (0.8 KB)
InfiniteScroll automatically updates browser query string (?page=...) to reflect the most visible page, allowing bookmarking and sharing; disable with preserve-url prop for secondary content.
Mentions: `url synchronization`, `url`, `infinitescroll`, `preserveurl`, `scroll`, `infinite scroll`, `infinite scrolling`, `infinite`, `secondary`, `svelte`, `vue`, `screen`, `query string`, `disable`, `component`, `react`
[Section 4 verbatim](https://laravel.com/inertia/docs/infinite-scroll/sections/4-url-synchronization.md)

### 5. Resetting (2.2 KB)
Reset infinite scroll data to start from the beginning when filters change using router.visit() with the reset visit option to replace instead of merge content.
Mentions: `resetting`, `infinitescroll`, `router.visit`, `results`, `onclick`, `div`, `resetting props`, `router`, `script`, `const`, `admin`, `filter`, `customers`, `svelte`, `import`, `infinite scroll`
[Section 5 verbatim](https://laravel.com/inertia/docs/infinite-scroll/sections/5-resetting.md)

### 6. Loading Direction (1.4 KB)
Control content loading direction with only-next, only-previous, or bidirectional (default) loading using InfiniteScroll props for forward, backward, or both scroll directions.
Mentions: `direction`, `loading`, `infinitescroll`, `onlynext`, `onlyprevious`, `scroll`, `svelte`, `infinite scroll`, `infinite scrolling`, `infinite`, `vue`, `eager loading`, `props`, `component`, `react`, `javascript`
[Section 6 verbatim](https://laravel.com/inertia/docs/infinite-scroll/sections/6-loading-direction.md)

### 7. Reverse Mode (1.3 KB)
Enable reverse mode for chat and timeline interfaces with newest items at bottom, loading older content when scrolling up and auto-scrolling to bottom on initial load (disable with auto-scroll prop).
Mentions: `reverse mode`, `reverse`, `infinitescroll`, `autoscroll`, `svelte`, `vue`, `component`, `false`, `eager loading`, `react`, `javascript`, `interfaces`, `enables`, `disable`, `automatic`, `items`
[Section 7 verbatim](https://laravel.com/inertia/docs/infinite-scroll/sections/7-reverse-mode.md)

### 8. Manual Mode (2.6 KB)
Disable automatic loading and use manual mode with next and previous slots and manualAfter prop to trigger content loads through buttons or switch to manual after a specified page count.
Mentions: `manual mode`, `manual`, `infinitescroll`, `hasmore`, `manualafter`, `slots`, `loading`, `onclick`, `fetch`, `v-if`, `svelte`, `div`, `vue`, `script`, `react`, `customization`
Symbols: `manualAfter`
[Section 8 verbatim](https://laravel.com/inertia/docs/infinite-scroll/sections/8-manual-mode.md)

### 9. Slots (5.3 KB)
Customize loading experience with default, loading, previous, next, and failed slots receiving loading state information and fetch functions; use failedPrevious and failedNext for retry logic.
Subheadings: Default Slot · Loading Slot · Previous and Next Slots · Failed Requests
Mentions: `slots`, `infinitescroll`, `manualmode`, `loadingprevious`, `loadingnext`, `hasmore`, `failedprevious`, `failednext`, `loading states`, `slot`, `loading`, `manual mode`, `network error`, `v-if`, `indicators`, `states`
Symbols: `loadingPrevious`, `loadingNext`, `failedPrevious`, `failedNext`, `hasMore`, `hasPrevious`, `hasNext`, `manualMode`, `autoMode`
[Section 9 verbatim](https://laravel.com/inertia/docs/infinite-scroll/sections/9-slots.md)

### 10. Custom Element (0.7 KB)
Render InfiniteScroll as custom HTML elements using the as prop to change from default div to ul, table, or any other semantic element.
Mentions: `element`, `infinitescroll`, `svelte`, `vue`, `div`, `customize`, `component`, `html`, `react`, `javascript`
Symbols: `InfiniteScroll`
[Section 10 verbatim](https://laravel.com/inertia/docs/infinite-scroll/sections/10-custom-element.md)

### 11. Element Targeting (5.9 KB)
Specify which element contains data items using itemsElement prop and startElement/endElement to handle nested structures like table bodies for proper URL synchronization.
Mentions: `targeting`, `element`, `tableheader`, `tablefooter`, `tablebody`, `infinitescroll`, `itemselement`, `useref`, `startelement`, `endelement`, `selectors`, `url synchronization`, `table`, `observers`, `svelte`, `const`
Symbols: `itemsElement`
[Section 11 verbatim](https://laravel.com/inertia/docs/infinite-scroll/sections/11-element-targeting.md)

### 12. Scroll Containers (3.0 KB)
InfiniteScroll works within any scrollable container automatically, and use page query parameter names for multiple independent infinite scroll instances on the same page.
Subheadings: Multiple Scroll Containers
Mentions: `scroll containers`, `containers`, `scroll`, `infinitescroll`, `paginate`, `overflowy`, `url synchronization`, `results`, `div`, `orderby`, `orders`, `infinite scroll`, `infinite scrolling`, `infinite`, `dashboard`, `inertia`
[Section 12 verbatim](https://laravel.com/inertia/docs/infinite-scroll/sections/12-scroll-containers.md)

### 13. Programmatic Access (1.7 KB)
Trigger loading actions with template refs and exposed methods: fetchNext(), fetchPrevious(), hasNext(), and hasPrevious() for programmatic control.
Mentions: `programmatic access`, `programmatic`, `fetchnext`, `infinitescrollref`, `infinitescroll`, `useref`, `const`, `div`, `script`, `onclick`, `manual`, `import`, `vue`, `svelte`, `react`, `fetch`
Symbols: `fetchNext()`, `fetchPrevious()`, `hasNext()`, `hasPrevious()`
[Section 13 verbatim](https://laravel.com/inertia/docs/infinite-scroll/sections/13-programmatic-access.md)

### 14. Inertia::scroll() Method (5.4 KB)
inertia::scroll() and inertia::scroll_with() configure server-side infinite scrolling with automatic merge behavior and pagination metadata normalization, supporting custom paginators with getCurrentPage() and getItems() methods.
Mentions: `scroll`, `inertia`, `providesscrollmetadata`, `scrollmetadata`, `custompage`, `fractalscrollmetadata`, `custompaginateddata`, `fractalscroll`, `pagination metadata`, `paginate`, `orderby`, `cursorpaginate`, `simplepaginate`, `metadata`, `userresource`, `metadataprovider`
Symbols: `inertia::scroll()`, `inertia::scroll_with()`, `inertia.Scroll()`, `ProvidesScrollMetadata`, `ScrollMetadata() pagination.ScrollMetadata`, `scroll()`
[Section 14 verbatim](https://laravel.com/inertia/docs/infinite-scroll/sections/14-inertiascroll-method.md)
