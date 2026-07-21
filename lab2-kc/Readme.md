## Use Knowledge Catalog with MCP

A Model Context Protocol (MCP) server acts as a proxy between an external service that provides context, data, or capabilities to a Large Language Model (LLM) or AI application. MCP servers connect AI applications to external systems such as databases and web services, translating their responses into a format that the AI application can understand.

In your AI application, look for a way to add or connect to a local/remote MCP server. For the Knowledge Catalog MCP server, enter the following as required:

- Server name: Knowledge Catalog MCP server
- Server URL or Endpoint.
- Transport: HTTP
- Authentication details: Depending on how you want to authenticate, you can enter your Google Cloud credentials, your OAuth Client ID and secret, or an agent identity and credentials. For more information about authentication, see Authenticate to MCP servers.
- OAuth scope: the OAuth 2.0 scope that you want to use when connecting to the Knowledge Catalog MCP server.


### Permissions
Give permission to the user (or the service account) to use Knowledge Catalog and mcp toolsuser permissions.

```
export PROJECT_ID=<<PROJECT_ID>>
for role in "roles/mcp.toolUser" "roles/dataplex.catalogAdmin"; do \
  gcloud projects add-iam-policy-binding PROJECT_ID \
    --member="PRINCIPAL" \
    --role="$role"; \
done
```

### Download and Start MCP Toolbox


- Download the toolbox based on [your operating system](https://github.com/googleapis/mcp-toolbox/releases). 
```
curl -O https://storage.googleapis.com/mcp-toolbox-for-databases/v1.6.0/darwin/arm64/toolbox
chmod +x toolbox
./toolbox --version
```

- Create a toolfile to start using kc tools with mcp

```
cat <<EOF >> tools.yaml
sources:
  my_lineage:
    type: datalineage
    project: "${PROJECT_ID}$"

tools:
  search_lineage:
    type: datalineage-search-lineage
    source: my_lineage
EOF
```

- Authenticate and Start toolbox locally

```
export BIGQUERY_PROJECT=<bigquery_project_id>
export DATAPLEX_PROJECT=<dataplex_project_id>
gcloud auth application-default login
./toolbox --prebuilt bigquery --prebuilt dataplex   --tools-files=tools.yaml --port 5000 --address 0.0.0.0
```


#### search_entries — semantic search across all entry types

```
curl --location 'http://localhost:5000/mcp' --header 'content-type: application/json' --header 'accept: application/json' --data '{ 
  "method": "tools/call", 
  "params": { 
    "name": "search_entries", 
    "arguments": { 
      "projectId": "${PROJECT_ID}", 
      "query": "type:table" 
    } 
  }, 
  "jsonrpc": "2.0", 
  "id": 1 
}'
```

#### lookup_context

Use [LookupContext](https://docs.cloud.google.com/dataplex/docs/reference/mcp/tools_list/lookup_context) (recommended for general LLM reasoning) when you need a pre-formatted, easy-to-read YAML summary of the resource's metadata, schema, and quality to answer user questions or plan queries. - Use LookupEntry when you need to programmatically inspect the raw structure, retrieve specific raw aspect payloads, or prepare to update aspects.

The following sample demonstrate how to use curl to invoke the lookup_context MCP tool.


```
curl --location 'http://localhost:5000/mcp' \
--header 'content-type: application/json' \
--header 'accept: application/json, text/event-stream' \
--data '{ 
"method": "tools/call", 
"params": { 
  "name": "lookup_context", 
  "arguments": { 
      "projectId": "${PROJECT_ID}", 
      "location": "us", 
      "resources": [ 
        "projects/${PROJECT_ID}/locations/us/entryGroups/@bigquery/entries/bigquery.googleapis.com/projects/${PROJECT_ID}/datasets/${DATASET_NAME}$/tables/${TABLE_NAME}" 
  ] 
  } 
}, 
"jsonrpc": "2.0", 
"id": 1 
}'
```
#### [search_lineage](https://docs.cloud.google.com/dataplex/docs/reference/data-lineage/mcp)
Performs a breadth-first search (upstream or downstream) to retrieve lineage links for an asset identified by its Fully Qualified Name (FQN). Supports Column-Level Lineage (CLL), including wildcards to retrieve all CLL for an entity FQN.

```
curl --location 'http://localhost:5000/mcp' \
--header 'content-type: application/json' 
--header 'accept: application/json, text/event-stream' 
--data '{ 
  "method": "tools/call", 
  "params": { 
    "name": "search_lineage", 
    "arguments": { 
      "projectId": "${PROJECT_ID}", 
      "locations": ["us"], 
      "root_entities": [ 
        {
          "fully_qualified_name": "bigquery.googleapis.com/projects/${PROJECT_ID}/datasets/${DATASET}$/tables/${TABLE_NAME}" 
        } 
      ],
      "direction": "DOWNSTREAM",
      "maxDepth": 5   
       } 
  }, 
  "jsonrpc": "2.0", 
  "id": 1 
}'

```