# Adding recipes from photos

1. Read every photo. Several photos may be one recipe; ask if the grouping is unclear.
2. Write `recipes/<slug>.json`, using an existing recipe as the model. `ingredients` and
   `steps` are lists of `{"section", "items"}`; use `null` for no section heading.
   - Copy quantities and units exactly, with plain fractions ("1 1/2 cups").
   - Leave out times or yield that the photo doesn't give. Never guess a value.
   - For cookbooks and other published sources, put the steps in our own words and
     credit the book in `source`.
3. Run `python3 build.py`.
4. Show the user the full transcription and list anything hard to read. Publish only
   after they approve it.
5. Commit the JSON and `docs/` together and push to `main`, which publishes the site. The
   owner has agreed to this for each recipe they approve. Then give them the recipe's URL.

This repo and site are public. Don't commit the source photos. Finished-dish pictures
go in `recipes/images/`, only when the user supplies one for publishing.
Keep a recipe's file name once published, because its URL depends on it.
