"""Predefined Waterbodies Configuration"""

PREDEFINED_WATERBODIES = {
    "Lake Victoria": {
        "coordinates": [0.1, 33.3],
        "description": "Africa's largest freshwater lake, shared by Tanzania, Uganda, and Kenya",
        "bounds": {
            "type": "Polygon",
            "coordinates": [[
                [31.5, -1.0],
                [31.5, -3.8],
                [35.0, -3.8],
                [35.0, -1.0],
                [31.5, -1.0]
            ]]
        }
    },
    "Lake Tanganyika": {
        "coordinates": [-6.5, 29.5],
        "description": "Africa's second-largest lake, shared by Tanzania, DRC, Zambia, and Burundi",
        "bounds": {
            "type": "Polygon",
            "coordinates": [[
                [27.0, -3.0],
                [27.0, -9.5],
                [31.0, -9.5],
                [31.0, -3.0],
                [27.0, -3.0]
            ]]
        }
    },
    "Lake Malawi": {
        "coordinates": [-13.5, 34.0],
        "description": "Rift valley lake bordered by Malawi, Mozambique, and Tanzania",
        "bounds": {
            "type": "Polygon",
            "coordinates": [[
                [33.5, -9.0],
                [33.5, -17.0],
                [35.5, -17.0],
                [35.5, -9.0],
                [33.5, -9.0]
            ]]
        }
    },
    "Lake Turkana": {
        "coordinates": [3.5, 36.0],
        "description": "Large soda lake in northern Kenya, also known as the Jade Sea",
        "bounds": {
            "type": "Polygon",
            "coordinates": [[
                [35.0, 1.0],
                [35.0, 5.0],
                [37.5, 5.0],
                [37.5, 1.0],
                [35.0, 1.0]
            ]]
        }
    },
    "Lake Naivasha": {
        "coordinates": [-0.7, 36.4],
        "description": "Freshwater lake in Kenya's Rift Valley, important for flamingos",
        "bounds": {
            "type": "Polygon",
            "coordinates": [[
                [36.2, -0.9],
                [36.2, -0.5],
                [36.6, -0.5],
                [36.6, -0.9],
                [36.2, -0.9]
            ]]
        }
    },
    "Lake Tahoe": {
        "coordinates": [39.1, -120.0],
        "description": "Large freshwater lake on the border of California and Nevada, USA",
        "bounds": {
            "type": "Polygon",
            "coordinates": [[
                [-120.5, 38.8],
                [-120.5, 39.4],
                [-119.5, 39.4],
                [-119.5, 38.8],
                [-120.5, 38.8]
            ]]
        }
    },
    "Nile River": {
        "coordinates": [8.0, 31.0],
        "description": "World's longest river, flowing through northeastern Africa",
        "bounds": {
            "type": "Polygon",
            "coordinates": [[
                [29.0, 3.0],
                [29.0, -6.0],
                [33.0, -6.0],
                [33.0, 3.0],
                [29.0, 3.0]
            ]]
        }
    },
    "Congo River": {
        "coordinates": [-1.0, 25.0],
        "description": "Second longest river in Africa, flowing through the Congo Basin",
        "bounds": {
            "type": "Polygon",
            "coordinates": [[
                [13.0, 4.0],
                [13.0, -4.0],
                [31.0, -4.0],
                [31.0, 4.0],
                [13.0, 4.0]
            ]]
        }
    },
    "Zambezi River": {
        "coordinates": [-15.0, 28.0],
        "description": "Fourth longest river in Africa, flowing through southern Africa",
        "bounds": {
            "type": "Polygon",
            "coordinates": [[
                [22.0, -8.0],
                [22.0, -18.0],
                [33.0, -18.0],
                [33.0, -8.0],
                [22.0, -8.0]
            ]]
        }
    },
    "Niger River": {
        "coordinates": [5.0, -4.0],
        "description": "Third longest river in Africa, flowing through West Africa",
        "bounds": {
            "type": "Polygon",
            "coordinates": [[
                [-11.0, 3.0],
                [-11.0, 15.0],
                [15.0, 15.0],
                [15.0, 3.0],
                [-11.0, 3.0]
            ]]
        }
    }
}


def get_waterbody_list():
    """Get list of waterbody names."""
    return list(PREDEFINED_WATERBODIES.keys())


def get_waterbody_geometry(name: str) -> dict:
    """
    Get geometry bounds for a waterbody.

    Args:
        name: Waterbody name

    Returns:
        Geometry dict (GeoJSON format)
    """
    if name in PREDEFINED_WATERBODIES:
        return PREDEFINED_WATERBODIES[name]['bounds']
    return None


def get_waterbody_info(name: str) -> dict:
    """
    Get complete info for a waterbody.

    Args:
        name: Waterbody name

    Returns:
        Dictionary with all waterbody data
    """
    if name in PREDEFINED_WATERBODIES:
        return PREDEFINED_WATERBODIES[name]
    return None
