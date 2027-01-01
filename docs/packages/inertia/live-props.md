Source: https://laravel.com/inertia/docs/3.x/live-props.md

# Live Props

Sometimes you may wish to keep a prop in sync with your server without any user interaction. Live props listen for your broadcast events and refresh the props those events affect, making them ideal for order statuses, unread counts, or dashboard metrics.

Live props are refreshed using [partial reloads](https://laravel.com/inertia/docs/partial-reloads), so the client receives whatever your controller returns at that moment. Events may also [carry the new values](#broadcasting-values) themselves.

## Creating Live Props

To create a live prop, chain `.live(inertia::on(&event)?)` onto a prop / use `inertia.Live()` or chain `.Live(event)` onto a prop / use `Inertia::live()`, passing the broadcast event that should refresh it.

**Laravel Rust**

```rust
use laravel::inertia::{self, Page, props};
use laravel::prelude::*;

use crate::events::OrderUpdated;
use crate::models::Order;

pub async fn show(Params(order_id): Params<i64>) -> laravel::Result<Page> {
    Ok(inertia::render("Orders/Show", props! {
        order => inertia::lazy(async move || Order::find(order_id).await)
            .live(inertia::on(&OrderUpdated { order_id })?),
    }))
}
```

**Laravel Go**

```go
package orders

import (
	"context"

	"go.laravel.com/inertia"
	"go.laravel.com/model"
	"go.laravel.com/web"

	"app/events"
	"app/models"
)

func Show(r *web.Request) *web.Response {
	id, err := r.PathInt("order")
	if err != nil {
		return web.Fail(err)
	}

	return inertia.Render("Orders/Show", inertia.Props{
		"order": inertia.Lazy(func(ctx context.Context) (models.Order, error) {
			return model.Find[models.Order](ctx, id)
		}).Live(events.OrderUpdated{OrderID: id}),
	})
}
```

**Laravel PHP**

```php
use App\Events\OrderUpdated;

return Inertia::render('Orders/Show', [
    'order' => Inertia::live(fn () => $order, on: new OrderUpdated($order)),
]);
```

Inertia reads the channels from the event's `broadcast_on()` / `BroadcastOn()` / `broadcastOn()` method, and the client reloads the `order` prop whenever the event is broadcast.

Live props may be combined with [deferred](https://laravel.com/inertia/docs/deferred-props), [once](https://laravel.com/inertia/docs/once-props), [optional](https://laravel.com/inertia/docs/partial-reloads#lazy-data-evaluation), and always props. An optional live prop is only refreshed after the page has loaded it. [Merge props](https://laravel.com/inertia/docs/merging-props) may not be live.

**Laravel Rust**

```rust
Ok(inertia::render("Orders/Show", props! {
    metrics => inertia::defer(async move || order.metrics().await)
        .live(inertia::on(&OrderUpdated { order_id })?),
}))
```

**Laravel Go**

```go
return inertia.Render("Orders/Show", inertia.Props{
	"metrics": inertia.Defer(func(ctx context.Context) (OrderMetrics, error) {
		return loadOrderMetrics(ctx, id)
	}).Live(events.OrderUpdated{OrderID: id}),
})
```

**Laravel PHP**

```php
return Inertia::render('Orders/Show', [
    'metrics' => Inertia::defer(fn () => $order->metrics())->live(on: new OrderUpdated($order)),
]);
```

## Client Setup

Live props receive events through a transport, which you pass to the `live` option of `createInertiaApp()`. Inertia includes transports for [Laravel Echo](https://laravel.com/docs/broadcasting#client-side-installation), `pusher-js`, and Action Cable, and subscribes and unsubscribes automatically as the user navigates.

### Echo

Configure Echo as usual, then pass the `echo()` transport.

**Vue**

```js
import { createInertiaApp } from "@inertiajs/vue3";
import { echo } from "@inertiajs/vue3/echo";
import { configureEcho } from "@laravel/echo-vue";

configureEcho({ broadcaster: "reverb" });

createInertiaApp({
  live: echo(),
  // ...
});
```

**React**

```js
import { createInertiaApp } from "@inertiajs/react";
import { echo } from "@inertiajs/react/echo";
import { configureEcho } from "@laravel/echo-react";

configureEcho({ broadcaster: "reverb" });

createInertiaApp({
  live: echo(),
  // ...
});
```

**Svelte**

```js
import { createInertiaApp } from "@inertiajs/svelte";
import { echo } from "@inertiajs/svelte/echo";
import { configureEcho } from "@laravel/echo-svelte";

configureEcho({ broadcaster: "reverb" });

createInertiaApp({
  live: echo(),
  // ...
});
```

You may pass a `resolve` callback to `echo()` to use a different Echo instance, such as one created with `laravel-echo` directly.

**Vue**

```js
import { createInertiaApp } from "@inertiajs/vue3";
import { echo } from "@inertiajs/vue3/echo";

createInertiaApp({
  live: echo({ resolve: () => window.Echo }),
  // ...
});
```

**React**

```js
import { createInertiaApp } from "@inertiajs/react";
import { echo } from "@inertiajs/react/echo";

createInertiaApp({
  live: echo({ resolve: () => window.Echo }),
  // ...
});
```

**Svelte**

```js
import { createInertiaApp } from "@inertiajs/svelte";
import { echo } from "@inertiajs/svelte/echo";

createInertiaApp({
  live: echo({ resolve: () => window.Echo }),
  // ...
});
```

### Pusher

The `pusher()` transport accepts a `pusher-js` client, which works with any Pusher-compatible server, such as [Reverb](https://laravel.com/framework/docs/reverb). You are responsible for configuring the client, including channel authorization.

```js
import { pusher } from "@inertiajs/core/pusher";
import Pusher from "pusher-js";

const client = new Pusher("pusher-app-key", {
  // ...
});

createInertiaApp({
  live: pusher({ client }),
  // ...
});
```

### Action Cable

Rails applications may use the `actionCable()` transport for [Action Cable](https://guides.rubyonrails.org/action_cable_overview.html). Pass a function that creates the consumer, so Inertia only opens the connection once a page subscribes, and never during server-side rendering.

```js
import { actionCable } from "@inertiajs/core/actionCable";
import { createConsumer } from "@rails/actioncable";

createInertiaApp({
  live: actionCable({ consumer: () => createConsumer() }),
  // ...
});
```

[AnyCable](https://anycable.io) is also supported. Import `createConsumer()` from `@anycable/web` instead of `@rails/actioncable`.

## Listening for Multiple Events

You may listen for more than one event to refresh a prop by chaining `.live(...)` once for each event / passing each event to `.Live(...)` / passing an array of events to `on:`. Each event uses its own channels.

**Laravel Rust**

```rust
Ok(inertia::render("Orders/Show", props! {
    order => inertia::lazy(async move || Order::find(order_id).await)
        .live(inertia::on(&OrderUpdated { order_id })?)
        .live(inertia::on(&OrderShipped { order_id })?),
}))
```

**Laravel Go**

```go
return inertia.Render("Orders/Show", inertia.Props{
	"order": inertia.Lazy(func(ctx context.Context) (models.Order, error) {
		return model.Find[models.Order](ctx, id)
	}).Live(
		events.OrderUpdated{OrderID: id},
		events.OrderShipped{OrderID: id},
	),
})
```

**Laravel PHP**

```php
return Inertia::render('Orders/Show', [
    'order' => Inertia::live(fn () => $order, on: [
        new OrderUpdated($order),
        new OrderShipped($order),
    ]),
]);
```

Props listening for the same event are refreshed together in a single request.

## Channels

Live props listen on every channel your event [broadcasts on](https://laravel.com/docs/broadcasting#defining-broadcast-events). An event broadcasting on both `orders.1` and `orders` therefore refreshes the prop whenever any order changes. You may specify a single channel instead using `inertia::on_channel::<Event>(channel)` / `.LiveOn(channel, events...)` / the `channel` argument.

**Laravel Rust**

```rust
use laravel::broadcast::Channel;

Ok(inertia::render("Dashboard", props! {
    metrics => inertia::lazy(async || Metrics::today().await)
        .live(inertia::on_channel::<OrderUpdated>(Channel::private("orders")?)),
}))
```

**Laravel Go**

```go
return inertia.Render("Dashboard", inertia.Props{
	"metrics": inertia.Lazy(loadTodayMetrics).
		LiveOn(broadcast.Private("orders"), events.OrderUpdated{}),
})
```

**Laravel PHP**

```php
return Inertia::render('Dashboard', [
    'metrics' => Inertia::live(fn () => Metrics::today(), on: OrderUpdated::class, channel: new PrivateChannel('orders')),
]);
```

**Laravel Rust:**

`inertia::on_channel::<Event>(channel)` subscribes without constructing an event value using the event name generated by `#[derive(Event)]`. If your event overrides `broadcast_as` manually, use `inertia::on(&event)?` instead.

**Laravel Go:**

With `LiveOn()`, passing a zero value of the event type (such as `events.OrderUpdated{}`) is enough because `LiveOn` only reads the event's name.

**Laravel PHP:**

You may also pass an event class name instead of an instance, as long as its channels and `broadcastAs()` name don't depend on the event's data, since Inertia creates the event without calling its constructor.

```php Laravel PHP icon="php"
class OrderUpdated implements ShouldBroadcast
{
    public function broadcastOn(): PrivateChannel
    {
        return new PrivateChannel('orders');
    }
}

Inertia::live(fn () => $order, on: OrderUpdated::class);
```

Each channel type is defined by its channel class or constructor:

**Laravel Rust**

```rust
use laravel::broadcast::Channel;

let channel = Channel::public("stats")?;     // public
let channel = Channel::private("orders.1")?; // private
let channel = Channel::presence("room.1")?;  // presence

inertia::lazy(async || value)
    .live(inertia::on_channel::<OrderUpdated>(channel));
```

**Laravel Go**

```go
import "go.laravel.com/broadcast"

channel := broadcast.Public("stats")      // public
channel := broadcast.Private("orders.1")  // private
channel := broadcast.Presence("room.1")   // presence

inertia.Lazy(loadValue).LiveOn(channel, events.OrderUpdated{})
```

**Laravel PHP**

```php
use Illuminate\Broadcasting\Channel;
use Illuminate\Broadcasting\EncryptedPrivateChannel;
use Illuminate\Broadcasting\PresenceChannel;
use Illuminate\Broadcasting\PrivateChannel;

$channel = 'stats';                                   // public
$channel = new Channel('stats');                      // public
$channel = new PrivateChannel('orders.1');            // private
$channel = new PresenceChannel('room.1');             // presence
$channel = new EncryptedPrivateChannel('orders.1');   // encrypted private

Inertia::live($value, on: $event, channel: $channel);
```

Channels returned from `broadcast_on()` / `BroadcastOn()` / `broadcastOn()` follow the same rules, so wrap non-public channel names in the appropriate channel type.

**Laravel Rust**

```rust
use laravel::broadcast::{Broadcast, Channel};

impl Broadcast for OrderUpdated {
    fn broadcast_on(&self) -> laravel::Result<Vec<Channel>> {
        Ok(vec![
            Channel::public("stats")?,
            Channel::private("orders.1")?,
        ])
    }
}
```

**Laravel Go**

```go
import "go.laravel.com/broadcast"

func (e OrderUpdated) BroadcastOn() []broadcast.Channel {
	return []broadcast.Channel{
		broadcast.Public("stats"),
		broadcast.Private("orders.1"),
	}
}
```

**Laravel PHP**

```php
public function broadcastOn(): array
{
    return [
        'stats',                        // public
        new PrivateChannel('orders.1'), // private
    ];
}
```

Private, presence, and encrypted private channels are [authorized](https://laravel.com/docs/broadcasting#authorizing-channels) through your channel routes (`src/routes/channels.rs` / `routes/channels.go` / `channels.php`) as usual.

## Throttling

By default, each live prop refreshes at most once per second. You may change this default using the `throttle` option, in milliseconds, of `echo()`, `pusher()`, or `actionCable()`.

**Vue**

```js
import { createInertiaApp } from "@inertiajs/vue3";
import { echo } from "@inertiajs/vue3/echo";

createInertiaApp({
  live: echo({ throttle: 2000 }),
  // ...
});
```

**React**

```js
import { createInertiaApp } from "@inertiajs/react";
import { echo } from "@inertiajs/react/echo";

createInertiaApp({
  live: echo({ throttle: 2000 }),
  // ...
});
```

**Svelte**

```js
import { createInertiaApp } from "@inertiajs/svelte";
import { echo } from "@inertiajs/svelte/echo";

createInertiaApp({
  live: echo({ throttle: 2000 }),
  // ...
});
```

A prop may also define its own throttle.

**Laravel Rust**

```rust
use laravel::prelude::*;

Ok(inertia::render("Dashboard", props! {
    metrics => inertia::lazy(async || Metrics::today().await)
        .live(inertia::on(&MetricsUpdated)?)
        .throttle(5.seconds()),
}))
```

**Laravel Go**

```go
return inertia.Render("Dashboard", inertia.Props{
	"metrics": inertia.Lazy(loadTodayMetrics).
		Live(events.MetricsUpdated{}).
		Throttle(5 * time.Second),
})
```

**Laravel PHP**

```php
return Inertia::render('Dashboard', [
    'metrics' => Inertia::live(fn () => Metrics::today(), on: new MetricsUpdated, throttle: 5000),
]);
```

Each prop is throttled separately, so a busy prop never delays the rest of the page. Events received during the throttle window are collected into a single request once the window ends. Manual reloads using `router.reload()` are never throttled.

A single action often broadcasts several events at once, so Inertia waits a few milliseconds before refreshing and collects every affected prop into one request.

Refreshes pause while the browser tab is hidden and resume when the user returns. You may disable this using the `pauseWhenHidden` option.

## Broadcasting Values

By default, every listening page requests the new value from the server, so a dashboard open in a thousand tabs turns one event into a thousand requests. To avoid these requests, the event may broadcast the values itself using `Broadcast::broadcast_props()` / a `BroadcastProps()` method on the event / `Inertia::broadcastProps()`.

**Laravel Rust**

```rust
use laravel::broadcast::{Broadcast, Channel};
use laravel::event::Event;
use serde_json::{Value, json};

#[derive(Event)]
#[event(broadcast)]
pub struct OrderUpdated {
    pub order_id: i64,
    pub status: String,
}

impl Broadcast for OrderUpdated {
    fn broadcast_on(&self) -> laravel::Result<Vec<Channel>> {
        Ok(vec![Channel::private(format!("orders.{}", self.order_id))?])
    }

    fn broadcast_props(&self) -> laravel::Result<Value> {
        Ok(json!({ "order": { "id": self.order_id, "status": self.status } }))
    }
}
```

**Laravel Go**

```go
package events

import (
	"fmt"

	"go.laravel.com/broadcast"
)

type OrderUpdated struct {
	OrderID int64  `json:"order_id"`
	Status  string `json:"status"`
}

func (e OrderUpdated) BroadcastOn() []broadcast.Channel {
	return []broadcast.Channel{broadcast.Private(fmt.Sprintf("orders.%d", e.OrderID))}
}

func (e OrderUpdated) BroadcastProps() any {
	return map[string]any{"order": map[string]any{"id": e.OrderID, "status": e.Status}}
}
```

**Laravel PHP**

```php
class OrderUpdated implements ShouldBroadcast
{
    public function __construct(public Order $order) {}

    public function broadcastOn(): PrivateChannel
    {
        return new PrivateChannel("orders.{$this->order->id}");
    }

    public function broadcastWith(): array
    {
        return [
            'order_id' => $this->order->id,
            ...Inertia::broadcastProps([
                'order' => OrderResource::make($this->order),
            ]),
        ];
    }
}
```

Inertia writes these values into the page without making a request. Keys are prop names. Return a JSON object keyed by prop name. / Return a value that encodes as a JSON object keyed by prop name. / Values are resolved like page props, supporting resources, `Arrayable` objects, and closures, but not prop types such as `Inertia::optional()`.

Props that don't listen for the event ignore its values, and props the event carries no value for are reloaded as usual. A prop that is already being reloaded also ignores the value, since that request may return newer data.

> [!WARNING]
> Every subscriber of a channel receives the same payload, and channel authorization only runs when a user subscribes. Only broadcast values that every subscriber may see, and leave anything that depends on the user to a reload. Avoid exposing private model fields in broadcast payloads.

## Tracking Refreshes

The `useProp` hook returns a prop's value and whether it is being refreshed, making it ideal for subtle loading indicators.

**Vue**

```vue
<script setup>
import { useProp } from "@inertiajs/vue3";

const { value: order, loading } = useProp("order");
</script>

<template>
  <div :class="{ 'opacity-50': loading }">
    {{ order.status }}
  </div>
</template>
```

**React**

```jsx
import { useProp } from "@inertiajs/react";

export default () => {
  const order = useProp("order");

  return <div className={order.loading ? "opacity-50" : ""}>{order.value.status}</div>;
};
```

**Svelte**

```svelte
<script>
  import { useProp } from "@inertiajs/svelte";

  const order = useProp("order");
</script>

<div class={order.loading ? "opacity-50" : ""}>
  {order.value.status}
</div>
```

The hook also returns a `loaded` value, which is useful for live props that are also [deferred](https://laravel.com/inertia/docs/deferred-props).

## Live Events

Inertia fires a cancelable [`live` event](https://laravel.com/inertia/docs/events#live) before updating a live prop. Returning `false` skips the update, allowing you to show a "New data available" button instead. You may apply the update later using `router.reload({ only: event.detail.props })`.

```js
router.on("live", (event) => {
  console.log(event.detail.props); // the props about to be refreshed
  console.log(event.detail.channel); // { name, type }
  console.log(event.detail.event); // the broadcast event name
  console.log(event.detail.payload); // the broadcast payload

  return false;
});
```

## Skipping the Current Connection

Inertia sends the socket ID as an `X-Socket-Id` header on same-origin requests, so the user who triggers a broadcast using `to_others()` / `broadcast.ToOthers(r)` / `toOthers()` doesn't receive it.

**Laravel Rust**

```rust
use laravel::broadcast;

broadcast::event(OrderUpdated { order_id })
    .to_others()
    .await?;
```

**Laravel Go**

```go
import (
	"go.laravel.com/broadcast"
	"go.laravel.com/event"

	"app/events"
)

err := event.Dispatch(broadcast.ToOthers(r), events.OrderUpdated{OrderID: id})
```

**Laravel PHP**

```php
broadcast(new OrderUpdated($order))->toOthers();
```

You may provide your own socket ID using `socketId.resolveUsing()`, which takes precedence over the transport's. Passing `null` disables the header.

**Vue**

```js
import { socketId } from "@inertiajs/vue3";

socketId.resolveUsing(() => mySocket.id);
socketId.resolveUsing(null);
```

**React**

```js
import { socketId } from "@inertiajs/react";

socketId.resolveUsing(() => mySocket.id);
socketId.resolveUsing(null);
```

**Svelte**

```js
import { socketId } from "@inertiajs/svelte";

socketId.resolveUsing(() => mySocket.id);
socketId.resolveUsing(null);
```

## Custom Transports

You may pass any object implementing the `LiveTransport` interface to the `live` option, allowing you to receive events from your own WebSocket client, server-sent events, or a `BroadcastChannel`.

```ts
import type { LiveTransport } from "@inertiajs/core";

const transport: LiveTransport = {
  subscribe(channel, event, handler) {
    // Called once per channel and event pair. Return a function that unsubscribes.
    return () => {};
  },

  // Optional. Lets Inertia send the socket ID so `toOthers()` works.
  socketId: () => connection.id,

  // Optional. Inertia refreshes every live prop after a dropped connection
  // returns, since events that fired while it was down never arrived.
  onStatusChange(callback) {
    return () => {};
  },
};

createInertiaApp({
  live: transport,
  // ...
});
```

Channels arrive unprefixed with their type, such as `{ name: "orders.1", type: "private" }`, so `subscribe()` should apply any prefix your broadcaster expects. A broadcaster that subscribes per channel rather than per event should join the channel on its first listener and leave it after its last. Since `subscribe()` runs during a page swap, avoid throwing from it, as an error aborts the swap.

The `onStatusChange()` callback receives a boolean indicating whether the connection is up. Inertia ignores repeated statuses and only acts when a dropped connection is restored.

```ts
onStatusChange(callback) {
  const handler = (state: string) => callback(state === "connected");

  connection.on("state_change", handler);

  return () => connection.off("state_change", handler);
}
```

Review the [pusher.ts](https://github.com/inertiajs/inertia/blob/3.x/packages/core/src/pusher.ts) source for a reference implementation. It relies on a few internal helpers, such as prefixing channel names and counting the listeners on each channel, which your transport implements for its own broadcaster.

### Channel Transports

Some broadcasters can't route messages by event name. Their transports may implement `subscribeToChannel()` instead, which is called once per channel. Inertia then reads the event name from each message's `__inertia.event` key. Review the [actionCable.ts](https://github.com/inertiajs/inertia/blob/3.x/packages/core/src/actionCable.ts) source for a reference implementation, which also uses internal helpers you'd write yourself.

```ts
import type { LiveChannelTransport } from "@inertiajs/core";

const transport: LiveChannelTransport = {
  subscribeToChannel(channel, handler) {
    const stream = socket.subscribe(channel.name, handler);

    return () => stream.close();
  },

  // Optional. Reads the event name from somewhere other than `__inertia.event`.
  eventName: (payload) => (payload as { type?: string }).type,
};
```
