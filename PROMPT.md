# Set It Up With Claude or ChatGPT

An AI assistant can rename everything in these files for your plugs, drop the displays you don't have, and tell you where each file goes.

1. **Find your entity IDs.** In Home Assistant, open Settings > Devices & services > Entities and search for each plug. You need its switch, its power sensor in watts and its energy sensor in kWh. Your phone's notify action is under Developer tools > Actions; type `notify.` to list them.
2. **Start a chat** with Claude or ChatGPT and paste the prompt below with the brackets filled in.
3. **Give it the files.** Paste the package, the dashboard you want and the music package if you want music under the prompt, or, if the assistant can read web pages, give it the plain-text links below.
4. **Read what comes back before you save it.** Check that every entity ID matches one of yours, then run Developer tools > YAML > Check configuration before you restart.

## The Files as Plain Text

These links return just the file, with nothing around it, which is the easiest form for an assistant to read.

- Package: meters, cost, schedule, alerts: https://raw.githubusercontent.com/MKLibrary/ha-christmas-dashboard/main/packages/christmas_energy.yaml
- Music package (optional): https://raw.githubusercontent.com/MKLibrary/ha-christmas-dashboard/main/packages/christmas_music.yaml
- Full dashboard: https://raw.githubusercontent.com/MKLibrary/ha-christmas-dashboard/main/dashboards/christmas.yaml
- One-card dashboard: https://raw.githubusercontent.com/MKLibrary/ha-christmas-dashboard/main/dashboards/christmas-card.yaml
- Built-in cards view: https://raw.githubusercontent.com/MKLibrary/ha-christmas-dashboard/main/dashboards/christmas-built-in-cards.yaml

## The Prompt

```text
I run Home Assistant [version, from Settings > About]. Below are files from
github.com/MKLibrary/ha-christmas-dashboard: packages/christmas_energy.yaml
and [dashboards/christmas.yaml / christmas-card.yaml / christmas-built-in-cards.yaml].
Rewrite them for my setup:

Displays (switch, power sensor in W, energy sensor in kWh):
- [Porch lights]: [switch.porch_plug], [sensor.porch_plug_power], [sensor.porch_plug_energy]
- [Tree]: [switch.tree_plug], [sensor.tree_plug_power], [sensor.tree_plug_energy]
Plug brand: [Tapo / Shelly / other]. My rate: [0.18] per kWh, currency [USD / EUR / GBP / AUD].
Lights on at [4 pm], off at [11 pm]. Season ends [January 6].
Phone notifications: [notify.mobile_app_my_phone].
Music: [no music / speakers media_player.living_room and media_player.patio].

Put one line per display in the plugs list of the Christmas Lights Setup
sensor (name, switch, power sensor, season meter) and give each display a
utility meter whose name matches its line, with the energy sensor as the
source. Keep everything else reading that list rather than naming my
sensors. Set the cost sensor's unit to my currency code. In the dashboard,
point one light tile at each switch and delete the extra tiles.
Keep the utility meters with no cycle and periodically_resetting: true,
the schedule with its Home Assistant start trigger, the under-1-watt
alert, the season end and the November 1 reset.
Follow Home Assistant's YAML style guide. Then tell me where to save
each file and how to check the configuration.
```

The full guide, with a cost calculator and the manual setup, is at [mklibrary.com](https://www.mklibrary.com/how-to-measure-christmas-lights-cost/).
