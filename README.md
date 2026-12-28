# Live jobs starter

Build your own live jobs website from public careers boards. You choose the companies, and it updates itself every day on GitHub Pages for free.

**[See the live demo](https://advith023.github.io/live-jobs-starter/)**

<img src="images/example.png" width="640" alt="An example site: a coloured header with the title, search boxes, and a list of jobs">

*Picture made with example data.*

It's small on purpose: one Python file, one web page and one settings file. No server, no database, nothing to install.

**New here? Start with [the guide](GUIDE.md).** It shows you how to use it, learn from it and change it.

## Get your own site in five steps

1. Click **Use this template**, then **Create a new repository**. Make it public, as free GitHub Pages needs that.
2. In your new repository, go to **Settings**, then **Pages**, and set **Source** to **GitHub Actions**.
3. Open `config.json`, click the pencil, and change the title and companies.
4. Commit the change. That starts the first update.
5. Watch it on the **Actions** tab. When it turns green, your site is at `https://YOUR-NAME.github.io/YOUR-REPO/`.

Not working? See [Something not working?](#something-not-working)

## Choose your companies

Each company needs three things in `config.json`:

```json
{ "name": "Example Company", "system": "greenhouse", "board": "examplecompany" }
```

Open the company's careers page, click a job and look at the address:

| The address looks like | `system` | `board` |
|---|---|---|
| `job-boards.greenhouse.io/examplecompany/jobs/...` | `greenhouse` | `examplecompany` |
| `jobs.lever.co/examplecompany/...` | `lever` | `examplecompany` |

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
- **New South Wales isn't Wales.** Each part of a place is compared on its own, so "Wales" finds "Cardiff, Wales" but not "Sydney, New South Wales".

## Add another job system

Write one function that takes a board name and returns a list of jobs, then add it to `READERS` in `fetch_jobs.py`:

```python
def my_system(board):
    data = get_json(f"https://example.com/api/{board}")
    return [job(j["title"], j["location"], j["url"]) for j in data["jobs"]]

READERS = {"greenhouse": greenhouse, "lever": lever, "my_system": my_system}
```

## Something not working?

Open the **Actions** tab and click the newest run. Any mistakes are listed there in plain words.

| What you see | What to do |
|---|---|
| A green tick, but no website | GitHub Pages was off, so nothing was published. Go to your repository's **Settings**, then **Pages**, and set **Source** to **GitHub Actions**. Then open **Actions**, choose **Update jobs** and click **Run workflow**. |
| `publish` is grey (skipped) | The same as above. The very first run often looks like this. |
| A red cross that mentions `config.json` | There's a typing mistake near the line it names. Look for a missing comma or quote mark. The last company in the list has no comma after it. |
| A company is missing | Look for a warning on the run. The `board` name may be wrong, or the company may use a different job system. |
| "404" or "There isn't a GitHub Pages site here" | Check the address: `https://YOUR-NAME.github.io/YOUR-REPO/`, not the github.com one. |
| No jobs after setting `only_locations` | It needs the place as the company writes it. `UK` doesn't match a job listed only as `London`. |

## Good to know

- **The jobs belong to the employers.** Link to their page, don't copy whole adverts, and check each job system's terms before you use it.
- **Be polite.** Once or twice a day is plenty.
- **GitHub pauses daily updates** if a repository has no activity for 60 days. Open the Actions tab to switch them back on.

## Licence

[MIT](LICENSE). Use it, change it and build on it, but keep the copyright notice in your copy.

Made by [Advith Ashok](https://github.com/Advith023). If you build something with it, I'd love to see it.
