"""
GIS Export Handlers
Exports spatial geometries and parcel boundaries to GeoJSON, KML, and WKT formats.
"""

import json
from typing import Dict, Any, List, Optional
from shapely.geometry import base, mapping, shape
from apps.api.app.gis.crs import CRSManager, CRS_WGS84_EPSG


class GISExporter:

    @staticmethod
    def to_geojson_feature(
        geom: base.BaseGeometry,
        properties: Dict[str, Any],
        source_crs: str | int = CRS_WGS84_EPSG
    ) -> Dict[str, Any]:
        """
        Exports Shapely geometry to GeoJSON Feature dict in EPSG:4326 WGS84.
        """
        wgs84_geom = CRSManager.transform_geometry(geom, source_crs=source_crs, target_crs=CRS_WGS84_EPSG)

        return {
            "type": "Feature",
            "geometry": mapping(wgs84_geom),
            "properties": properties
        }

    @staticmethod
    def to_geojson_feature_collection(
        features: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Wraps a list of GeoJSON Features into a FeatureCollection.
        """
        return {
            "type": "FeatureCollection",
            "crs": {
                "type": "name",
                "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}
            },
            "features": features
        }

    @staticmethod
    def to_kml(
        geom: base.BaseGeometry,
        title: str,
        description: str,
        source_crs: str | int = CRS_WGS84_EPSG
    ) -> str:
        """
        Exports Shapely geometry to KML string for Google Earth / GIS viewing.
        """
        wgs84_geom = CRSManager.transform_geometry(geom, source_crs=source_crs, target_crs=CRS_WGS84_EPSG)

        coords_str = ""
        if wgs84_geom.geom_type == "Polygon":
            coords_str = " ".join([f"{x},{y},0" for x, y in wgs84_geom.exterior.coords])
        elif wgs84_geom.geom_type == "MultiPolygon":
            poly_strs = []
            for poly in wgs84_geom.geoms:
                poly_strs.append(" ".join([f"{x},{y},0" for x, y in poly.exterior.coords]))
            coords_str = " ".join(poly_strs)

        kml = f"""<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>{title}</name>
    <description>{description}</description>
    <Placemark>
      <name>{title}</name>
      <Polygon>
        <outerBoundaryIs>
          <LinearRing>
            <coordinates>{coords_str}</coordinates>
          </LinearRing>
        </outerBoundaryIs>
      </Polygon>
    </Placemark>
  </Document>
</kml>"""
        return kml
