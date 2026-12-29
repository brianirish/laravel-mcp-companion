Source: https://nova.laravel.com/docs/v5/customization/testing.md

---
agent:
  instructions: Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown.
  endpoint: https://nova.laravel.com/docs/.well-known/search?q={query}
  method: GET
  documentation: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
---

> ## Documentation Index
> Fetch the complete documentation index at: https://nova.laravel.com/docs/llms.txt
> Use this file to discover all available pages before exploring further.

# Testing

> Learn how to test your Nova resources, actions, metrics, and custom tools.

## Overview

Nova includes a testing API that allows you to test your resources, actions, filters, lenses, metrics, and custom tools. To get started, add the `InteractsWithNovaTesting` trait to your tests:

```php Pest theme={null}
use Laravel\Nova\Testing\Concerns\InteractsWithNovaTesting;

uses(InteractsWithNovaTesting::class);
```

```php PHPUnit theme={null}
use Laravel\Nova\Testing\Concerns\InteractsWithNovaTesting;
use Tests\TestCase;

class PostTest extends TestCase
{
    use InteractsWithNovaTesting;

    // ...
}
```

The trait provides a `nova` method. If you pass a user to this method, the user will be authenticated using Nova's guard. Otherwise, the currently authenticated user is used:

```php theme={null}
$this->nova($user)->api();
```

From there, you may use the `api` method to write feature tests or the `visit` method to write [browser tests](#browser-tests).

Resources, actions, lenses, metrics, and dashboards may be given as a class, an instance, or a URI key. You may also pass a model when a resource or resource ID is expected.

## Testing Resources

The `resource` method returns a client for the given resource. Its responses include Nova specific assertions in addition to all of Laravel's [response assertions](https://laravel.com/docs/http-tests#response-assertions):

```php theme={null}
use App\Nova\Filters\StatusFilter;
use App\Nova\Post;

$posts = $this->nova($admin)->api()->resource(Post::class);

$posts->index()
    ->search('Laravel')
    ->filter(StatusFilter::class, 'draft')
    ->orderByDesc('created_at')
    ->get()
    ->assertOk()
    ->assertResourceIds([$second, $first]);

$posts->show($post)
    ->assertFieldValue('title', 'Hello')
    ->assertAuthorizedTo('update');
```

You may also create, update, and delete resources:

```php theme={null}
$id = $posts->create(['title' => 'Hello', 'author' => $user->id])
    ->assertCreated()
    ->resourceId();

$posts->create([])->assertJsonValidationErrors('title');

$posts->update($post, ['title' => 'Updated'])->assertOk();

$posts->delete($post)->assertOk();
```

### Relationships

To test a resource's relationship index, use the `via` method with the parent resource, the parent's ID, and the relationship's name:

```php theme={null}
$this->nova($admin)->api()
    ->resource(Comment::class)
    ->via(Post::class, $post, 'comments')
    ->index()
    ->get()
    ->assertResourceCount(3);
```

### Dependent Fields

You may test [dependent fields](https://nova.laravel.com/docs/v5/resources/dependent-fields.md) by passing the field's attribute and the form's values to the `syncCreationField` or `syncUpdateField` methods:

```php theme={null}
$posts->syncCreationField('slug', ['title' => 'Hello World'])
    ->assertFieldValue('slug', 'hello-world');

$posts->syncUpdateField($post, 'slug', ['title' => 'Hello World'])
    ->assertFieldValue('slug', 'hello-world');
```

To sync several fields at once, as Nova does when they depend on the same value, use the `syncCreationFields` or `syncUpdateFields` methods with an array of attributes.

## Testing Actions

The `runAction` method accepts the action, the resources it should run on, and the values of the action's fields:

```php theme={null}
use App\Nova\Actions\PublishPost;

$posts->actions(display: 'index')->assertHasAction(PublishPost::class);

$posts->runAction(PublishPost::class, [$first, $second], ['notify' => true])
    ->assertOk()
    ->assertActionMessage('Published!');
```

To run a [standalone action](https://nova.laravel.com/docs/v5/actions/registering-actions.md#standalone-actions), omit the resources:

```php theme={null}
$posts->runAction(ImportPosts::class, fields: ['source' => 'blog']);
```

The following assertions are available for action responses:

* `assertActionMessage`
* `assertActionDanger`
* `assertActionRedirect`
* `assertActionOpensInNewTab`
* `assertActionVisit`
* `assertActionDownload`
* `assertActionModal`
* `assertActionEvent`
* `assertActionDeleted`
* `assertActionWithoutNotification`

## Testing Lenses and Metrics

```php theme={null}
$posts->lens(MostPopular::class)
    ->index()
    ->get()
    ->assertResourceIds([$popular]);

$posts->metric(NewPosts::class, ['range' => 30])
    ->assertMetricValue(12);
```

Metrics that are displayed on a dashboard may be tested using the `dashboard` method:

```php theme={null}
$this->nova($admin)->api()
    ->dashboard(Sales::class)
    ->metric(NewOrders::class)
    ->assertMetricValue(5);
```

## Testing Custom Tools

The `tool` method sends requests to the routes your tool registers under the `/nova-vendor` prefix. It accepts the prefix of your tool's routes:

```php theme={null}
$this->nova($admin)->api()
    ->tool('stripe-inspector')
    ->get('customers')
    ->assertOk();
```

To test the tool's page, use the `page` method with the page's path. You may then use Inertia's [testing assertions](https://inertiajs.com/testing) on the response:

```php theme={null}
$this->nova($admin)->api()
    ->page('stripe-inspector')
    ->assertOk()
    ->assertInertia(fn ($page) => $page->component('StripeInspector'));
```

## Browser Tests

Nova also provides pages and components for [Pest's browser testing plugin](https://pestphp.com/docs/browser-testing). Before writing browser tests, install the plugin:

```shell theme={null}
composer require --dev pestphp/pest-plugin-browser
```

The `visit` method accepts a page object or a path within Nova:

```php theme={null}
use Laravel\Nova\Testing\Browser\Pest\Pages\Detail;

it('shows the post', function () {
    // ...

    $this->nova($admin)
        ->visit(new Detail('posts', $post->id))
        ->assertSee('Publish');
});
```

You may interact with a specific part of the page using the `within` method and one of Nova's components:

```php theme={null}
use Laravel\Nova\Testing\Browser\Pest\Browser;
use Laravel\Nova\Testing\Browser\Pest\Components\IndexComponent;
use Laravel\Nova\Testing\Browser\Pest\Pages\Index;

$this->nova($admin)
    ->visit(new Index('posts'))
    ->within(new IndexComponent('posts'), function (Browser $browser) use ($post) {
        $browser->waitForTable()
            ->assertSeeResource($post->id)
            ->clickCheckboxForId($post->id)
            ->runAction('publish-post');
    });
```
