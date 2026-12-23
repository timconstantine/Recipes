# Recipes

Recipes transcribed from photos, published as pages that recipe apps such as
AnyList can import. Each page carries [schema.org Recipe](https://schema.org/Recipe)
data as JSON-LD.

- `recipes/*.json`: one file per recipe; the file name becomes the URL
- `build.py`: checks the recipes and writes the site to `docs/` (`python3 build.py`)
- `add_photo.py`: shrinks a photo and strips its metadata for publishing
- `docs/`: the generated site; don't edit by hand

GitHub Pages serves the `docs/` folder on `main`:
https://timconstantine.github.io/Recipes/
