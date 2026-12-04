# Spatie - Working With Media Collections/Simple Media Collections

Source: https://spatie.be/docs/laravel-medialibrary/v11/working-with-media-collections/simple-media-collections

SPATIE

Laravel Media Library
=====================

spatie.be/open-source

Docs

Laravel-medialibrary

Working-with-media-collections

Simple media collections

Simple media collections
========================

### On this page

1. Are you a visual learner?

When a model holds different kinds of files, you can group them into separate collections:

```php
$yourModel = YourModel::find(1);
$yourModel->addMedia($pathToImage)->toMediaCollection('images');
$yourModel->addMedia($pathToAnotherImage)->toMediaCollection('images');
$yourModel->addMedia($pathToPdfFile)->toMediaCollection('downloads');
$yourModel->addMedia($pathToAnExcelFile)->toMediaCollection('downloads');
```
Retrieve all media in a specific collection by passing its name to `getMedia()`:

```php
// returns all media in the 'images' collection
$yourModel->getMedia('images');

// returns all media in the 'downloads' collection
$yourModel->getMedia('downloads');
```
A collection can have any name you like. If you omit the name, the file goes into the `default` collection.

To delete every file in a collection, call `clearMediaCollection()`:

```php
$yourModel->clearMediaCollection('images');
```
To delete everything in a collection except one or more items, use `clearMediaCollectionExcept()`:

```php
$yourModel->clearMediaCollectionExcept('images', $yourModel->getFirstMedia('images'));
```
##Are you a visual learner?
---------------------------

Here's a video that shows how to work with collections.

Want to see more videos like this? Check out our free video course on how to use Laravel Media Library.

Retrieving media

Defining media collections

Help us improve this page