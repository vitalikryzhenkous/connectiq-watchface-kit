# Project structure

```
myface/
├── manifest.xml              # app id (UUID, no dashes), type="watchface", products, minApiLevel
├── monkey.jungle             # project.manifest = manifest.xml (+ per-device resource paths)
├── source/
│   ├── <Name>App.mc          # AppBase: getInitialView, onSettingsChanged -> view.loadSettings()
│   ├── <Name>View.mc         # WatchFace: onLayout/onUpdate/onEnterSleep/onExitSleep
│   └── *.mc                  # modules: Theme, Bot, Sun, WeatherIcon ...
└── resources/
    ├── fonts/fonts.xml       # <font id="X" filename="x.fnt" antialias="false"/>
    ├── drawables/            # launcher_icon.png + drawables.xml
    ├── strings/strings.xml   # AppName + setting labels
    └── settings/
        ├── properties.xml    # <property id="Theme" type="number">0</property>
        └── settings.xml      # list / boolean settingConfig bound via @Properties.X
```

## Resources per screen size
```
resources-round-454x454/fonts/...    # overrides resources/ on every round 454px device
```
The build picks these folders by itself, no `monkey.jungle` change is needed. N3on uses them for its AMOLED fonts and
icons: `python3 scripts/gen_screen_fonts.py <face dir>` writes the 360, 390, 416 and 454 folders from the 240px fonts,
and `source/Px.mc` scales the 240px layout.

## Per-device resources
```
resources-fenix7/fonts/...    # overrides resources/ for that device
```
In `monkey.jungle`:
```
fenix7.resourcePath = $(fenix7.resourcePath);resources-fenix7
```

## Common product ids
| Device | id | Screen | Type |
|---|---|---|---|
| Forerunner 945 | fr945 | 240 | MIP |
| Forerunner 945 LTE | fr945lte | 240 | MIP |
| Forerunner 745 | fr745 | 240 | MIP |
| Forerunner 955 / Solar | fr955 | 260 | MIP |
| Forerunner 255 | fr255 | 260 | MIP |
| Forerunner 165 / 165 Music | fr165, fr165m | 390 | AMOLED |
| Forerunner 265 | fr265 | 416 | AMOLED |
| Forerunner 265S | fr265s | 360 | AMOLED |
| Forerunner 570 42mm | fr57042mm | 390 | AMOLED |
| Forerunner 570 47mm | fr57047mm | 454 | AMOLED |
| Forerunner 965 | fr965 | 454 | AMOLED |
| Forerunner 970 | fr970 | 454 | AMOLED |
| Fenix 7 | fenix7 | 260 | MIP |
| Fenix 7X | fenix7x | 280 | MIP |
| Venu 2 | venu2 | 416 | AMOLED |

Verify ids in SDK Manager → Devices before adding them to the manifest; names change between SDK releases.
