# Spatie - Advanced Usage/Attaching Media In Mails

Source: https://spatie.be/docs/laravel-medialibrary/v11/advanced-usage/attaching-media-in-mails

SPATIE

Laravel Media Library
=====================

spatie.be/open-source

Docs

Laravel-medialibrary

Advanced-usage

Attaching media in mails

Attaching media in mails
========================

### On this page

1. Attaching a conversion
2. Customizing the attachment

`Media` implements Laravel's `Attachable` interface, so you can pass a `Media` model straight to `attach()` in a Mailable:

```php
namespace App\Mail;

use App\Models\Order;
use Illuminate\Mail\Mailable;
use Spatie\MediaLibrary\MediaCollections\Models\Media;

class OrderConfirmationMail extends Mailable
{
    public function __construct(public Order $order) {}

    public function build()
    {
        /** @var Media $invoice */
        $invoice = $this->order->getFirstMedia('invoice');

        return $this
            ->view('invoice')
            ->attach($invoice);
    }
}
```
##Attaching a conversion
------------------------

To attach a specific conversion instead of the original file, call `mailAttachment()` with the conversion name:

```php
namespace App\Mail;

use App\Models\BlogPost;
use Illuminate\Mail\Mailable;
use Spatie\MediaLibrary\MediaCollections\Models\Media;

class BlogPostThumbnailMail extends Mailable
{
    public function __construct(public BlogPost $blogPost) {}

    public function build()
    {
        /** @var Media $mediaItem */
        $mediaItem = $this->blogPost->getFirstMedia();

        $thumbnailAttachment = $mediaItem->mailAttachment('thumbnail');

        return $this
            ->view('mails.blogpostThumbnail')
            ->attach($thumbnailAttachment);
    }
}
```
##Customizing the attachment
----------------------------

By default, the attachment uses the media item's `file_name` and `mime_type`. To customize how attachments are built, use a custom `Media` model and override `toMailAttachment()` or `mailAttachment()`.

Consuming events

Generating custom URLs

Help us improve this page