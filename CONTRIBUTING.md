# Contributing

Thanks for sharing your work! There are two ways to add an artifact.

## Option A: open an issue (no code)

Use the **[Submit an artifact](../../issues/new?template=submit-artifact.yml)** form. A maintainer will add it.

## Option B: pull request

Add an object to the array in [`data/artifacts.json`](data/artifacts.json):

```json
{
  "title": "Paper Crane",
  "url": "https://claude.ai/artifact/LFpDv6knDYutEPLsqvay9F",
  "description": "One sentence about what it does.",
  "category": "other",
  "source": "community",
  "publisher": {
    "handle": "shawnwitschen",
    "type": "user",
    "x": "ShawnWitschen"
  },
  "shared_in": "https://x.com/ShawnWitschen/status/2130783592724758975"
}
```

| Field | Required | Notes |
|---|---|---|
| `title` | ✅ | The artifact's name |
| `url` | ✅ | Public link, `https://claude.ai/artifact/<id>` (drop any `?only=` part) |
| `description` | – | One sentence, max 200 characters |
| `category` | ✅ | `featured`, `team-tools`, `creative-tools`, `personal-tools`, `learning`, `places`, `play`, `business`, `other` |
| `source` | ✅ | `community` for your submissions. `explore` is only for artifacts listed on claude.ai/explore |
| `publisher.handle` | ✅* | Your Claude username, as in `claude.ai/u/<handle>` (*or give `publisher.x` if you have no public profile) |
| `publisher.type` | ✅ | `user`, or `anthropic` for Anthropic staff |
| `publisher.x` | – | Your X/Twitter handle |
| `shared_in` | – | Link to the post where you announced it |

Then run:

```bash
python scripts/build_readme.py
```

and commit both `data/artifacts.json` and `README.md`. (If you forget, the GitHub Action will tell you.)

## Rules

- Link only to **public** artifacts you made, or that are listed on claude.ai/explore.
- No artifacts that impersonate real brands, collect passwords or payment details, or contain harmful content.
- One artifact per entry; no duplicates.
