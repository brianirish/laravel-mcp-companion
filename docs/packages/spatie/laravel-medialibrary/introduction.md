# Spatie - Introduction

Source: https://spatie.be/docs/laravel-medialibrary/v11/introduction

SPATIE

Laravel Media Library
=====================

spatie.be/open-source

Docs

Laravel-medialibrary

Introduction

Laravel Media Library
=====================

Associate files with Eloquent models
------------------------------------

A free package that associates files to Eloquent models, generates thumbnails and responsive images, and manages media across file systems.

Repository

Open Issues

Introduction
------------

### On this page

1. Are you a visual learner?
2. We have badges!

This package associates files of any kind with Eloquent models through a fluent API. The Pro version of the package also offers Blade, Vue, and React components for handling uploads and managing media collections.

Here are a few quick examples:

```php
$yourModel = YourModel::find(1);
$yourModel->addMedia($pathToFile)->toMediaCollection('images');
```
It can also handle uploads straight from a request:

```php
$yourModel->addMediaFromRequest('image')->toMediaCollection('images');
```
Want to store large files on another filesystem? No problem:

```php
$yourModel->addMedia($smallFile)->toMediaCollection('downloads', 'local');
$yourModel->addMedia($bigFile)->toMediaCollection('downloads', 's3');
```
File storage is handled by Laravel's Filesystem, so you can plug in any disk you've configured.

The package can also generate derived images such as thumbnails for images, videos, and PDFs. Once you've prepared your model, you can fetch them like this:

```php
$yourModel->getMedia('images')->first()->getUrl('thumb');
```
##Are you a visual learner?
---------------------------

We've recorded a video course on how to use this package. It's the quickest way to get started with Media Library.


##We have badges!
-----------------


About us

Support us

Help us improve this page