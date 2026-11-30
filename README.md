# Elle's Enchanted Forest

Website and capital campaign site for an inclusive playground in Rocky River, Ohio.

Plain HTML, CSS and a little JavaScript. No frameworks or packages.

## Edit and publish

1. Edit page text in `src/pages/`.
2. Edit shared settings (contact email, donation link, partnership levels, press) at the top of `build.py`.
3. Rebuild:

   ```bash
   BASE_URL="https://YOUR-ADDRESS" python3 build.py
   ```

4. Preview locally:

   ```bash
   python3 -m http.server 8788 --directory docs
   ```

5. Check links, image text and contrast:

   ```bash
   python3 scripts/check.py
   ```

6. Commit and push. The published site is the `docs/` folder.

Do not edit the HTML files in `docs/` by hand; the build overwrites them.

## Common changes

| Change | Where |
| --- | --- |
| Hide sponsorship dollar figures | `SHOW_AMOUNTS = False` in `build.py` |
| Add a sponsor logo | `logo_wall()` in `build.py` |
| Add an event | `src/pages/events.html` |
| Add press coverage | `PRESS` in `build.py` |

## Keep these accurate

Features are labelled **Built**, **In the design** or **Priority**. Only mark something Built once it is installed and confirmed.

## Credits

Concept renderings: Little Tikes Commercial and ParkPlay Solutions (conceptual). Photographs: Elle's Enchanted Forest and family archive. Logos belong to their owners. All rights reserved; images are not licensed for reuse.
