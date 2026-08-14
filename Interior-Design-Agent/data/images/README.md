# data/images/

This folder is intentionally empty in the starter project.

Add one photo per row of `data/metadata.csv`, named to match the
`image_path` column exactly — for example:

```
data/images/living_01.jpg
data/images/bedroom_01.jpg
data/images/kitchen_01.jpg
...
```

You can use your own photos, a licensed interior-design dataset, or
images you have the rights to redistribute. The pipeline is resilient
to missing files: `vector_store.py` will skip image embeddings for any
row whose photo isn't found (and log a warning) while still indexing
the text side, so the app keeps working on text-only retrieval until
you add photos.

Once the images are in place, (re)build the index with:

```
python vector_store.py
```
