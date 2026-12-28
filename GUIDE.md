# The guide

Not sure where to start? Pick what you want to do.

| I want to... | Go to |
|---|---|
| Get my own site live | [Use it](#use-it) |
| Understand how it works | [Learn from it](#learn-from-it) |
| Practise by changing things | [Try it](#try-it) |
| Fix something | [Stuck?](#stuck) |

## Use it

Everything here happens on the GitHub website. There's nothing to install.

1. **Copy it.** On the main page, click **Use this template**, then **Create a new repository**. Choose **Public**.
2. **Switch on your website.** In your new repository, go to **Settings**, then **Pages**, and set **Source** to **GitHub Actions**.
3. **Make it yours.** Open `config.json`, click the pencil and change these:

   | Setting | What it does |
   |---|---|
   | `title` | The big name at the top |
   | `tagline` | The line under it |
   | `colour` | The main colour, as a six-digit code such as `#1b7f4b` |
   | `companies` | Whose jobs to show. See [how to find a company's board name](README.md#choose-your-companies) |

4. **Save it.** Click **Commit changes**. That starts the first update.
5. **See it live.** Open the **Actions** tab. When the newest run has a green tick, your site is at `https://YOUR-NAME.github.io/YOUR-REPO/`.

From then on it updates once a day by itself.

## Learn from it

Read the files in this order. Each one leads to the next.

| Order | File | What it does | What you can learn |
|---|---|---|---|
| 1 | [`config.json`](config.json) | Holds your choices | Keeping settings apart from code |
| 2 | [`fetch_jobs.py`](fetch_jobs.py) | Gets the jobs and writes `site/jobs.json` | Reading data from the web with Python |
| 3 | [`site/index.html`](site/index.html) | The parts of the page | How a web page is put together |
| 4 | [`site/style.css`](site/style.css) | The colours, spacing and shapes | Styling, and dark mode |
| 5 | [`site/app.js`](site/app.js) | Loads the jobs, searches and filters them | Making a page respond to people |
| 6 | [`update.yml`](.github/workflows/update.yml) | Runs the tests, gets the jobs and publishes the site | Getting GitHub to do work for you |
| 7 | [`tests/test_fetch_jobs.py`](tests/test_fetch_jobs.py) | Checks the Python code still works | Testing code without using the internet |

In `fetch_jobs.py`, start at `main()` near the bottom, then look up each function as it's used.

## Try it

Small challenges, easiest first. If something breaks, your old version is safe in the repository's history.

**1. Change the colour.** Put a new code in `colour` in `config.json`.

**2. Add a company.** Find its board name and add a line to `companies`. Every line except the last needs a comma after it.

**3. Show one place only.** Set `only_locations` to `["London"]`, or a place where your companies have jobs.

**4. Make the corners rounder.** In `site/style.css`, find the line that starts with `li {` and change `border-radius`.

**5. Add a "Posted this week" tick box.** Try it yourself first.

<details>
<summary>Show me how</summary>

In `site/index.html`, add this under the "Remote only" line:

```html
<label class="tick"><input id="week" type="checkbox"> Posted this week</label>
```

In `site/app.js`, find the line with `$("remote").checked` and swap it for these two:

```js
      && (!$("remote").checked || j.remote)
      && (!$("week").checked || (j.posted && Date.now() - new Date(j.posted) < 7 * 24 * 60 * 60 * 1000));
```

</details>

**6. Add another job system.** The hardest one. The [README shows you where to start](README.md#add-another-job-system).

## Stuck?

- Open the **Actions** tab and click the newest run. Any mistakes are listed there in plain words.
- Check the [list of common problems](README.md#something-not-working).
- Still stuck? [Open an issue](https://github.com/Advith023/live-jobs-starter/issues) and say what you tried and what you saw.

Built something with it? I'd love to see it.
