# Crisol 1.2.0: default standard for an HTTP API

This file holds one default standard of Crisol 1.2.0. The Crisol method states when a default applies and how a repository replaces it. This is the first version of the standard.

## Scope

The standard applies to a repository that serves an HTTP API in the REST style. It applies to each route and handler that a change adds or modifies. A repository that only calls an API, or that serves only GraphQL or gRPC, has no standard for routes.

## Standard

The standard has the following text.

```
HTTP API
1. A path names resources. A collection is a plural noun in lowercase
   kebab-case, followed by one id: /orders/{order-id}/items/{item-id}.
   No verb, no file extension, no trailing slash, at most three levels.
2. GET and HEAD change no state. PUT replaces the whole resource and
   DELETE removes it, so a repeat has the effect of one call. PATCH changes
   only the fields that it sends. POST creates in a collection.
3. An action that no other method fits is a POST to a noun below the
   resource that it changes: POST /orders/{order-id}/cancellation.
4. The status states the outcome: 201 with Location after a create, 202
   for accepted work, 204 with no body, 400 invalid input, 401 no valid
   credentials, 403 refused, 404 absent, 409 conflict with the current
   state, 429 too many requests, 5xx only for a fault of the server.
   An error is never sent with a 2xx status.
5. Every error has the one error body of the API, for a new API
   application/problem+json (RFC 9457): a stable type, a message for a
   person, and the field at fault if there is one. It holds no stack
   trace, query, internal host name or secret.
6. Field and parameter names use one case in the whole API: the case of
   the existing responses, or camelCase in a new API. An instant is an
   RFC 3339 string with an offset. An amount of money is never a binary
   float and always has an ISO 4217 currency code.
7. A GET on a collection is paged from its first release: a default and a
   maximum page size, an opaque cursor, and a next cursor that is absent
   on the last page. The body is an object with an array field. An
   unknown filter or sort field gives 400.
8. A create is a POST to the collection, and the server assigns the id.
   A partial update is a PATCH with JSON Merge Patch (RFC 7396): an
   absent field stays, null clears it.
9. A POST that creates a resource or causes an effect outside the system
   accepts an Idempotency-Key header. A repeat with the same key and body
   returns the first result. The same key with another body is refused.
10. Work that can outlast the request timeout returns 202 and the URL of
   an operation resource. A GET on it gives the state, then the result or
   the error body.
11. A released route keeps its contract. Removing or renaming a path,
   field, parameter or enum value, adding a required input, or changing a
   type or the meaning of a status needs a new version or a new route.
12. Credentials travel in the Authorization header or a cookie, never in
   the path or query. A GET never returns a secret. Every route has an
   explicit access rule, also a public one.
Test: for each route that the change adds or modifies, read only its
method and path. A reader who knows HTTP predicts what it does, whether a
retry is safe, and what a client receives on failure. The route fails if
a prediction is wrong.
Weight: a breach of lines 2, 7, 11 or 12 blocks, and so do an error with
a 2xx status (4), internals in an error (5), and an outside effect with no
key (9). Every other breach goes to the list of improvements.
```

The blocking lines are those on which a client loses data, repeats a payment, breaks, or receives what it must not see. Lines 7 and 12 give the questions Performance 3 and Security 1 to 4 of the review a line to cite.

## Decisions of the repository

The standard leaves the following points to the repository. The repository's file for the topic records the decision on each of them:

- the version scheme: a path segment, a query parameter, a header, a media type, or none;
- the case of field names and the error body of an API that exists;
- cursor or offset paging, the names of the paging parameters, and the maximum page size;
- the form of an action, as a noun below the resource or as a verb after a colon;
- creation by PUT with an id from the client;
- money as integer minor units or as a decimal amount;
- the format of an id, the filter syntax, the selection of fields, embedding, and bulk responses;
- the authentication scheme, who can call what, and whether 404 hides a refused resource;
- conditional requests, rate limits, and the headers and the period of a deprecation;
- hypermedia links.

## Existing rules

The person or the agent that prepares a repository looks for the rule that it already follows. The signals are listed with the strongest first.

1. A description file of the API, for example an OpenAPI document. Its paths, schemas and error responses are the rule.
2. A lint rule set for API descriptions. It is the standard of the repository, and the default does not apply.
3. A guideline document, a section on the API in the instruction file, or a decision record on versions or on errors.
4. The dominant pattern of the existing routes. A script lists the routes and counts the forms per point. The points are the case of paths, plural collections, a version prefix, the names of the paging parameters, the case of fields, and the form of the error body. A form that 80 percent of at least ten routes follow is the rule for that point.

The result is per point. The default supplies only the points on which the repository has no rule, and the repository's file records the rule of the routes for the others, with the counts.

No published source describes how to detect a convention. The signals and the threshold of 80 percent are proposals, and they are not tested on a repository.
