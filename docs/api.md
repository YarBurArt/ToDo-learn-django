# Muzk API

The Muzk API manages to-do items and blog posts. It uses
[django-modern-rest](https://github.com/wemake-services/django-modern-rest)
with JSON or MessagePack bodies and msgspec schema validation.

## Base URL and headers

During local development, the API is available at `http://127.0.0.1:8000`.
Send a trailing slash in every URL. Django redirects paths without a trailing
slash.

Success responses use `application/json`. Send `Accept: application/msgpack`
or `Content-Type: application/msgpack` to use MessagePack instead. Send
`Accept: application/problem+json` to receive RFC 9457 Problem JSON error
responses; otherwise, errors use `application/json`. Every response includes
`Cache-Control: no-store` and `Vary: Accept`.

The API does not require authentication. Endpoints are exempt from CSRF checks
because no session authentication is configured.

## To-do endpoints

### List to-do items

`GET /api/todo/`

Returns a `ToDoPage` object with up to `limit` items in ascending ID order.
The `next` field contains the absolute URL of the next page, or `null` on the
last page.

| Query parameter | Type | Default | Limits |
| --- | --- | --- | --- |
| `limit` | integer | `100` | 1 to 500 |
| `cursor` | string | none | Opaque token from `next` |

```http
GET /api/todo/?limit=2 HTTP/1.1
Accept: application/json
```

```http
HTTP/1.1 200 OK
Content-Type: application/json
Cache-Control: no-store
Vary: Accept

{
  "items": [
    {
      "id": 1,
      "title": "Buy milk",
      "is_complete": false,
      "date_created": "2026-12-30T10:15:30Z"
    }
  ],
  "next": "http://127.0.0.1:8000/api/todo/?limit=2&cursor=MQ"
}
```

`HEAD /api/todo/` returns the same headers with an empty body. An invalid
`limit` or `cursor` returns `400 Bad Request`.

### Create a to-do item

`POST /api/todo/`

Creates a to-do item from a [ToDoCreate](#todocreate) object. Returns the
created [ToDoResponse](#todoresponse) with status `201 Created` and the item
URL in the `Location` header. Strip surrounding whitespace from `title` before
validation, so blank titles fail with `400 Bad Request`.

```http
POST /api/todo/ HTTP/1.1
Content-Type: application/json

{"title": "Buy milk"}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json
Location: /api/todo/1/

{
  "id": 1,
  "title": "Buy milk",
  "is_complete": false,
  "date_created": "2026-12-30T10:15:30Z"
}
```

### Get a to-do item

`GET /api/todo/{id}/`

Returns the [ToDoResponse](#todoresponse) with the given `id`, or
`404 Not Found`.

### Update a to-do item

`PATCH /api/todo/{id}/`

Applies a JSON Merge Patch document to the to-do item with the given `id`.
Send a [ToDoUpdate](#todoupdate) object and receive the updated
[ToDoResponse](#todoresponse).

```http
PATCH /api/todo/1/ HTTP/1.1
Content-Type: application/json

{"is_complete": true}
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "id": 1,
  "title": "Buy milk",
  "is_complete": true,
  "date_created": "2026-12-30T10:15:30Z"
}
```

Returns `404 Not Found` if no to-do item has the given `id`.

### Delete a to-do item

`DELETE /api/todo/{id}/`

Deletes the to-do item with the given `id` and returns `204 No Content` with an
empty body. Returns `404 Not Found` if no to-do item has the given `id`.

```http
DELETE /api/todo/1/ HTTP/1.1
```

```http
HTTP/1.1 204 No Content
```

## Blog endpoints

### List blog posts

`GET /api/posts/`

Returns a `PostPage` object with up to `limit` posts in ascending ID order.
It accepts the same `limit` and `cursor` query parameters as
[List to-do items](#list-to-do-items). `HEAD /api/posts/` returns the same
headers with an empty body.

```http
GET /api/posts/ HTTP/1.1
Accept: application/json
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "items": [
    {
      "id": 1,
      "title": "First post",
      "text": "Hello, world.",
      "date_created": "2026-12-30T10:20:00Z"
    }
  ],
  "next": null
}
```

### Create a blog post

`POST /api/posts/`

Creates a blog post from a [PostCreate](#postcreate) object. Returns the
created [PostResponse](#postresponse) with status `201 Created` and the post
URL in the `Location` header. Surrounding whitespace is stripped from `title`
and `text` before validation.

```http
POST /api/posts/ HTTP/1.1
Content-Type: application/json

{"title": "First post", "text": "Hello, world."}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json
Location: /api/posts/1/

{
  "id": 1,
  "title": "First post",
  "text": "Hello, world.",
  "date_created": "2026-12-30T10:20:00Z"
}
```

### Get a blog post

`GET /api/posts/{id}/`

Returns the [PostResponse](#postresponse) with the given `id`, or
`404 Not Found`.

## Data models

### ToDoCreate

Request body for `POST /api/todo/`.

| Field | Type | Required | Limits |
| --- | --- | --- | --- |
| `title` | string | Yes | 1 to 500 characters after stripping whitespace |

### ToDoUpdate

JSON Merge Patch body for `PATCH /api/todo/{id}/`.

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `is_complete` | boolean | Yes | Completion state to set |

### ToDoResponse

Item object in `ToDoPage.items`, and the body of `GET` and `PATCH` on a single
to-do item.

| Field | Type | Description |
| --- | --- | --- |
| `id` | integer | Unique item ID |
| `title` | string | Item title |
| `is_complete` | boolean | Completion state |
| `date_created` | string (RFC 3339) | Creation timestamp in UTC |

### ToDoPage

Response body for `GET /api/todo/`.

| Field | Type | Description |
| --- | --- | --- |
| `items` | array of `ToDoResponse` | Items on this page |
| `next` | string or `null` | Absolute URL of the next page |

### PostCreate

Request body for `POST /api/posts/`.

| Field | Type | Required | Limits |
| --- | --- | --- | --- |
| `title` | string | Yes | 1 to 500 characters after stripping whitespace |
| `text` | string | Yes | 1 to 1500 characters after stripping whitespace |

### PostResponse

Post object in `PostPage.items`, and the body of `GET /api/posts/{id}/`.

| Field | Type | Description |
| --- | --- | --- |
| `id` | integer | Unique post ID |
| `title` | string | Post title |
| `text` | string | Post body |
| `date_created` | string (RFC 3339) | Creation timestamp in UTC |

### PostPage

Response body for `GET /api/posts/`.

| Field | Type | Description |
| --- | --- | --- |
| `items` | array of `PostResponse` | Posts on this page |
| `next` | string or `null` | Absolute URL of the next page |

## Errors

Client errors return `400 Bad Request` for invalid requests and `404 Not Found`
for missing resources. Send `Accept: application/problem+json` to receive
Problem JSON as defined in RFC 9457.

```http
PATCH /api/todo/42/ HTTP/1.1
Content-Type: application/json
Accept: application/problem+json

{"is_complete": true}
```

```http
HTTP/1.1 404 Not Found
Content-Type: application/problem+json
Cache-Control: no-store
Vary: Accept

{
  "detail": "To-do item 42 does not exist.",
  "status": 404,
  "type": "about:blank",
  "title": "Not Found",
  "instance": "/api/todo/42/"
}
```

Unmatched API URLs also return Problem JSON when `DEBUG` is `False`.

## Interactive documentation

DMR generates an OpenAPI 3.1 schema from the controllers and msgspec models:

* `/docs/openapi.json` serves the raw schema.
* `/docs/swagger/` serves Swagger UI.
* `/docs/redoc/` serves Redoc.

Export the schema to a file with `uv run python manage.py dmr_export_schema
muzk.urls.schema --indent 2` from the `muzk` directory.

## See also

* [README.md](../README.md) for installation and local setup.
* [Zalando RESTful API Guidelines](https://github.com/zalando/restful-api-guidelines)
  for the API design rules used in this review.
* [Google developer documentation style guide](https://developers.google.com/style)
  and the [Google documentation guide](https://google.github.io/styleguide/docguide/)
  for the conventions used in these docs.
