# City-Traffic

An animated Indian city road in [Eclipse SUMO](https://eclipse.dev/sumo/):
left-hand traffic, two lanes each way, and a mix of bikes, scooters, bicycles,
auto rickshaws, cars, tempos, buses, trucks and the occasional ambulance.

## Run

```powershell
python -m pip install -r requirements.txt
```

```powershell
python run.py
```

Or double-click `run.bat`. The sumo-gui window opens and the traffic starts.
Scroll to zoom, drag to move, and use the **Delay** box to change the speed.

## Files

| File | What it holds |
| --- | --- |
| `city.nod.xml`, `city.edg.xml` | The road: ends, lanes, width, speed limit |
| `vehicles.rou.xml` | Vehicle types, their share of traffic, and how often they arrive |
| `scenery.add.xml`, `images/` | Divider, footpaths, trees, shops, houses and the auto rickshaw picture |
| `make_scenery.py` | Redraws the scenery (needs `python -m pip install pillow`) |
| `view.settings.xml` | Starting zoom and animation speed |
| `city.sumocfg` | Ties the files together |
| `run.py` | Builds `city.net.xml` and opens sumo-gui |

## Common changes

- **More or fewer of one vehicle:** change its `probability` in `vehicles.rou.xml`.
- **Heavier traffic:** raise the number in `period="exp(0.6)"` (both flows).
- **Wider road:** change `numLanes` in `city.edg.xml`. Lanes are added outwards,
  so move the footpaths, trees and buildings in `scenery.add.xml` out too.
