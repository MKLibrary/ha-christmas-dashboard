# Contributing

Thanks for helping. Fixes, new scenes, more stations, translations and support for other plugs are all welcome.

- **Report a problem:** open an issue with your Home Assistant version, the file, and what you saw. A screenshot helps.
- **Send a change:** fork the repo, make the change on a branch, and open a pull request that says what it does and how you tested it.
- **Follow Home Assistant's [YAML style guide](https://contributors.home-assistant.io/writing/reference/yaml/).** Run `python3 scripts/ha_yaml_style.py` to fix the common cases, and `--check` to confirm.
- **Test before you send:** run Check configuration with the packages installed, and load the dashboard in Home Assistant's dark theme on a phone and a desktop. Every pull request runs the style check and Home Assistant's own `check_config` on the packages, with stand-in plugs from `tests/stub_plugs.yaml`.
- **Keep it generic:** use the example entity names (`switch.tree_left`, `sensor.christmas_energy_tree_left` and so on), never your own, and leave out anything personal: addresses, tokens, speaker or room names.
- **Scene changes** go in `scripts/christmas_scene.py`; run it so `dashboards/christmas.yaml` carries the new picture.

By contributing you agree that your work is released under the [MIT License](LICENSE).
