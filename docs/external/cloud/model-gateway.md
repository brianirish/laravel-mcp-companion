Source: https://laravel.com/cloud/docs/model-gateway.md

# Model gateway

Call models from every major AI provider with a single key and prepaid credits

## Introduction

Laravel Cloud's model gateway gives your applications access to models from Anthropic, OpenAI, Google, Mistral, xAI, and many other providers through one API key. You don't need an account with each provider or a separate bill for each one. Instead, you add credits to your organization once, and every request your applications make through the gateway draws from that balance.

The gateway speaks the Anthropic Messages, OpenAI Chat Completions, OpenAI Responses, and OpenAI Embeddings APIs, so it works with the [Laravel AI SDK](https://laravel.com/docs/ai-sdk), the Laravel Rust and Laravel Go AI SDKs, and any client that already talks to those APIs.

> [!NOTE]
>
> The model gateway is in early access. [**Request access**](https://laravel.com/early-access/model-gateway) and we'll enable the gateway for your organization as soon as it is ready.

## Getting started

Using the gateway takes three steps: add credits, attach a gateway key to your environment, and deploy.

**1. Add credits**

From your organization, open **Resources > Model gateway**, then click the **Credits** button. Enter an amount, accept the model gateway terms, and click **Pay**. See [adding credits](#adding-credits) to learn more.

**2. Attach a key to your environment**

Open the environment's canvas, click **Add resource**, then choose **Model gateway**. Select an existing key or click **New gateway key**, review the variable Laravel Cloud will inject, then click **Confirm and attach key**.

**3. Deploy the environment**

Deploy the environment for your application to receive the `LARAVEL_CLOUD_MODEL_GATEWAY_API_KEY` variable.

## Models

To browse the available models, open **Resources > Model gateway > Models**. You may search the list and filter it by provider or by API. Each model's page lists its model ID, provider, context window, maximum output, pricing, [data retention](#data-retention), and links to the API format's documentation and the provider's terms.

You reference a model by its ID. Most IDs include the provider, such as `openai/gpt-5-5` or `mistral/mistral-large-3`. Anthropic models omit the provider, so you reference them as `claude-sonnet-5`.

### API formats

Every chat model has one native API format, shown on the model's page: Anthropic Messages for Claude models, and OpenAI Chat Completions for every other model. The Responses API accepts every chat model, whatever its format.

| Format | Base URL | Authentication header |
| - | - | - |
| Anthropic Messages | `https://gateway.laravel.cloud/v1/anthropic` | `x-api-key: <key>` |
| OpenAI Chat Completions, Responses, and Embeddings | `https://gateway.laravel.cloud/v1/openai/v1` | `Authorization: Bearer <key>` |

Both base URLs accept either header. The Anthropic SDKs add `/v1/messages` to the base URL themselves. A client that adds only `/messages` needs `https://gateway.laravel.cloud/v1/anthropic/v1` instead.

The gateway serves these endpoints:

| Endpoint | Models |
| - | - |
| `POST /v1/anthropic/v1/messages` | Claude models |
| `POST /v1/openai/v1/chat/completions` | Every model except Claude models |
| `POST /v1/openai/v1/responses` | Every chat model |
| `POST /v1/openai/v1/embeddings` | [Embedding models](#embedding-models) |
| `POST /v1/cloudflare/v1/evaluate` | [Clef 2](#clef-2) |
| `GET /v1/anthropic/v1/models` | Lists Claude models |
| `GET /v1/openai/v1/models` | Lists every other model |

The **REST API** section of the model gateway's **Overview** page shows the full URL for each format, along with ready-to-copy examples for the Laravel PHP, Laravel Rust, and Laravel Go AI SDKs and cURL.

### Responses API

The gateway stores nothing between requests, so send the full conversation with every request. Requests that set `previous_response_id`, `conversation`, or `background` fail. Only function tools are accepted.

### Embedding models

The embeddings endpoint accepts a string or an array of up to 96 strings, and takes these models:

| Model | Dimensions |
| - | - |
| `amazon/titan-text-embeddings-v2` | 256, 512, or 1024 (default) |
| `amazon/nova-2-multimodal-embeddings` | 256, 384, 1024, or 3072 (default) |
| `baai/bge-m3` | 1024 |
| `qwen/qwen3-embedding-0.6b` | 1024 |

Nova embeds documents and search queries differently. Pass `input_type` as `search_document`, the default, when you embed your content, and as `search_query` when you embed the queries you search it with. Titan ignores `input_type`, and the BGE and Qwen models refuse it.

### Clef 2

Cloudflare's Clef 2, `cloudflare/clef-2`, isn't a chat model. You send it a `state` and up to 64 questions about it, each a yes-or-no (`noul`), `choice`, or `score` question, and it answers each one with a probability. The gateway takes Cloudflare's [request and response format](https://developers.cloudflare.com/workers-ai/models/clef-2/), at its own endpoint:

```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
curl https://gateway.laravel.cloud/v1/cloudflare/v1/evaluate \
  -H "Authorization: Bearer $LARAVEL_CLOUD_MODEL_GATEWAY_API_KEY" \
  -H "content-type: application/json" \
  -d '{"state":"Great product, arrived late.","questions":{"positive":{"type":"noul","instructions":"Is the review positive?"}}}'
```

Images, up to 32, must be base64 PNG, JPEG, or WebP.

### Limitations

* Images and documents must be sent inline as base64. The gateway refuses URLs, since models can't fetch from the web.
* Tools that run on the provider's side, such as web search, web fetch, code execution, and remote MCP servers, aren't supported. Tools your application runs work with every model that supports tools.
* Files, batches, image generation, audio, and reranking aren't supported.

## Gateway keys

Gateway keys authenticate your requests. Keys belong to your organization, and you may attach one key to as many environments as you like, though each environment may only have one key attached at a time. Every gateway key begins with `lcai_`.

### Creating keys

The simplest way to create a key is from the environment canvas while [attaching the gateway](#attaching-a-key-to-an-environment). Laravel Cloud names the key after the application and environment, then injects it into the environment for you, so you never need to copy it.

To create a key for use outside Laravel Cloud, such as on your local machine or another server, open **Resources > Model gateway**, then click **Create key** in the **Gateway keys** section. Enter a name and choose an [access level](#access-levels), then click **Create key**. Laravel Cloud displays the key once. Copy it and store it somewhere safe, since you won't be able to view it again.

Key names must be unique among your organization's active keys.

### Access levels

Each key has one of two access levels:

| Access level | Description |
| - | - |
| External | The gateway accepts requests using this key from anywhere, including your local machine and servers outside Laravel Cloud |
| Internal | The gateway only accepts requests using this key from Laravel Cloud |

Keys you create from the model gateway's **Overview** page are external by default, while keys you create from an environment's canvas are internal. If a key will only ever be used by your Cloud environments, make it internal, so a leaked key is useless anywhere else. An internal key attached only to [Private Cloud](https://laravel.com/cloud/docs/private-cloud) environments works only from your Private Cloud. You may change a key's access level at any time, and the gateway applies the change within two minutes.

### Budgets

You may give a key a **Monthly budget**, between $1 and $100,000: the most it may spend each billing period. Keys have no budget by default. Once a key reaches its budget, the gateway rejects its requests with a `402` status until the next billing period, or until you raise or remove the budget. Usage may go slightly over the budget before the key stops. Other keys in your organization keep working.

You may set a budget when you create or edit a key, or with the [CLI](https://laravel.com/cloud/docs/api/cli#model-gateway)'s `--budget` option. The key list shows how much of each budget remains and when it resets, and marks keys that reached theirs as **Over budget**. When a key reaches its budget, Laravel Cloud notifies you through your organization's **Monthly spend alert** [notifications](https://laravel.com/cloud/docs/notifications).

### Rate limits

Each key may make about 600 requests a minute. Beyond that, the gateway responds with a `429` status and a `retry-after` header that says how many seconds to wait.

### Editing, rotating, and revoking keys

To rename a key, change its access level, or change its budget, open the key's **...** menu and select **Edit**. The key's panel also shows its ID, the last four characters of the key, and when it was last accessed.

To replace a key's secret without creating a new key, open the key's **...** menu and select **Rotate**, then click **Rotate key**. The key keeps its ID, name, access level, budget, spend, and attached environments, and Laravel Cloud displays the new key once. Laravel Cloud updates the `LARAVEL_CLOUD_MODEL_GATEWAY_API_KEY` environment variable when each attached environment redeploys, and the key list shows which environments still need redeploying, along with a button to redeploy them. The previous key keeps working until those environments have redeployed and their old deployments have shut down, so update any applications that use the key outside Laravel Cloud before then. If no environments are attached, the previous key stops working within a few minutes. You can rotate a key again once its current rotation finishes. If a key was exposed, revoke it instead.

To revoke a key, open the key's **...** menu and select **Revoke**, then type the key's name to confirm. Revoking a key detaches it from all of its environments, and the gateway rejects it within two minutes. You can't undo this. Revoked keys remain in the list for 14 days, and you may reuse a revoked key's name for a new key.

> [!WARNING]
>
> Revoking a key that is attached to an environment breaks that environment's AI requests within two minutes. Attach a new key and deploy the environment before revoking the old one.

## Attaching a key to an environment

Attaching a key requires the **Edit environments** permission.

**1. Add the resource**

Open the environment's canvas, click **Add resource**, then choose **Model gateway**.

**2. Select or create a key**

Select one of your organization's keys, or click **New gateway key** to create one for this environment.

**3. Review and confirm**

Review the variable Laravel Cloud will inject, then click **Confirm and attach key**.

**4. Deploy the environment**

Deploy the environment for your application to receive the key.

After you attach a key, the canvas displays a **Model gateway** card with the key's name and your organization's remaining credits. To view metrics or detach the key, open the card's **...** menu.

To switch an environment to another key, detach the current key first, then attach the new one. Detaching a key stops Laravel Cloud from injecting it, but leaves the key itself active for any other environments that use it. Both changes take effect on your next deployment.

When you replicate an environment or create one from a [preview automation](https://laravel.com/cloud/docs/preview-environments), you may create a new internal key for it, with a monthly budget, share the source environment's key, or attach none. A shared key shares its budget and its revocation with every environment that uses it.

### Injected environment variables

Attaching a key injects the following variable into the environment:

```ini theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
LARAVEL_CLOUD_MODEL_GATEWAY_API_KEY=lcai_xxxxxxxxxxxx
```

Laravel Cloud encrypts the key and masks it in your environment's variables. If you already defined a custom `LARAVEL_CLOUD_MODEL_GATEWAY_API_KEY` variable, Laravel Cloud removes it when you attach the key so the injected value can take effect.

## Configuring your application

> [tab] Laravel PHP AI SDK
>
> The Laravel AI SDK includes a `laravel-cloud` driver, from version 1.5.0. Make sure your application's `config/ai.php` configuration file has a `laravel-cloud` provider:
>
> ```php theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> 'providers' => [
>     'laravel-cloud' => [
>         'driver' => 'laravel-cloud',
>         'key' => env('LARAVEL_CLOUD_MODEL_GATEWAY_API_KEY'),
>     ],
> ],
> ```
>
> Then, specify the provider and model when prompting an agent:
>
> ```php theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> agent()->prompt('Hello', provider: 'laravel-cloud', model: 'openai/gpt-5-5');
> ```
>
> The driver picks the API for you: the Messages API for Claude models and the Responses API for every other model. It supports text generation, streaming, tools, structured output, and attachments sent inline. To create embeddings, call the [embeddings endpoint](#embedding-models) directly.

> [tab] Laravel Rust AI SDK
>
> The Laravel Rust AI SDK reads your key from the `LARAVEL_CLOUD_MODEL_GATEWAY_API_KEY` environment variable. Specify the `laravel-cloud` provider and a model when prompting:
>
> ```rust theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> use laravel::ai;
>
> let response = ai::prompt("Hello")
>     .provider("laravel-cloud")
>     .model("openai/gpt-5-5")
>     .await?;
> ```

> [tab] Laravel Go AI SDK
>
> The Laravel Go AI SDK reads your key from the `LARAVEL_CLOUD_MODEL_GATEWAY_API_KEY` environment variable. Specify the `laravel-cloud` provider and a model when prompting:
>
> ```go theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> import "go.laravel.com/ai"
>
> res, err := ai.Prompt("Hello").
>     Provider(ai.Provider("laravel-cloud")).
>     Model(ai.ModelID("openai/gpt-5-5")).
>     Run(ctx)
> ```

> [tab] cURL
>
> For models that use the OpenAI Chat Completions format:
>
> ```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> curl https://gateway.laravel.cloud/v1/openai/v1/chat/completions \
>   -H "Authorization: Bearer $LARAVEL_CLOUD_MODEL_GATEWAY_API_KEY" \
>   -H "content-type: application/json" \
>   -d '{"model":"openai/gpt-5-5","messages":[{"role":"user","content":"Hello"}]}'
> ```
>
> For models that use the Anthropic Messages format:
>
> ```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> curl https://gateway.laravel.cloud/v1/anthropic/v1/messages \
>   -H "x-api-key: $LARAVEL_CLOUD_MODEL_GATEWAY_API_KEY" \
>   -H "anthropic-version: 2023-06-01" \
>   -H "content-type: application/json" \
>   -d '{"model":"claude-sonnet-5","max_tokens":1024,"messages":[{"role":"user","content":"Hello"}]}'
> ```
>
> For any chat model, through the Responses API:
>
> ```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> curl https://gateway.laravel.cloud/v1/openai/v1/responses \
>   -H "Authorization: Bearer $LARAVEL_CLOUD_MODEL_GATEWAY_API_KEY" \
>   -H "content-type: application/json" \
>   -d '{"model":"claude-sonnet-5","input":"Hello"}'
> ```
>
> For embeddings:
>
> ```sh theme={"theme":{"light":"min-light","dark":"material-theme-palenight"}}
> curl https://gateway.laravel.cloud/v1/openai/v1/embeddings \
>   -H "Authorization: Bearer $LARAVEL_CLOUD_MODEL_GATEWAY_API_KEY" \
>   -H "content-type: application/json" \
>   -d '{"model":"amazon/titan-text-embeddings-v2","input":"Hello"}'
> ```

> [tab] Other clients
>
> Any OpenAI or Anthropic SDK can call the gateway. Point the SDK's base URL at the gateway URL for the model's [API format](#api-formats), and pass your gateway key as the API key.

## Credits

The model gateway is prepaid. Your organization keeps a single credit balance, and Laravel Cloud deducts the cost of each request from it based on the tokens the request used. Gateway usage is billed separately from your plan, so your plan's included usage does not cover it.

Your remaining balance appears on the **Credits** button of the model gateway's **Overview** page and on the **Model gateway** card of every environment with an attached key. Both show a **Running low** warning when your balance drops below \$5, and **Out of credits** once it reaches zero.

### Adding credits

To add credits, click the **Credits** button on the model gateway's **Overview** page, enter an amount between $10 and $10,000, then click **Pay**. The first time you add credits or enable automatic top-up, you must accept the [model gateway terms](https://laravel.com/cloud/legal/terms#model-gateway). Credits require a card: organizations billed by manual invoice or through AWS Marketplace can't add them. Organizations that are restricted, suspended, or locked can't add credits or enable automatic top-up, though they may still turn automatic top-up off.

To prevent abuse, new organizations may add up to \$50 in credits per billing period and can't enable automatic top-up. These limits lift as your organization builds a payment history with Laravel Cloud.

### Automatic top-up

To keep your applications from running out of credits, you may have Laravel Cloud add credits automatically. Open the **Automatic top-up** tab of the credits dialog, then enter a top-up amount and a threshold. Whenever your balance falls below the threshold, Laravel Cloud charges your card for the top-up amount. Both values must be at least \$10, and you must have a balance before you enable automatic top-up.

If an automatic top-up fails, Laravel Cloud notifies you through your organization's [payment notifications](https://laravel.com/cloud/docs/notifications), and gateway requests stop once your balance runs out.

### Running out of credits

When your balance reaches zero, or your organization no longer has an active subscription, the gateway rejects requests from every key in your organization with a `402` status. Usage may go slightly past your balance before requests stop, so your balance may show a small negative amount. Your applications should handle these failures gracefully. Once you add credits, the gateway accepts requests again within two minutes, without any further action.

## Logs and metrics

The model gateway's **Overview** page charts your organization's requests, tokens, and costs over the last hour, day, 7 days, or 30 days.

The **Logs** page lists each request your applications make through the gateway, with its model, token usage, duration, cost, and HTTP status. Click a request to view its full details, including cache usage, the endpoint, and the key that made it. Requests appear about a minute after they finish.

Laravel Cloud records metadata about each request, but it never stores your prompts or the model's responses.

> [!TIP]
>
> The gateway's logs show what each request cost. [Laravel Nightwatch](https://nightwatch.laravel.com) shows where it came from, tracing each outgoing request to the gateway back to the route, job, or command that made it.

### Data retention

The gateway runs most models on Amazon Bedrock. For a few of them, AWS keeps requests for up to 30 days to detect abuse, and never shares them with the model's provider:

| Models | What AWS keeps |
| - | - |
| OpenAI's GPT-5 and GPT-6 models | Only requests its classifiers flag |
| Claude Fable models and Claude Opus 5.6 | Every request, and AWS staff may read flagged ones |

No other model keeps your requests.

## Errors

Errors from the gateway itself use the error format of the API you called, so SDKs read them as they would the provider's own. Each carries a `code`:

| Status | Code | Cause |
| - | - | - |
| 400 | `invalid_request` | The gateway doesn't support the request, such as a provider-side tool or an image URL |
| 401 | `invalid_token` | The key is missing, unknown, or revoked |
| 402 | `payment_required` | Your organization is out of credits, or the key reached its [budget](#budgets) |
| 403 | `network_not_allowed` | An [internal](#access-levels) key was used from outside Laravel Cloud |
| 403 | `organization_disabled` | Your organization's gateway access is suspended |
| 404 | `unknown_model` | The model doesn't exist, or doesn't use the endpoint's format |
| 429 | `rate_limited` | The key went over its [rate limit](#rate-limits), or one IP sent too many invalid keys |

Errors from the model pass through with the provider's status and format. Every response carries an `x-laravel-request-id` header. Include it when you contact support about a request.

## Permissions

The model gateway has its own permissions:

| Permission | Allows |
| - | - |
| View Model gateway keys | Viewing keys, as well as the gateway's overview, logs, models, and credits |
| Create Model gateway keys | Creating keys |
| Edit Model gateway keys | Renaming and rotating keys, and changing their access level and budget |
| Revoke Model gateway keys | Revoking keys |

The Admin, Manager, and Developer roles include all four permissions, while the Viewer role can only view. With [custom roles](https://laravel.com/cloud/docs/rbac#custom-roles), you may grant them separately. Attaching a key to an environment requires the **Edit environments** permission, and adding credits requires the **Edit billing** permission, which only the Admin and Finance roles include.
