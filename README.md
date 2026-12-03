# Christmas Dashboard for Home Assistant

A Christmas dashboard for Home Assistant that runs your lights and tracks what they cost. A night scene of a house sits at the top, and its roofline, window tree and yard trees light up while your real plugs are on. Below it are a countdown, All on and All off buttons, a tile for each display with a drawn tree or string of C9 bulbs that lights up with its plug, the schedule, Christmas radio on your speakers, an advent calendar, and the season's kWh and cost.

The full guide, with a cost calculator and the step-by-step setup, is on MK Library: **[How to Measure and Calculate What Your Christmas Lights Cost With Home Assistant](https://www.mklibrary.com/how-to-measure-christmas-lights-cost/)**.

<p>
<img src="images/desktop.png" alt="Christmas dashboard on a desktop: night scene of a house with a candy-cane border, All on and All off buttons, four light tiles with drawn trees and C9 bulbs, and music chips" width="640">
<img src="images/phone.jpg" alt="Christmas dashboard on a phone, full length: scene, light tiles, schedule, music, advent calendar, season energy and charts" width="220">
</p>

## What's in It

| File | What it does |
|---|---|
| [`packages/christmas_energy.yaml`](packages/christmas_energy.yaml) | Season meters for each plug, your electric rate, total kWh and cost, a 4 pm to 8 am schedule, an alert when a display is on but drawing nothing or its plug is offline, the January 6 season end, and the November 1 reset |
| [`packages/christmas_music.yaml`](packages/christmas_music.yaml) | Optional. A speaker picker and a script that plays a Radio Browser station on it |
| [`dashboards/christmas.yaml`](dashboards/christmas.yaml) | The full dashboard: scene, snow, countdown, tiles, schedule, music, advent calendar, energy and charts |
| [`dashboards/christmas-card.yaml`](dashboards/christmas-card.yaml) | A single card with the countdown, tiles, schedule, cost and charts, for an existing dashboard |
| [`dashboards/christmas-built-in-cards.yaml`](dashboards/christmas-built-in-cards.yaml) | A view that uses only cards built into Home Assistant, no HACS needed |
| [`scripts/christmas_scene.py`](scripts/christmas_scene.py) | Draws the header scene and the tile pictures and writes them into `dashboards/christmas.yaml` |
| [`PROMPT.md`](PROMPT.md) | A prompt for Claude or ChatGPT to rewrite the files for your plugs |

## What You Need

- Home Assistant 2026.11 or later (built and tested on 2026.11.3).
- Smart plugs that report power in watts and energy in kWh. The examples use four: `tree_left`, `tree_right`, `tree_indoor` and `roofline_lights`. Tapo, Shelly and Kasa plugs all work; see the guide for outdoor-rated ones.
- For the full dashboard and the card, from [HACS](https://hacs.xyz/): [Mushroom](https://github.com/piitaya/lovelace-mushroom), [card-mod](https://github.com/thomasloven/lovelace-card-mod) and [apexcharts-card](https://github.com/RomRider/apexcharts-card).
- For the music section: the Radio Browser integration and a speaker Home Assistant can play to. Tested with Sonos.
- The dashboard is styled for Home Assistant's dark theme. In the light theme, tile text is dark on dark tiles.

## Install

1. **Turn on packages.** In `configuration.yaml`:
   ```yaml
   homeassistant:
     packages: !include_dir_named packages
   ```
2. **Copy the package** `packages/christmas_energy.yaml` into `/config/packages/` (and `christmas_music.yaml` if you want music).
3. **Rename the entities** to match your plugs. Each package lists them at the top. With fewer displays, delete their lines everywhere, including the totals and lists. [PROMPT.md](PROMPT.md) has a fill-in prompt for Claude or ChatGPT to do the renaming for you.
4. Run **Developer tools > YAML > Check configuration**, then restart.
5. Set **Christmas Electricity Rate** to your price per kWh, such as 0.1817. The cost stays unavailable until you do.
6. **Add the font** for the full dashboard: Settings > Dashboards > three dots > Resources > Add resource, URL `https://fonts.googleapis.com/css2?family=Mountains+of+Christmas:wght@700&display=swap`, type Stylesheet. The Resources menu appears once Advanced mode is on in your user profile.
7. **Add the dashboard:** Settings > Dashboards > Add dashboard > New dashboard from scratch, open it, three dots > Edit dashboard > three dots > Raw configuration editor, and paste `dashboards/christmas.yaml`. Rename the entities in it the same way.

To turn on the schedule, switch on the **Christmas Lights Schedule** automation when the lights go up. It turns itself off on January 6 and sends you the season total.

## Change the Scene

The house, trees and lights in the header are an SVG drawn by `scripts/christmas_scene.py`. Edit the drawing there, then run:

```sh
python3 scripts/christmas_scene.py
```

It rewrites the picture between the `scene:begin` and `scene:end` comments in `dashboards/christmas.yaml`. It also redraws the tile pictures: each `picture:` line sits under a `# xmas-icon: <name> <switch>` comment, and the tile shows the lit drawing while that switch is on. The drawings (`tree`, `tree_warm`, `c9`, `star`, `moon`, `gift`) are in the script's `ICONS` list. Each light in the picture is tied to a plug through the variables at the top of the header card's style (`lr` for the indoor tree, `hr` and `hw` for the roofline, `gl` and `gr` for the yard trees). Paste the updated file into the raw configuration editor again.

## Music Stations

The chips play three Radio Browser stations: 181.FM Christmas Classics, SomaFM Christmas Lounge and Classical Christmas FM. To use another, find its station UUID on [radio-browser.info](https://www.radio-browser.info/) and put it in the chip's `station:` field. Sonos goes idle on Ogg/Opus streams, so pick MP3 or AAC stations.

## Standards

Every file follows Home Assistant's [YAML style guide](https://contributors.home-assistant.io/writing/reference/yaml/), and the packages pass Home Assistant's configuration check on 2026.11.3. Both run on every push and pull request.

## Contributing

Ideas, fixes and new scenes are welcome. Open an issue to report a problem or suggest something, or send a pull request. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE). Made by [MK Library](https://www.mklibrary.com/).
