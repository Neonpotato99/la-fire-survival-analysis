# What saved some homes in the January 2025 LA fires?

Research project for an environmental studies capstone. It asks which factors (vegetation near the house,
spacing, build year, slope) predict whether a home survived the Palisades and Eaton fires, **after controlling
for how intense the fire was** using NASA FIRMS satellite detections.

## Status
- [x] FIRMS download pipeline
- [x] Animated fire-detection map (GitHub Pages)
- [ ] Clean CAL FIRE DINS damage points (destroyed vs. survived)
- [ ] Join LA County parcels (build year)
- [ ] Vegetation within 5 ft / 30 ft from NAIP
- [ ] Slope from USGS elevation
- [ ] Neighborhood-level FRP and fire arrival time
- [ ] Multilevel logistic regression, one model per fire
- [ ] Map model errors (predicted to burn, but survived)

## Quick start
1. Get a free MAP_KEY: https://firms.modaps.eosdis.nasa.gov/api/map_key/
2. Install and run:
   ```bash
   pip install -r requirements.txt
   export FIRMS_MAP_KEY=your_key
   python src/download_firms.py
   python src/build_map_data.py
   python -m http.server -d docs 8000      # open http://localhost:8000
   ```
3. Or run it in a browser with **Codespaces** (Code, then Codespaces, then Create) and skip the local install.

## Publish the map
1. Repo **Settings > Secrets and variables > Actions**: add secret `FIRMS_MAP_KEY`.
2. **Settings > Pages**: set Source to **GitHub Actions**.
3. **Actions** tab: run **Build and deploy fire map**. The live URL appears in the deploy job.

Never commit your key. `.env` is in `.gitignore`.

## Data sources
| Data | Source |
|---|---|
| Fire detections (FRP, time) | NASA FIRMS: VIIRS S-NPP, NOAA-20, MODIS (final archive, `_SP`) |
| Structure damage | CAL FIRE DINS |
| Parcels / build year | LA County Assessor |
| Vegetation | NAIP imagery |
| Slope | USGS 3DEP |
| Wind | RAWS / ASOS stations |

## Known limitations
- VIIRS pixels are about 375 m and MODIS about 1 km, so FRP is a neighborhood-level variable, not house-level.
- Polar-orbiting satellites pass only a few times a day. Consider GOES-18 or CAL FIRE progression perimeters for finer timing.
- Smoke can hide detections, and burning structures read differently than brush.
- FIRMS times are UTC. This repo converts them to Pacific time.
- The fire label (`Palisades` / `Eaton`) is a simple longitude split (-118.4). Replace it with the official perimeters.

## Structure
```
src/download_firms.py     pull FIRMS data, convert time zones
src/build_map_data.py     CSV to compact JSON for the web map
docs/index.html           Leaflet map with time slider (GitHub Pages)
.github/workflows/        one-click rebuild and deploy
data/                     downloaded data (raw files git-ignored)
```
