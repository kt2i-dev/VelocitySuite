# Velocity Suite mockups

Clickable HTML mockups and build notes for KT2i's **Velocity Suite for Manufacturing**: Manufacturing
Operations Management applications on OutSystems, in five sectors (Quality / Engineering, Supply Chain /
Logistics, Production / Maintenance, Safety / Environment, Workforce / Training). The first solution is
**Quality Event & Corrective Action Management** (CAPA / SCAR / MRB / NCR) in Quality / Engineering.

Page content comes from the solution documents (overview deck, executive summary, solution brief, case
study, functional specification, UI/UX specification), not from new wording.

Everything here is public and all data in the mockups is fictional.

## Viewing

Locally: open `docs/index.html` in a browser, or serve the folder:

```bash
python3 -m http.server -d docs 8000
```

**Live site (no login): https://kt2i-dev.github.io/VelocitySuite/** — GitHub Pages serves the `docs/` folder of `main` (repo **Settings → Pages → Deploy from a
branch → main / docs**). No build step and no workflow.

## Layout

| Path | What it is |
|---|---|
| `docs/index.html` | Start page: the standards (About, Button standard, Details/Edit Screen Template, Custom widgets), a tile per sector, then the review checklist and recent updates |
| `docs/updates.html` | **Recent updates**, newest first. Add a dated entry with each change and update the "last updated" date on the start page's tile |
| `docs/about.html` | About Velocity Suite |
| `docs/<sector>/index.html` | A sector's page: its About tile, then a tile per solution. Sectors: `quality-engineering`, `supply-chain-logistics`, `production-maintenance`, `safety-environment`, `workforce-training` |
| `docs/<sector>/about.html` | About the sector (Quality / Engineering and Supply Chain / Logistics so far) |
| `docs/<sector>/<solution>/index.html` | A solution's page: its About tile, then its screens |
| `docs/quality-engineering/quality-event-capa/` | Quality Event & Corrective Action Management: its page, About, and data model |
| `docs/manufacturing/` | Redirects only: the site's first links, before the sectors were set up |
| `docs/assets/site.css` | Shared styles for every page |
| `docs/buttons.html`, `docs/widgets.html` | The Button standard and Custom widgets |
| `docs/theme.html`, `docs/template.html`, `docs/review.html` | Theme conventions, the Details/Edit Screen Template and the Review checklist |
| `docs/assets/app.css`, `docs/assets/icons.svg` | The app stylesheet (app-* classes and tokens) and Phosphor-named icons the screen mockups use |
| `tools/build_buttons.py` | Builds the Button standard page. Edit the button list there and rerun it |
| `tools/build_screens.py` | Builds the screen mockups in `quality-event-capa/` (sign-in, home, Quality Event, NCR list and workspace, MRB, CAPA). Edit there and rerun it |
| `tools/build_screens_more.py` | Builds the rest of the screens in `quality-event-capa/` (Create / Edit Quality Event, Lot Trace, SCAR list and workspace, Supplier Portal, My Actions, Administration, Quality Assistant, Quality agents) and links them into the screens above. It reuses `build_screens.py` and writes only its own files. Edit there and rerun it |
| `tools/build_icons.py` | Builds `docs/assets/icons.svg` from the button icons plus the menu and status icons |
| `tools/build_data_model.py` | Builds the Quality Event & CAPA data model page from `tools/data/model.json`. Groups, descriptions and design notes are in the script; rerun it rather than editing `data-model.html` |
| `tools/mock_data.py` | Picklists (read from `model.json`) and the demo records that more than one screen shows |
| `tools/check_site.py` | Rebuilds the site in a temporary folder and fails if a committed page differs from its generator, a link or anchor is broken, or a mockup shows a picklist value that isn’t in `model.json`. Run it before committing |
| `tools/make_model_json.py` | Refreshes `tools/data/model.json` (names, types, mandatory flags, lookup records) from the live model, after a publish that changes it |

## Coming soon

The Quality Event & CAPA solution has no tiles left in this state. The other four sectors' solutions still do.

A page without enough detail yet is a disabled tile (`<div class="tile disabled" aria-disabled="true">`
with a `<span class="soon">Coming soon</span>` badge) rather than a link. When its page is built, turn
the `div` back into an `<a class="tile" href="…">` and drop the badge.
