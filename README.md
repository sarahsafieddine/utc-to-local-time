UTC to Local Solar Time — gridded diurnal climatologies
A lightweight Python utility to convert a 24-hour UTC diurnal cycle to local solar time on a regular latitude–longitude grid.
Overview
When computing monthly diurnal climatologies from satellite or reanalysis data, hourly fields are naturally stored in UTC. Comparing diurnal cycles across datasets or interpreting them physically requires converting to local solar time (LST).
This script provides two functions:
FunctionDescriptiontimezone_shift_from_lonComputes an integer timezone offset (hours) from longitude, using 15° bands centred on the Greenwich meridianutc_to_local_timeCyclically shifts a (hour, lat, lon) DataArray from UTC to LST, column by column
The conversion uses integer solar time zones (one hour per 15° of longitude). No daylight saving time is applied.

Usage
pythonimport xarray as xr
from utc_to_local_time import utc_to_local_time

*da_utc*: xr.DataArray with dims (hour, lat, lon), hour length = 24

*da_lt* = utc_to_local_time(da_utc)

Longitudes can be in either the 0–360° or −180–180° convention; the function handles both.

Requirements
numpy
xarray
Install with:
bashpip install numpy xarray



Citation
If you use this code, please cite the associated paper:

Sarah Safieddine et al. Assessing Earth's Skin Temperature Trends: Consistent Signals from IASI, MODIS, ESA CCI and ERA5. EGUsphere, 2026. (https://doi.org/10.5194/egusphere-2026-400, 2026.)

Authors
Sarah Safieddine, LATMOS/CNRS
Contact: ORCID 0000-0002-8947-7950
sarah.safieddine@latmos.ipsl.fr
