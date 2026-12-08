# The Rhône Glacier in Blocks of Ice

**Team:** Sofía Montalbetti Otondo & Yulha Sturny

## Description

An interactive data visualization that turns the yearly ice loss of the Rhône Glacier into isometric blocks of ice: each block is the volume of ice the glacier lost (or gained) in one measured year, from 1885–1909 and 2007–2026. Placed next to familiar Swiss landmarks on a 100 m grid, the blocks make the scale of the melt tangible. Visitors can arrange the years in different ways, compare the five largest monitored Swiss glaciers, and move and stack the blocks freely in "Free mode".

## How to run

This is a fully static website (plain HTML, CSS and JavaScript, no build step). Open `index.html` through any static web server or host, for example Netlify Drop. All data is embedded in `index.html`; the font is in `fonts/`.

## Data sources and credits

- **Mass balance data:** GLAMOS (2026). Swiss Glacier Mass Balance, release 2026, Glacier Monitoring Switzerland, doi:10.18750/massbalance.2026.r2026 (file "massbalance_observation").
- **Glacier shapes, lengths, elevations:** GLAMOS, Swiss Glacier Inventory 2016 (release 2020), doi:10.18750/inventory.sgi2016.r2020.
- **Glacier reference volumes (2016):** GLAMOS, The Swiss Glaciers 2019/20 and 2020/21, Table 8.2.
- **National border and municipalities:** © swisstopo (swissBOUNDARIES3D).
- **Landmarks:** approximate, publicly known measurements (not GLAMOS data), simplified shapes.
- **Font:** Inter Tight by The Inter Project Authors, SIL Open Font License 1.1 (see `fonts/ofl.txt`).
- **Libraries:** none. All graphics are drawn with plain SVG and JavaScript.
