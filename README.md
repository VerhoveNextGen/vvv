# Verhoven Next Gen website

A plain HTML, CSS and JavaScript website, hosted on Netlify.

- `site/` is the website itself. Netlify publishes this folder.
- `build/build.py` generates the pages in `site/`.
- `build/set-domain.sh` runs on Netlify and puts the live web address into the pages.
- `netlify.toml` holds the Netlify settings.
- `archive/winter-program/` is the Winter Program page as it looked in fall 2026.

## Bringing back the Winter Program

It is saved in `build/build.py` but switched off. Update its dates and price there,
set `"winter_program": true` in `build/site.json`, and regenerate the pages. The page,
menu links and training card all come back.

## Making changes

Edit the text in `build/build.py`, then regenerate the pages:

    CONTACT_EMAIL=<contact email> python3 build/build.py site

Photos are in `site/assets/img/`, styles in `site/assets/css/site.css`.

This repository is public. Keep passwords and form submissions out of it.
