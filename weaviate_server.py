from mcp.server.fastmcp import FastMCP
from typing import Optional, Any
import weaviate

# Initialize FastMCP server
mcp = FastMCP("weaviate")

# Initialize client (v3 syntax)
client = weaviate.Client(
    url="http://localhost:8080",
)

@mcp.tool()
def health_check() -> dict:
    """Check if Weaviate is ready and connected."""
    is_ready = client.is_ready()
    is_live = client.is_live()
    return {
        "status": "healthy" if is_ready else "unhealthy",
        "ready": is_ready,
        "live": is_live
    }

@mcp.tool()
def list_collections() -> list[str]:
    """List all collection (class) names in Weaviate."""
    schema = client.schema.get()
    classes = schema.get("classes", [])
    return [c["class"] for c in classes]

@mcp.tool()
def get_collection_schema(collection_name: str) -> dict:
    """
    Get the schema configuration of a specific collection.
    
    Args:
        collection_name: Name of the collection (class) to inspect
    """
    try:
        class_schema = client.schema.get(collection_name)
        return class_schema
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def get_object_by_id(
    collection_name: str,
    object_id: str,
    include_vector: bool = False
) -> dict | None:
    """
    Fetch a single object by its UUID.
    
    Args:
        collection_name: Name of the collection (class)
        object_id: UUID of the object
        include_vector: Whether to include the vector in response
    
    Returns:
        Object dict containing 'id', 'class', 'properties', 'vector' (if requested),
        and 'creationTimeUnix'. Returns None if object not found.
    """
    try:
        result = client.data_object.get_by_id(
            uuid=object_id,
            class_name=collection_name,
            with_vector=include_vector
        )
        return result
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def fetch_objects(
    collection_name: str,
    limit: int = 10,
    offset: int = 0,
    include_vector: bool = False
) -> list[dict]:
    """
    Fetch objects from a collection with pagination.
    
    Args:
        collection_name: Name of the collection (class)
        limit: Maximum number of objects to return
        offset: Number of objects to skip (for pagination)
        include_vector: Whether to include vectors
    
    Returns:
        List of object dicts, each containing:
        - id: UUID of the object
        - class: Collection name
        - properties: All stored properties
        - vector: Embedding vector (only if include_vector=True)
    """
    try:
        result = client.data_object.get(
            class_name=collection_name,
            limit=limit,
            offset=offset,
            with_vector=include_vector
        )
        return result.get("objects", [])
    except Exception as e:
        return [{"error": str(e)}]

@mcp.tool()
def count_objects(collection_name: str) -> dict:
    """
    Get total count of objects in a collection.
    
    Args:
        collection_name: Name of the collection (class)
    
    Returns:
        Dict with 'count' key containing total number of objects
    """
    try:
        result = client.query.aggregate(collection_name).with_meta_count().do()
        count = result["data"]["Aggregate"][collection_name][0]["meta"]["count"]
        return {"collection": collection_name, "count": count}
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def filter_objects_by_property(
    collection_name: str,
    property_name: str,
    property_value: str,
    limit: int = 10
) -> list[dict]:
    """
    Fetch objects that match a specific property value.
    
    Args:
        collection_name: Name of the collection (class)
        property_name: Property name to filter
        property_value: Value to match
        limit: Maximum number of objects to return
    
    Returns:
        List of matching objects with all properties
    """
    try:
        # First get all property names from schema
        schema = client.schema.get(collection_name)
        properties = [p["name"] for p in schema.get("properties", [])]
        
        # Build where filter
        where_filter = {
            "path": [property_name],
            "operator": "Equal",
            "valueText": property_value
        }
        
        # Use GraphQL query with filter
        result = (
            client.query
            .get(collection_name, properties)
            .with_where(where_filter)
            .with_additional(["id"])
            .with_limit(limit)
            .do()
        )
        
        return result["data"]["Get"].get(collection_name, [])
    except Exception as e:
        return [{"error": str(e)}]

@mcp.tool()
def list_unique_property_values(
    collection_name: str,
    property_name: str
) -> list[str]:
    """
    Get unique values for a specific property (useful for exploring data).
    
    Args:
        collection_name: Name of the collection (class)
        property_name: Property to get unique values
    
    Returns:
        List of unique values for that property
    """
    try:
        result = (
            client.query
            .aggregate(collection_name)
            .with_group_by_filter([property_name])
            .with_fields("groupedBy { value }")
            .do()
        )
        groups = result["data"]["Aggregate"][collection_name]
        return [g["groupedBy"]["value"] for g in groups if g["groupedBy"]["value"]]
    except Exception as e:
        return [f"error: {str(e)}"]

if __name__ == "__main__":
    mcp.run(transport='stdio')