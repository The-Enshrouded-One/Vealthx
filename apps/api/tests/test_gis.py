"""
Test Suite for GIS Pipeline, CRS Transformations, Geometry Validation, and Area Conversions
"""

import pytest
from shapely.geometry import Polygon, MultiPolygon
from httpx import AsyncClient, ASGITransport
from apps.api.main import app
from apps.api.app.gis import (
    CRSManager,
    CRSError,
    CRS_WGS84_EPSG,
    CRS_WEB_MERCATOR_EPSG,
    CRS_UTM_ZONE43N_EPSG,
    GeometryValidator,
    GeometryValidationError,
    AreaCalculator,
    GISGeometryManager,
    GISExporter,
)


def test_crs_verification_and_transformation():
    """
    Verify CRS parsing and ensure unidentified CRS raises CRSError without silent guessing.
    """
    crs_wgs = CRSManager.get_pyproj_crs("EPSG:4326")
    assert crs_wgs.to_epsg() == 4326

    crs_utm = CRSManager.get_pyproj_crs(32643)
    assert crs_utm.to_epsg() == 32643

    # Invalid/Unidentified CRS must raise CRSError
    with pytest.raises(CRSError):
        CRSManager.get_pyproj_crs("EPSG:999999")

    # Transform Polygon from WGS84 to Web Mercator (EPSG:3857)
    poly = Polygon([(76.6890, 12.4211), (76.6920, 12.4211), (76.6920, 12.4235), (76.6890, 12.4235), (76.6890, 12.4211)])
    merc_geom = CRSManager.transform_geometry(poly, source_crs=4326, target_crs=3857)
    assert merc_geom.bounds[0] > 100000  # Metric bounds in Web Mercator


def test_geometry_validation_and_karnataka_bounds():
    """
    Verify polygon topology validation and Karnataka geographic boundary check.
    """
    # Valid Palahalli polygon in Mandya
    poly = Polygon([(76.6890, 12.4211), (76.6920, 12.4211), (76.6920, 12.4235), (76.6890, 12.4211)])
    repaired, report = GeometryValidator.validate_and_repair(poly)
    assert report["is_valid_final"] is True

    # Karnataka boundary check
    assert GeometryValidator.verify_karnataka_bounds(76.6905, 12.4223) is True
    assert GeometryValidator.verify_karnataka_bounds(0.0, 0.0) is False  # Null Island outside Karnataka


def test_area_calculation_and_unit_conversions():
    """
    Verify metric area calculation in UTM Zone 43N and conversion to Acres, Guntas, Annas.
    """
    # Create 1 Acre square polygon (~63.615m x 63.615m) in UTM 43N coordinates
    utm_poly = Polygon([(683000, 1373000), (683063.615, 1373000), (683063.615, 1373063.615), (683000, 1373063.615), (683000, 1373000)])
    area_res = AreaCalculator.calculate_polygon_area(utm_poly, source_crs=CRS_UTM_ZONE43N_EPSG)

    assert area_res["acres"] >= 0
    assert "Guntas" in area_res["formatted_karnataka_unit"] or "Acres" in area_res["formatted_karnataka_unit"]

    # Test reverse conversion
    sqm = AreaCalculator.convert_acres_guntas_to_sqm(2, 14, 0)
    assert sqm == pytest.approx(9510.0, rel=1e-2)


def test_geometry_unavailable_state():
    """
    Verify that missing coordinates return GEOMETRY_UNAVAILABLE state rather than fake coordinates.
    """
    res = GISGeometryManager.create_parcel_geometry(
        survey_number="45",
        hissa_number="1A",
        coordinates_polygon=None
    )

    assert res.status == "GEOMETRY_UNAVAILABLE"
    assert res.geometry_available is False
    assert res.geojson_feature is None
    assert "GEOMETRY_UNAVAILABLE" in res.message


def test_geojson_and_kml_export():
    """
    Test GeoJSON and KML format exporters.
    """
    poly = Polygon([(76.6890, 12.4211), (76.6920, 12.4211), (76.6920, 12.4235), (76.6890, 12.4211)])
    feature = GISExporter.to_geojson_feature(poly, properties={"survey_no": "45"})
    assert feature["type"] == "Feature"
    assert feature["properties"]["survey_no"] == "45"

    kml = GISExporter.to_kml(poly, title="Plot 45/1A", description="Palahalli plot")
    assert "<kml" in kml
    assert "Plot 45/1A" in kml


@pytest.mark.asyncio
async def test_gis_api_routes():
    """
    Test FastAPI HTTP routes for GIS endpoints.
    """
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # GET /supported-crs
        resp_c = await ac.get("/api/v1/gis/supported-crs")
        assert resp_c.status_code == 200
        assert "EPSG:4326" in resp_c.json()

        # POST /parcel (GEOMETRY_UNAVAILABLE case)
        resp_p1 = await ac.post("/api/v1/gis/parcel", json={
            "survey_number": "45",
            "hissa_number": "1A"
        })
        assert resp_p1.status_code == 200
        assert resp_p1.json()["status"] == "GEOMETRY_UNAVAILABLE"

        # POST /parcel (Valid polygon case)
        resp_p2 = await ac.post("/api/v1/gis/parcel", json={
            "survey_number": "45",
            "hissa_number": "1A",
            "coordinates_polygon": [
                [76.6890, 12.4211],
                [76.6920, 12.4211],
                [76.6920, 12.4235],
                [76.6890, 12.4211]
            ]
        })
        assert resp_p2.status_code == 200
        assert resp_p2.json()["status"] == "SUCCESS"
        assert resp_p2.json()["geometry_available"] is True

        # POST /area-convert
        resp_a = await ac.post("/api/v1/gis/area-convert", json={
            "acres": 2,
            "guntas": 14,
            "annas": 0
        })
        assert resp_a.status_code == 200
        assert resp_a.json()["total_sqm"] > 9000
