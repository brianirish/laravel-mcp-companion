Source: https://laravel.com/inertia/docs/3.x/infinite-scroll.md

# Infinite Scroll

Inertia's infinite scroll feature loads additional pages of content as users scroll, replacing traditional pagination controls. This is great for applications like chat interfaces, social feeds, photo grids, and product listings.

## Sections (32.3 KB full document)

This document is split into addressable verbatim sections (< 35 KB each). The complete unsplit document is available at [full document (32.3 KB)](/inertia/docs/infinite-scroll/full.md).

### 1. Server-Side (1.6 KB)
Configure paginated data for infinite scrolling using inertia::scroll_with() or inertia::scroll() in Laravel Rust, Go, or PHP with support for paginate, simple_paginate, and cursor_paginate methods and Eloquent API resources.
Mentions: `server-side`, `paginate`, `cursorpaginate`, `scroll`, `simplepaginate`, `pagination metadata`, `cursor paginate`, `inertia`, `props`, `pagination`, `api resources`, `ctx`, `infinite scrolling`, `infinite`, `async`, `func`
Symbols: `inertia::scroll_with()`, `inertia::scroll()`, `inertia.Scroll()`, `simple_paginate`, `cursor_paginate`, `SimplePaginate`, `CursorPaginate`
[Section 1 verbatim](/inertia/docs/infinite-scroll/sections/1-server-side.md)

### 2. Client-Side (1.4 KB)
Use the InfiniteScroll component in Vue, React, or Svelte with a data prop specifying the paginated data key; it automatically detects scroll position via intersection observers and merges new content instead of replacing it.
Mentions: `client-side`, `infinitescroll`, `div`, `observers`, `script`, `component`, `import`, `svelte`, `vue`, `replacing`, `scroll`, `detect`, `script setup`, `export default`, `props`, `react`
Symbols: `<InfiniteScroll>`
[Section 2 verbatim](/inertia/docs/infinite-scroll/sections/2-client-side.md)

### 3. Loading Buffer (0.7 KB)
Control early loading with the buffer prop (in pixels) to trigger content fetching before reaching the end of current content, enabling preemptive loading at specified distances.
Mentions: `buffer`, `loading`, `infinitescroll`, `eager loading`, `svelte`, `vue`, `begin`, `react`, `javascript`
[Section 3 verbatim](/inertia/docs/infinite-scroll/sections/3-loading-buffer.md)

### 4. URL Synchronization (0.8 KB)
InfiniteScroll updates the browser URL query string (?page=...) to reflect the most visible page as users scroll, allowing bookmarking and sharing; disable with preserve-url prop for secondary content.
Mentions: `url synchronization`, `url`, `infinitescroll`, `preserveurl`, `scroll`, `infinite scroll`, `infinite scrolling`, `infinite`, `secondary`, `svelte`, `vue`, `screen`, `query string`, `disable`, `component`, `react`
[Section 4 verbatim](/inertia/docs/infinite-scroll/sections/4-url-synchronization.md)

### 5. Resetting (2.2 KB)
Use the reset visit option with router.visit() to clear infinite scroll data when filters change, ensuring new results replace existing content instead of merging with it.
Mentions: `resetting`, `infinitescroll`, `router.visit`, `results`, `onclick`, `div`, `resetting props`, `router`, `script`, `const`, `admin`, `customers`, `filter`, `import`, `svelte`, `infinite scroll`
[Section 5 verbatim](/inertia/docs/infinite-scroll/sections/5-resetting.md)

### 6. Loading Direction (1.4 KB)
Control content loading direction with only-next, only-previous props, or default bidirectional loading when scrolling near start or end of content.
Mentions: `direction`, `loading`, `infinitescroll`, `onlynext`, `onlyprevious`, `scroll`, `svelte`, `infinite scroll`, `infinite scrolling`, `infinite`, `vue`, `eager loading`, `props`, `component`, `react`, `javascript`
[Section 6 verbatim](/inertia/docs/infinite-scroll/sections/6-loading-direction.md)

### 7. Reverse Mode (1.3 KB)
Enable reverse mode for chat and timeline interfaces with newest items at bottom; flips loading directions so scrolling up loads older content and includes auto-scroll-to-bottom on initial load.
Mentions: `reverse mode`, `reverse`, `infinitescroll`, `autoscroll`, `svelte`, `vue`, `false`, `component`, `eager loading`, `react`, `javascript`, `interfaces`, `enables`, `disable`, `automatic`, `items`
[Section 7 verbatim](/inertia/docs/infinite-scroll/sections/7-reverse-mode.md)

### 8. Manual Mode (2.6 KB)
Disable automatic scrolling with manual mode and control content loading through next and previous slots; optionally auto-switch to manual mode after a specified number of pages with manualAfter prop.
Mentions: `manual mode`, `manual`, `infinitescroll`, `hasmore`, `manualafter`, `slots`, `loading`, `onclick`, `v-if`, `fetch`, `div`, `svelte`, `vue`, `script`, `react`, `customization`
Symbols: `manualAfter`
[Section 8 verbatim](/inertia/docs/infinite-scroll/sections/8-manual-mode.md)

### 9. Slots (3.3 KB)
InfiniteScroll provides default, loading, previous, and next slots with access to loading state properties (loading, loadingPrevious, loadingNext, fetch, hasMore, hasPrevious, hasNext, manualMode, autoMode).
Subheadings: Default Slot · Loading Slot · Previous and Next Slots
Mentions: `slots`, `manualmode`, `infinitescroll`, `loadingprevious`, `loadingnext`, `hasmore`, `loading states`, `slot`, `manual mode`, `loading`, `indicators`, `states`, `v-if`, `loading indicator`, `svelte`, `vue`
Symbols: `loadingPrevious`, `loadingNext`, `hasMore`, `hasPrevious`, `hasNext`, `manualMode`, `autoMode`
[Section 9 verbatim](/inertia/docs/infinite-scroll/sections/9-slots.md)

### 10. Custom Element (0.7 KB)
Customize the root HTML element rendered by InfiniteScroll using the as prop, changing from default div to ul, table, or any other HTML element.
Mentions: `element`, `infinitescroll`, `svelte`, `vue`, `div`, `customize`, `html`, `component`, `react`, `javascript`
Symbols: `InfiniteScroll`
[Section 10 verbatim](/inertia/docs/infinite-scroll/sections/10-custom-element.md)

### 11. Element Targeting (5.9 KB)
Use itemsElement, startElement, and endElement props to target specific container elements when data items are not direct children, supporting table structures and custom layouts.
Mentions: `targeting`, `element`, `tableheader`, `tablefooter`, `tablebody`, `infinitescroll`, `itemselement`, `useref`, `startelement`, `endelement`, `selectors`, `url synchronization`, `table`, `svelte`, `const`, `vue`
Symbols: `itemsElement`
[Section 11 verbatim](/inertia/docs/infinite-scroll/sections/11-element-targeting.md)

### 12. Scroll Containers (3.0 KB)
InfiniteScroll works within any scrollable container, automatically detecting custom scroll parents; use pageName parameter with multiple paginators to maintain independent pagination state with URLs like ?users=2&orders=3.
Subheadings: Multiple Scroll Containers
Mentions: `scroll containers`, `containers`, `scroll`, `infinitescroll`, `paginate`, `overflowy`, `url synchronization`, `results`, `div`, `orderby`, `orders`, `infinite scroll`, `infinite scrolling`, `infinite`, `dashboard`, `inertia`
[Section 12 verbatim](/inertia/docs/infinite-scroll/sections/12-scroll-containers.md)

### 13. Programmatic Access (1.7 KB)
Access InfiniteScroll methods (fetchNext, fetchPrevious, hasNext, hasPrevious) via template refs in Vue, useRef in React, or bind:this in Svelte for programmatic content loading control.
Mentions: `programmatic access`, `programmatic`, `fetchnext`, `infinitescrollref`, `infinitescroll`, `useref`, `const`, `div`, `script`, `onclick`, `manual`, `import`, `vue`, `svelte`, `react`, `javascript`
Symbols: `fetchNext()`, `fetchPrevious()`, `hasNext()`, `hasPrevious()`
[Section 13 verbatim](/inertia/docs/infinite-scroll/sections/13-programmatic-access.md)

### 14. Inertia::scroll() Method (5.4 KB)
Inertia::scroll() and inertia::scroll_with() configure server-side infinite scrolling in Laravel Rust, Go, and PHP, handling proper data merging and pagination metadata normalization; supports custom paginators via ScrollMetadata interface.
Mentions: `scroll`, `inertia`, `providesscrollmetadata`, `scrollmetadata`, `custompage`, `fractalscrollmetadata`, `custompaginateddata`, `fractalscroll`, `pagination metadata`, `paginate`, `orderby`, `cursorpaginate`, `simplepaginate`, `metadata`, `userresource`, `metadataprovider`
Symbols: `inertia::scroll()`, `inertia::scroll_with()`, `inertia.Scroll()`, `ProvidesScrollMetadata`, `ScrollMetadata() pagination.ScrollMetadata`, `scroll()`
[Section 14 verbatim](/inertia/docs/infinite-scroll/sections/14-inertiascroll-method.md)
