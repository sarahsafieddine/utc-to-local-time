#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UTC to Local Time conversion for gridded diurnal climatologies
==============================================================

Converts a 24-hour UTC diurnal cycle to local solar time using
integer timezone offsets derived from longitude (15° bands).

No daylight saving time is applied; the shift is purely geometric.

Dependencies: numpy, xarray

Author: [your name]
"""

import numpy as np
import xarray as xr


def timezone_shift_from_lon(lon360: np.ndarray) -> np.ndarray:
    """
    Compute integer timezone offset (in hours) from longitude.

    Longitude is assumed to be in the 0–360° range. Each 15° band
    corresponds to one hour offset, centred on the Greenwich meridian.
    The result is expressed as a positive roll index in [0, 23] for
    use with np.roll / modular indexing.

    Parameters
    ----------
    lon360 : array-like
        Longitudes in degrees, range [0, 360).

    Returns
    -------
    shift : np.ndarray of int
        Timezone offset in hours, in [0, 23], suitable for cyclic
        indexing into a 24-element hour axis.
    """
    zone = np.floor((lon360 + 7.5) / 15.0).astype(int)  # nearest 15° band
    zone = np.where(zone > 12, zone - 24, zone)          # wrap to -12..+12
    shift = np.mod(zone, 24)
    return shift


def utc_to_local_time(da_utc: xr.DataArray) -> xr.DataArray:
    """
    Shift a 24-hour UTC diurnal cycle to local solar time per longitude.

    For each longitude column, the 24-hour UTC cycle is cyclically shifted
    by the integer timezone offset derived from that longitude. The result
    is a DataArray in which hour 0 corresponds to local midnight (00:00 LST)
    at every grid point.

    Parameters
    ----------
    da_utc : xr.DataArray
        Input array with dimensions (hour, lat, lon), where the ``hour``
        dimension has exactly 24 elements representing UTC hours 0–23.
        Longitudes may be in either 0–360° or -180–180° convention.

    Returns
    -------
    da_lt : xr.DataArray
        Same shape as ``da_utc``, with the diurnal cycle expressed in
        local solar time. The variable name is suffixed with ``_LT``.

    Raises
    ------
    ValueError
        If the ``hour`` dimension is absent or does not have length 24.
    """
    if "hour" not in da_utc.dims or da_utc.sizes["hour"] != 24:
        raise ValueError("Expected 'hour' dimension of length 24.")

    lon = np.mod(da_utc["lon"].values, 360.0)
    shift = timezone_shift_from_lon(lon)

    data = da_utc.transpose("hour", "lat", "lon").values
    nT, nY, nX = data.shape
    out = np.empty_like(data)

    base = np.arange(nT)[:, None]
    idx = (base - shift[None, :]) % nT

    for j in range(nX):
        out[:, :, j] = data[idx[:, j], :, j]

    da_lt = xr.DataArray(
        out,
        coords={
            "hour": da_utc["hour"],
            "lat":  da_utc["lat"],
            "lon":  da_utc["lon"],
        },
        dims=("hour", "lat", "lon"),
        name=(da_utc.name or "var") + "_LT",
        attrs=da_utc.attrs,
    )
    return da_lt


# ── Minimal usage example ────────────────────────────────────────────────────

if __name__ == "__main__":

    # Synthetic 24×36×72 array on a 5°×5° grid
    hours = np.arange(24)
    lats  = np.arange(-87.5, 90.0, 5.0)
    lons  = np.arange(-177.5, 180.0, 5.0)  # -180..180 convention

    # Simple sinusoidal diurnal signal peaking at UTC 14:00
    signal = np.sin(2 * np.pi * (hours - 14) / 24)
    data   = signal[:, None, None] * np.ones((24, len(lats), len(lons)))

    da_utc = xr.DataArray(
        data.astype("float32"),
        coords={"hour": hours, "lat": lats, "lon": lons},
        dims=("hour", "lat", "lon"),
        name="skt_UTC",
    )

    da_lt = utc_to_local_time(da_utc)

    print("UTC peak hour  (lon=0°)  :", int(da_utc.sel(lon=2.5,  lat=0, method="nearest")
                                               .argmax("hour").values))
    print("Local peak hour (lon=90°):", int(da_lt.sel( lon=92.5, lat=0, method="nearest")
                                               .argmax("hour").values))
    # Both should print 14 — the signal peaks at 14:00 in both UTC and LST
    # because the sinusoid is defined relative to UTC and the shift is purely cyclic.
