"""Main MCP server for Turbify Store integration."""

from mcp.server.fastmcp import FastMCP

from .config import validate_environment

from .tools.catalog_tools_classes import register_catalog_tools
from .resources.documentation import register_documentation_resources

# Initialize FastMCP server
mcp = FastMCP("Turbify Store MCP Server")


def setup_server():
    """Set up the MCP server with tools and resources."""
    # Validate environment configuration
    try:
        validate_environment()
    except ValueError as e:
        print(f"Configuration error: {e}")
        print("Please set the required environment variables:")
        print("  TURBIFY_STORE_ID - Your Turbify Store ID")
        print("  TURBIFY_CONTRACT_TOKEN - Your contract token")
        return False
    
    # Register all tools
    register_catalog_tools(mcp)
    
    # Register resources
    register_documentation_resources(mcp)
    
    return True


def main():
    """Main entry point for the MCP server."""
    print("Starting Turbify Store MCP Server...")
    
    if not setup_server():
        print("Server setup failed. Exiting.")
        return
    
    print("Server configured successfully. Starting MCP server...")
    mcp.run(transport='stdio')


if __name__ == "__main__":
    main()
