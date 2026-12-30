# Muzk API

The Muzk API manages to-do items and blog posts. It uses
[django-modern-rest](https://github.com/wemake-services/django-modern-rest)
with JSON request and response bodies and Pydantic schema validation.

## Base URL

During local development, the API is available at `http://127.0.0.1:8000`.
All request and response bodies use `application/json`. Send a trailing slash
in every URL. Django redirects paths without a trailing slash.

The API does not require authentication. Endpoints are exempt from CSRF checks
because no session authentication is configured.

## To-do endpoints

### List to-do items

`GET /api/todo/`

Returns all to-do items in creation order as a JSON array of
[ToDoResponse](#todoresponse) objects.

```http
GET /api/todo/ HTTP/1.1
Accept: application/json
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

[
  {
    "id": 1,
    "title": "Buy milk",
    "is_complete": false,
    "date_created": "2026-12-30T10:15:30Z"
  }
]
```

### Create a to-do item

`POST /api/todo/`

Creates a to-do item from a [ToDoCreate](#todocreate) object and returns the
created [ToDoResponse](#todoresponse) with status `201 Created`.

```http
POST /api/todo/ HTTP/1.1
Content-Type: application/json

{"title": "Buy milk"}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "id": 1,
  "title": "Buy milk",
  "is_complete": false,
  "date_created": "2026-12-30T10:15:30Z"
}
```

### Update a to-do item

`PATCH /api/todo/{id}/`

Sets the completion state of the to-do item with the given `id`. Send a
[ToDoUpdate](#todoupdate) object and receive the updated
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

`GET /post/api/get_posts/`

Returns all blog posts in creation order as a JSON array of
[PostResponse](#postresponse) objects.

```http
GET /post/api/get_posts/ HTTP/1.1
Accept: application/json
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

[
  {
    "id": 1,
    "title": "First post",
    "text": "Hello, world.",
    "date_created": "2026-12-30T10:20:00Z"
  }
]
```

### Create a blog post

`POST /post/api/get_posts/`

Creates a blog post from a [PostCreate](#postcreate) object and returns the
created [PostResponse](#postresponse) with status `201 Created`.

```http
POST /post/api/get_posts/ HTTP/1.1
Content-Type: application/json

{"title": "First post", "text": "Hello, world."}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "id": 1,
  "title": "First post",
  "text": "Hello, world.",
  "date_created": "2026-12-30T10:20:00Z"
}
```

## Data models

### ToDoCreate

Request body for `POST /api/todo/`.

| Field | Type | Required | Limits |
| --- | --- | --- | --- |
| `title` | string | Yes | 1 to 500 characters |

### ToDoUpdate

Request body for `PATCH /api/todo/{id}/`.

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `is_complete` | boolean | Yes | Completion state to set |

### ToDoResponse

Response body for to-do endpoints.

| Field | Type | Description |
| --- | --- | --- |
| `id` | integer | Unique item ID |
| `title` | string | Item title |
| `is_complete` | boolean | Completion state |
| `date_created` | string (RFC 3339) | Creation timestamp in UTC |

### PostCreate

Request body for `POST /post/api/get_posts/`.

| Field | Type | Required | Limits |
| --- | --- | --- | --- |
| `title` | string | Yes | 1 to 500 characters |
| `text` | string | Yes | 1 to 1500 characters |

### PostResponse

Response body for blog endpoints.

| Field | Type | Description |
| --- | --- | --- |
| `id` | integer | Unique post ID |
| `title` | string | Post title |
| `text` | string | Post body |
| `date_created` | string (RFC 3339) | Creation timestamp in UTC |

## Errors

Invalid request bodies return `400 Bad Request` with a structured error
payload. Missing to-do items return `404 Not Found` with the same format.

```json
{
  "detail": [
    {
      "msg": "To-do item 42 does not exist.",
      "type": "not_found"
    }
  ]
}
```

Each entry in `detail` contains a `msg` string, an error `type`, and an
optional `loc` array that identifies the invalid field.

## Interactive documentation

DMR generates an OpenAPI 3.1 schema from the controllers and Pydantic models:

* `/docs/openapi.json` serves the raw schema.
* `/docs/swagger/` serves Swagger UI.
* `/docs/redoc/` serves Redoc.

Export the schema to a file with `uv run python manage.py dmr_export_schema
muzk.urls.schema --indent 2` from the `muzk` directory.

## See also

* [README.md](../README.md) for installation and local setup.
* [Google developer documentation style guide](https://developers.google.com/style)
  and the [Google documentation guide](https://google.github.io/styleguide/docguide/)
  for the conventions used in these docs.
