# Licence — Air-mes Remote Agent

Copyright 2026 LordZNC (<https://github.com/Lord-ZuzurNC>)

ARA has several licences, one per part. The `LICENSE` file in each folder holds the full text and covers everything in that folder.

| Part                              | Folder                       | Licence                                                                | In short                                                                   |
| --------------------------------- | ---------------------------- | ---------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| Pendant firmware                  | [`firmware/`](firmware/)     | [MIT](firmware/LICENSE)                                                | Reuse it freely, keep the copyright notice                                 |
| Android companion app             | [`app/`](app/)               | [MIT](app/LICENSE)                                                     | Same                                                                       |
| Bridge on the computer            | [`bridge/`](bridge/)         | [MIT](bridge/LICENSE)                                                  | Same                                                                       |
| Circuit board and its scripts     | [`models/pcb/`](models/pcb/) | [CERN-OHL-S-2.0](models/pcb/LICENSE)                                   | Make, sell and modify it; share the source of the versions you distribute  |
| Case and other 3D models          | [`models/case/`](models/case/) | [CC-BY-SA-4.0](models/case/LICENSE)                                  | Remix it, credit the author, share under the same licence                  |
| Documentation                     | [`docs/`](docs/)             | [CC-BY-SA-4.0](docs/LICENSE)                                           | Same                                                                       |

Files outside these folders, such as the main README, follow the documentation licence. The GitHub workflows follow the MIT licence of the firmware.

The "In short" column is a summary. The licence texts are what applies.

## Not covered

- **Third-party material** keeps its own licence. The KiCad library symbols and footprints used in the board files are CC-BY-SA-4.0 with the KiCad libraries' design exception. Zephyr, Nordic's SDK, the speech engines and their models will be credited where they are used.
- **The bought parts** shown in the case and board files belong to their makers.
