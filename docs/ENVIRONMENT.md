# Environmental model

World generation follows a one-way dependency chain. Geography produces elevation and slope. Ocean connectivity then supplies the coastline for climate normals. Hydrology uses those normals for optional weighted runoff. Choosing a different runoff model leaves the drainage graph and lake basins intact.

## Climate normals

| Field | Units | Approximation |
| --- | --- | --- |
| Latitude | −1 to +1 | Rows span a south pole, equator, and north pole. |
| Temperature | °C | Latitude gradient, elevation lapse rate, and exponential maritime moderation. The lapse rate is in °C per normalized elevation above sea level. |
| Sunlight | 0–1 relative | Latitude and a cloudiness proxy based on local precipitation. |
| Wind | m/s east and south | Prevailing bearing measured clockwise from north toward the direction of travel. Exposure varies over ocean and raised terrain. |
| Rainfall | mm/day | Baseline precipitation varies with latitude and maritime influence. Uphill wind enhances rain, and downwind loss plus descending air suppress it. |
| Potential evaporation | mm/day | An index scaled to daily depth that rises with temperature and sunlight. |
| Humidity, climate moisture | 0–1 | Humidity combines the local rainfall–evaporation balance with maritime influence. Climate moisture summarizes that balance on land. |
| Maritime influence | 0–1 | Exponential decay with ocean distance measured as a fraction of the map dimensions. |

Uniform runoff counts one unit per non-ocean cell. With `runoff_mode = "climate"`, local runoff is `max(rainfall − 0.55 × potential evaporation, 0) / 2`. Runoff is then in equivalents of 2 mm/day of effective precipitation per cell. The same topological pass accumulates either field with no flow through ocean cells. This approximation supplies long-term runoff, without lake-volume or atmospheric transport simulation.

## Soil and resources

Soil fertility and retention are static 0–1 indices. Gentle terrain retains more water and soil. Fertility also uses the annual climate balance and freshwater proximity. Carrying capacity is in abstract nutrient units per ground cell and scales with fertility. Ocean, lake, and river cells carry no soil nutrients.

The fixed-step environment owns dynamic 0–1 moisture and productivity fields and a nutrient stock in abstract units. Moisture relaxes toward a target set by water supply, evaporation, freshwater and retention. Productivity combines fertility with temperature, light and local moisture. Regeneration approaches cell capacity, and conservative diffusion exchanges stock between adjacent ground cells. The `[resources]` rates are per simulated day. No organisms consume these stocks.

## Habitat classification

Ocean and freshwater masks take priority. Cold and alpine thresholds come next, followed by wetland criteria for wet, gentle ground. The remaining terrain uses a rainfall-to-evaporation ratio adjusted by fertility to distinguish desert, semi-arid, and grassland. Annual temperatures separate boreal, temperate, and tropical forest-like potential. These classes use climate normals and remain stable during each simulated year. They represent habitat potential rather than simulated vegetation.
