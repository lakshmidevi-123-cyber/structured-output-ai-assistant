# Provider embedding index pseudocode

```text
records = load_fictional_workshops()
model = configured_provider_model()  # e.g. OpenAI embedding model or Gemini embedding model
index_metadata = {
  "provider": selected_provider,
  "model": model,
  "dimensions": provider_embedding_dimensions,
  "created_at": current_timestamp
}

for record in records:
    vector = provider.embed(record.title + "\n" + record.description)
    vector_store.upsert(
        id=record.id,
        vector=vector,
        metadata={"title": record.title, "category": record.category, "date": record.date,
                  "embedding_provider": selected_provider, "embedding_model": model}
    )

query_vector = provider.embed(user_query, model=model)
matches = vector_store.search(query_vector, top_k=5,
    filter={"category": optional_category, "date": optional_date})
```

Store `title`, `category`, `date`, and stable record ID as metadata for display and filtering. Embed the title and description as searchable content. Record the provider and model in both index-level metadata and each vector record so vectors from incompatible models are never mixed silently. This folder does not call either provider; this is pseudocode only.
