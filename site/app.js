// Loads jobs.json, then filters and draws the list. No libraries, no tracking.
const $ = (id) => document.getElementById(id);
const PAGE = 30;
let jobs = [], shown = PAGE;

const day = (iso) => new Date(iso).toLocaleDateString(undefined, { day: "numeric", month: "short", year: "numeric" });

// textContent, never innerHTML: job titles come from other websites, so they are treated as plain text
function add(parent, tag, text, cls) {
  const el = document.createElement(tag);
  el.textContent = text;
  if (cls) el.className = cls;
  parent.append(el);
  return el;
}

// Same idea as place_matches in fetch_jobs.py: "Wales" finds "Cardiff, Wales" but not "Sydney, New South Wales".
// Each part of a location has to start with what was typed, so "Lon" still finds "London".
const places = (text) => text.toLowerCase().split(/[,;/|•()]| - | or /).map((p) => p.trim()).filter(Boolean);
const inPlace = (location, typed) => { const parts = places(location); return places(typed).every((t) => parts.some((p) => p.startsWith(t))); };

function matching() {
  const words = $("q").value.toLowerCase().split(/\s+/).filter(Boolean);
  const place = $("place").value;
  return jobs.filter((j) => {
    const text = (j.title + " " + j.company).toLowerCase();
    return words.every((w) => text.includes(w))
      && inPlace(j.location, place)
      && (!$("company").value || j.company === $("company").value)
      && (!$("remote").checked || j.remote);
  });
}

function draw() {
  const found = matching();
  $("count").textContent = found.length ? `${found.length} ${found.length === 1 ? "job" : "jobs"}` : "No jobs match. Try a broader search.";
  $("jobs").replaceChildren();
  for (const j of found.slice(0, shown)) {
    const li = document.createElement("li");
    const link = add(li, "a", j.title);
    link.href = j.url; link.target = "_blank"; link.rel = "noopener";
    add(li, "strong", j.company);
    const details = add(li, "p", "", "details");
    if (j.location) add(details, "span", j.location);
    if (j.remote && !/\bremote\b/i.test(j.location)) add(details, "span", "Remote", "tag");
    if (j.posted) add(details, "span", "Posted " + day(j.posted));
    if (j.last_seen) add(details, "span", "Not refreshed since " + day(j.last_seen), "tag");
    $("jobs").append(li);
  }
  $("more").hidden = found.length <= shown;
}

$("filters").addEventListener("input", () => { shown = PAGE; draw(); });
$("filters").addEventListener("submit", (e) => e.preventDefault());
$("more").addEventListener("click", () => { shown += PAGE; draw(); });

fetch("jobs.json", { cache: "no-cache" })
  .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
  .then((data) => {
    jobs = data.jobs;
    document.title = $("title").textContent = data.title;
    $("tagline").textContent = `${data.tagline} Updated ${day(data.updated)}.`.trim();
    if (/^#[0-9a-f]{6}$/i.test(data.colour)) document.documentElement.style.setProperty("--main", data.colour);
    [...new Set(jobs.map((j) => j.company))].sort().forEach((c) => add($("company"), "option", c).value = c);
    draw();
  })
  .catch(() => { $("count").textContent = "Couldn't load the jobs. Run fetch_jobs.py first, or try again in a minute."; });
