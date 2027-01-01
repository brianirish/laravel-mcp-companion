Source: https://pestphp.com/docs/why-pest/llms.txt

# Why Pest

When testing PHP code, you have access to a range of frameworks. However, we believe that Pest is the most elegant testing framework in the world. It is designed to make the testing process enjoyable, and our goal is to make your tests simple to read and understand, with a syntax that closely resembles natural human language:

```php
function sum($a, $b) {
    return $a + $b;
}

test('sum', function () {
  $result = sum(1, 2);

  expect($result)->toBe(3);
});
```

You may expect a seamless and efficient coding experience thanks to Pest's expressive API, inspired by Ruby's RSpec and Jest. In addition, the test reporting is well-organized, practical, and informative, with clear and concise error and stack trace displays for quick debugging. With Pest, you may obtain test reporting that is unmatched in its beauty, directly from the console:

```text
  FAILED  Tests\Feature\ExampleTest > it returns a successful response
  Expected response status code [300] but received 200.


at tests/Feature/ExampleTest.php:6
 2
 3  it('returns a successful response', function () {
 4      $response = $this->get('/');
 5
→ 6      $response->assertStatus(300);
 7  });
 8


Tests:      1 failed ,  1 passed (2 assertions)
Duration:   0.15s
```

In addition to its beautiful test reporting, Pest also offers a range of other helpful features, including:

- Built-in [parallel](https://pestphp.com/docs/optimizing-tests#parallel) features for faster test runs
- [Browser Testing](https://pestphp.com/docs/browser-testing) for testing your application in various browsers and devices
- Beautiful [documentation](https://pestphp.com/docs/installation) that's easy to navigate
- Native [profiling tools](https://pestphp.com/docs/optimizing-tests#profiling) to optimize slow-running tests
- Out-of-the-box [Architectural Testing](https://pestphp.com/docs/arch-testing) to test application rules
- [Coverage](https://pestphp.com/docs/test-coverage) report directly on the terminal to track code coverage
- [Mutation Testing](#mutation-testing) to evaluate the quality of your test suite
- [Team Management](https://pestphp.com/docs/team-management) to manage tasks / todos with your team
- Dozens of [optional plugins](https://pestphp.com/docs/plugins), such as [Snapshot testing](https://github.com/spatie/pest-plugin-snapshots), to customize Pest to fit your needs

Whether you are engaged in a small personal project or a large-scale enterprise application, Pest has you covered. So, if you want to make the testing process enjoyable and efficient, give Pest a try. We are confident that you will love it as much as we do.

---

You may learn how to install Pest by visiting the next section of the documentation: [Installation →](https://pestphp.com/docs/installation)
