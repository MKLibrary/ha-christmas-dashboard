# Christmas Dashboard for Home Assistant

<p>
<img src="images/desktop.png" alt="Christmas dashboard on a desktop: night scene of a house with a candy-cane border, All on and All off buttons, four light tiles with drawn trees and C9 bulbs, and music chips" width="640">
<img src="images/phone.jpg" alt="Christmas dashboard on a phone: scene, light tiles, schedule, music, advent calendar and season energy" width="220">
</p>

A Christmas dashboard for Home Assistant that runs your lights and tracks what they cost. A night scene of a house sits at the top, and its roofline, window tree and yard trees light up while your real plugs are on. Below it are a countdown, All on and All off buttons, a tile for each display with a drawn tree or string of C9 bulbs that lights up with its plug, the schedule, Christmas radio on your speakers, an advent calendar, and the season's kWh and cost.

The full guide, with a cost calculator and the step-by-step setup, is on MK Library: **[How to Measure and Calculate What Your Christmas Lights Cost With Home Assistant](https://www.mklibrary.com/how-to-measure-christmas-lights-cost/)**.

## What's in It

| File | What it does |
|---|---|
| [`packages/christmas_energy.yaml`](packages/christmas_energy.yaml) | The list of your displays, season meters for each plug, your electric rate, total kWh and cost in your currency, a schedule with on and off times you set, an alert when a display is on but drawing nothing or its plug is offline, a cost forecast, the January 6 season end, and the November 1 reset |
| [`packages/christmas_music.yaml`](packages/christmas_music.yaml) | Optional. A speaker picker and a script that plays a Radio Browser station on it |
| [`dashboards/christmas.yaml`](dashboards/christmas.yaml) | The full dashboard: scene, snow, countdown, tiles, schedule, music, advent calendar, energy and charts |
| [`dashboards/christmas-card.yaml`](dashboards/christmas-card.yaml) | A single card with the countdown, tiles, schedule, cost and charts, for an existing dashboard |
| [`dashboards/christmas-built-in-cards.yaml`](dashboards/christmas-built-in-cards.yaml) | A view that uses only cards built into Home Assistant, no HACS needed |
| [`scripts/christmas_scene.py`](scripts/christmas_scene.py) | Draws the header scene and the tile pictures and writes them into `dashboards/christmas.yaml` |
| [`PROMPT.md`](PROMPT.md) | A prompt for Claude or ChatGPT to rewrite the files for your plugs |

## What You Need

- Home Assistant 2026.11 or later (built and tested on 2026.11.3).
- Smart plugs that report power in watts and energy in kWh, one or as many as you like. The examples use four: `roofline_lights`, `tree_indoor`, `tree_left` and `tree_right`. Tapo, Shelly and Kasa plugs all work; see the guide for outdoor-rated ones.
- For the full dashboard and the card (not the built-in view), from [HACS](https://hacs.xyz/): [Mushroom](https://github.com/piitaya/lovelace-mushroom), [card-mod](https://github.com/thomasloven/lovelace-card-mod) and [apexcharts-card](https://github.com/RomRider/apexcharts-card).
- For the music section: the Radio Browser integration and a speaker Home Assistant can play to. Tested with Sonos.
- The dashboard is styled for Home Assistant's dark theme. In the light theme, tile text is dark on dark tiles.

## Install

### Quick Start, No HACS

1. Turn on packages in `configuration.yaml`:
   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```
2. Copy [`packages/christmas_energy.yaml`](packages/christmas_energy.yaml) into `/config/packages/`. In it, fill in the `plugs` list (one line per display: name, switch, watts sensor, season meter), give each display a utility meter with its plug's kWh sensor as the source, change `USD` on the cost sensor if you pay in another currency, and put your phone's notify action in the two notify lines.
3. Check the configuration (Developer tools > YAML), restart, and set the rate and the on and off times (step 4 below).
4. Open any dashboard, Edit > + (new view) > three dots > Edit in YAML, and paste [`dashboards/christmas-built-in-cards.yaml`](dashboards/christmas-built-in-cards.yaml). Change its four light tiles to your switches.

That gives you the schedule, alerts, season kWh and cost, and the forecast with cards built into Home Assistant. The full dashboard below adds the scene, drawn tiles, music and advent calendar.

### Full Dashboard

1. **Turn on packages.** In `configuration.yaml`:
   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```
2. **Copy the package** `packages/christmas_energy.yaml` into `/config/packages/` (and `christmas_music.yaml` if you want music).
3. **Edit the package** before you restart:
   - **Your plugs:** fill in the `plugs` list on the Christmas Lights Setup sensor, one line per display with its name, switch, watts sensor and season meter. The schedule, All on and All off, alerts, totals, forecast and dashboards all read that list.
   - **Meters:** give each display a utility meter whose name matches the `meter` in its line, with the plug's kWh sensor as the source. Delete the meters you don't need.
   - **Currency:** if you don't pay in US dollars, change `USD` on the Christmas Energy Cost sensor to your currency code, such as `EUR`, `GBP` or `AUD`. The dashboards and the season-end message show that currency.
   - **Notifications:** replace `notify.mobile_app_your_phone` (two places) with your phone's notify action.

   [PROMPT.md](PROMPT.md) has a fill-in prompt for Claude or ChatGPT to do this for you.
4. Run **Developer tools > YAML > Check configuration**, restart, then **set the helpers** (Settings > Devices & services > Helpers): **Christmas Electricity Rate** to your price per kWh, such as 0.1817 (the cost stays unavailable until you do), and **Christmas Lights On** and **Christmas Lights Off** to your schedule, such as 5:00 pm and 11:00 pm. The schedule and the cost forecast both use those times, and the schedule does nothing while the two are the same.
5. **Add the font** for the full dashboard: Settings > Dashboards > three dots > Resources > Add resource, URL `https://fonts.googleapis.com/css2?family=Mountains+of+Christmas:wght@700&display=swap`, type Stylesheet. The Resources menu appears once Advanced mode is on in your user profile.
6. **Add the dashboard:** Settings > Dashboards > Add dashboard > New dashboard from scratch, open it, three dots > Edit dashboard > three dots > Raw configuration editor, and paste `dashboards/christmas.yaml`. Change each light tile's `entity:` and name to one of your switches and delete the tiles you don't need; nothing else in the dashboard names a plug. The header scene lights follow the order of the plugs list: first the roofline, second the window tree, third and fourth the yard trees.

To turn on the schedule, switch on the **Christmas Lights Schedule** automation when the lights go up. It turns itself off on January 6 and sends you the season total.

### Upgrading From an Earlier Version

Versions before December 2026 used fixed 4 pm to 8 am times, named each plug throughout the files and showed costs in dollars. When you replace the package:

- **Set Christmas Lights On and Off right after the restart.** Both start at midnight, and the schedule does nothing until they differ.
- **Copy your plugs into the `plugs` list** and keep your meter names. The meter names in the example are the same as before, so your season totals carry over.
- **Paste the dashboard again.** Old dashboards name sensors and a 16-hour forecast that the new package no longer uses.
- The rate's unit is now "per kWh". Your rate value is kept.

## Change the Scene

The house, trees and lights in the header are an SVG drawn by `scripts/christmas_scene.py`. Edit the drawing there, then run:

```sh
python3 scripts/christmas_scene.py
```

It rewrites the picture between the `scene:begin` and `scene:end` comments in `dashboards/christmas.yaml`. It also redraws the tile pictures: each `picture:` line sits under a `# xmas-icon: <name> <switch>` comment, and the tile shows the lit drawing while that switch is on. The drawings (`tree`, `tree_warm`, `c9`, `star`, `moon`, `gift`) are in the script's `ICONS` list. Each light in the picture follows a plug in the package's `plugs` list by position (first the roofline, second the window tree, third and fourth the yard trees); a part with no plug of its own lights up while any plug is on. The mapping is at the top of the header card's style. Paste the updated file into the raw configuration editor again.

## Music Stations

The chips play three Radio Browser stations: 181.FM Christmas Classics, SomaFM Christmas Lounge and Classical Christmas FM. To use another, find its station UUID on [radio-browser.info](https://www.radio-browser.info/) and put it in the chip's `station:` field. Sonos goes idle on Ogg/Opus streams, so pick MP3 or AAC stations.

## Standards

Every file follows Home Assistant's [YAML style guide](https://contributors.home-assistant.io/writing/reference/yaml/), and the packages pass Home Assistant's configuration check on 2026.11.3. Both run on every push and pull request.

## Contributing

Ideas, fixes and new scenes are welcome. Open an issue to report a problem or suggest something, or send a pull request. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE). Made by [MK Library](https://www.mklibrary.com/).
