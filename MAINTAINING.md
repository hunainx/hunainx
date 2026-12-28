# Maintaining this profile

**To change any words, projects or links, edit [`data/profile.yml`](data/profile.yml) and push to `main`.**
The `refresh` workflow rebuilds the page, usually within a minute. Don't edit `README.md`; it is generated.

| File | Holds |
| :-- | :-- |
| `data/profile.yml` | Every word on the page: statement, titles, live projects, open-source cards, contact |
| `data/config.yml` | Colours, sizes, length of the contribution scale |
| `templates/README.md.tpl` | Order of the sections and their headings |
| `scripts/components/hero.py` | The banner |
| `scripts/components/panels.py` | The "What I build" and "From idea to live" panels |
| `scripts/components/cards.py` | The open-source cards and their drawings |

## Common changes

- **Feature another repo:** add a block under `work` with one of the drawings in `ART` (`cards.py`), or add a new drawing there. The repo must be public. Keep an even number so the two columns stay full.
- **Change a live project:** edit its block under `live`, put a screenshot in `media/src/<id>.webp`, then run `python scripts/live_cards.py` (needs Chrome, `playwright` and `pillow`) and commit `media/`. The daily workflow does not redraw these.
- **Refresh the numbers now:** Actions → refresh → Run workflow. It also runs every day.

State it, don't explain it. Keep lines short, and keep every claim true.

## Run it locally

```bash
pip install pyyaml==6.0.3 fonttools==4.63.0
python scripts/build.py
python scripts/check.py    # must print "check: OK"
```

`scripts/fetch.py` updates `data/github.json` and needs a `GITHUB_TOKEN`. Scheduled runs stop after
60 days without repo activity; re-enable them from the Actions tab.

The avatar, bio, website field and pinned repos are set at github.com/settings/profile, not here.
