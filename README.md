# Live jobs starter

Build your own live jobs website from public careers boards. You choose the companies, and it updates itself every day on GitHub Pages for free.

It's small on purpose: one Python file, one web page and one settings file. No server, no database, nothing to install.

## Get your own site in five steps

1. Click **Use this template**, then **Create a new repository**. Make it public, as free GitHub Pages needs that.
2. In your new repository, go to **Settings**, then **Pages**, and set **Source** to **GitHub Actions**.
3. Open `config.json`, click the pencil, and change the title and companies.
4. Commit the change. That starts the first update.
5. Watch it on the **Actions** tab. When it turns green, your site is at `https://YOUR-NAME.github.io/YOUR-REPO/`.

## Choose your companies

Each company needs three things in `config.json`:

```json
{ "name": "Khan Academy", "system": "greenhouse", "board": "khanacademy" }
```

Open the company's careers page, click a job and look at the address:

| The address looks like | `system` | `board` |
|---|---|---|
| `job-boards.greenhouse.io/khanacademy/jobs/...` | `greenhouse` | `khanacademy` |
| `jobs.lever.co/kpler/...` | `lever` | `kpler` |

If the address has `gh_jid` in it, the company uses Greenhouse. The board name is usually the company name in lower case with no spaces.

The companies already in the file are only examples. They have no connection to this project.

**Other settings**

- `title`, `tagline` and `colour` change how the site looks. `colour` is a six-digit code such as `#1f5f8b`.
- `only_locations` keeps jobs in certain places, such as `["London", "Remote"]`. Leave it as `[]` to show everything.

## Try it on your computer

You need Python 3.9 or newer.

```bash
python3 fetch_jobs.py
python3 -m http.server -d site
```

Then open `http://localhost:8000`. Run the tests with `python3 -m unittest discover tests`.

## How it works

```mermaid
flowchart LR
    A[config.json] --> B[fetch_jobs.py]
    C[Public job boards] --> B
    B --> D[site/jobs.json]
    D --> E[Your website]
```

GitHub Actions runs `fetch_jobs.py` once a day and publishes the `site` folder.

Two ideas in the code are worth knowing:

- **Silence isn't zero.** If a board can't be reached, that doesn't mean it has no jobs. The last known jobs stay up for three days with a "Not refreshed since" label.
- **New South Wales isn't Wales.** Places are compared whole, not as bits of text.

## Add another job system

Write one function that takes a board name and returns a list of jobs, then add it to `READERS` in `fetch_jobs.py`:

```python
def my_system(board):
    data = get_json(f"https://example.com/api/{board}")
    return [job(j["title"], j["location"], j["url"]) for j in data["jobs"]]

READERS = {"greenhouse": greenhouse, "lever": lever, "my_system": my_system}
```

## Good to know

- **The jobs belong to the employers.** Link to their page, don't copy whole adverts, and check each job system's terms before you use it.
- **Be polite.** Once or twice a day is plenty.
- **GitHub pauses daily updates** if a repository has no activity for 60 days. Open the Actions tab to switch them back on.

## Licence

[MIT](LICENSE). Use it, change it and build on it, but keep the copyright notice in your copy.

Made by [Advith Ashok](https://github.com/Advith023). If you build something with it, I'd love to see it.
