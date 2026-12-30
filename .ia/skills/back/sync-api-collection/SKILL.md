---
name: sync-api-collection
description: Use to find endpoints missing from the request collection or API description and create the missing entries after confirmation. Also the reference for naming, order and folders of the collection.
---

# Sync the API collection

For Bruno, Postman, Insomnia or a checked-in OpenAPI file: use what the project has. Scope: the module named by the user, or all.

## 1. Endpoints in code

```bash
rg -n '@(Get|Post|Put|Patch|Delete)Mapping' src/main/java/<base>/<module>/entrypoint/controller
```

For each: method, full path (class prefix plus method), handler name.

## 2. Entries in the collection

```bash
find <collection>/<folder> -type f -name '*.bru'
```

## 3. Report the gaps and wait

```text
MISSING: <METHOD> <path>
  Handler: <Controller#method>
  Folder: <folder>
  Name: <Action entity>
STALE: <entry> (route or field no longer exists)
```

An entry for a new endpoint being built in the current task needs no confirmation. Bulk creation or removal does.

## 4. Create

Copy a neighbouring entry. Bruno shape:

```bru
meta {
  name: Create order
  type: http
  seq: 1
}

post {
  url: {{base_url}}/api/v1/companies/{{company_id}}/orders
  body: json
  auth: inherit
}

params:query {
  ~branch_id: {{branch_id}}
}

headers {
  Authorization: Bearer {{access_token}}
  Content-Type: application/json
}

body:json {
  {
    "customer_id": "{{customer_id}}",
    "lines": [
      {
        "product_id": "{{product_id}}",
        "quantity": 1
      }
    ]
  }
}

script:post-response {
  bru.setVar("order_id", res.body.id);
}
```

## Conventions

- File name is the action without the method prefix (`Create order`).
- Order follows the natural use: create, search, detail, update, delete.
- Every id and token is a variable; new variables are added empty to the local environment file. No secrets committed.
- Optional parameters are present but disabled.
- Body fields come from the request type, not from guesswork.
- One folder per controller or subject; follow the existing mapping. Error cases and multi-step flows go in their own folders.
- No domain documentation inside entries.

## 5. Check

If the project has a script comparing controllers and collection, run it before and after. Otherwise compare the two lists again: no missing route, no unknown body field or parameter, no hard-coded id.

## Output

Entries created, stale entries found, variables added and what was not checked.
