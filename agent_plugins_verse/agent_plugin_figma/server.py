"""
Figma MCP Server for Design → JSX
Exposes only semantic, JSX-ready Figma tools.
"""

import os
import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

NAME = "Figma Design MCP"
HOST = "0.0.0.0"
PORT = 9001

FIGMA_API = "https://api.figma.com/v1"
FIGMA_TOKEN = os.getenv("FIGMA_API_KEY")

mcp = FastMCP(NAME, host=HOST, port=PORT)


class FigmaPlugin:
    """Figma MCP tools for Design → JSX generation"""

    # -----------------------
    # Internal helpers
    # -----------------------
    @staticmethod
    def _headers():
        return {"X-Figma-Token": FIGMA_TOKEN}

    @staticmethod
    async def _fetch_nodes(file_key: str, node_ids: list[str]):
        url = f"{FIGMA_API}/files/{file_key}/nodes?ids={','.join(node_ids)}"
        async with httpx.AsyncClient() as client:
            res = await client.get(url, headers=FigmaPlugin._headers())
            res.raise_for_status()
            return res.json()

    @staticmethod
    def _walk(node, fn):
        fn(node)
        for c in node.get("children", []):
            FigmaPlugin._walk(c, fn)

    # -----------------------
    # MCP TOOLS
    # -----------------------

    @staticmethod
    @mcp.tool()
    async def get_page_structure(file_key: str):
        """Returns pages and top-level frames"""
        url = f"{FIGMA_API}/files/{file_key}"
        async with httpx.AsyncClient() as client:
            res = await client.get(url, headers=FigmaPlugin._headers())
            res.raise_for_status()
            data = res.json()

        pages = []
        for page in data["document"]["children"]:
            frames = [f["name"] for f in page.get("children", []) if f["type"] == "FRAME"]
            pages.append({"page": page["name"], "frames": frames})

        return pages

    @staticmethod
    @mcp.tool()
    async def get_hero_section(file_key: str, node_id: str):
        """Returns JSX-ready hero section data"""
        data = await FigmaPlugin._fetch_nodes(file_key, [node_id])
        root = list(data["nodes"].values())[0]["document"]

        hero = {
            "texts": {},
            "background": None,
            "layout": {}
        }

        def extract(n):
            if n["type"] == "TEXT":
                name = n["name"].lower()
                if "title" in name:
                    hero["texts"]["title"] = n["characters"]
                elif "subtitle" in name:
                    hero["texts"]["subtitle"] = n["characters"]
                elif "description" in name:
                    hero["texts"]["description"] = n["characters"]

            if n.get("fills"):
                fill = n["fills"][0]
                if fill["type"] == "SOLID":
                    hero["background"] = fill["color"]

            if n.get("layoutMode"):
                hero["layout"] = {
                    "direction": n["layoutMode"],
                    "spacing": n.get("itemSpacing"),
                    "padding": {
                        "top": n.get("paddingTop"),
                        "left": n.get("paddingLeft"),
                        "right": n.get("paddingRight"),
                        "bottom": n.get("paddingBottom")
                    }
                }

        FigmaPlugin._walk(root, extract)
        return hero

    @staticmethod
    @mcp.tool()
    async def get_text_blocks(file_key: str, node_id: str):
        """Returns all text nodes"""
        data = await FigmaPlugin._fetch_nodes(file_key, [node_id])
        root = list(data["nodes"].values())[0]["document"]

        texts = []

        def extract(n):
            if n["type"] == "TEXT":
                texts.append({
                    "name": n["name"],
                    "text": n["characters"],
                    "fontSize": n["style"]["fontSize"]
                })

        FigmaPlugin._walk(root, extract)
        return texts

    @staticmethod
    @mcp.tool()
    async def get_colors(file_key: str, node_id: str):
        """Returns all colors used"""
        data = await FigmaPlugin._fetch_nodes(file_key, [node_id])
        root = list(data["nodes"].values())[0]["document"]

        colors = []

        def extract(n):
            if n.get("fills"):
                fill = n["fills"][0]
                if fill["type"] == "SOLID":
                    colors.append(fill["color"])

        FigmaPlugin._walk(root, extract)
        return colors

    # -----------------------
    # Server runner
    # -----------------------
    def run(self, transport="sse"):
        print(f"🚀 {NAME} running at http://{HOST}:{PORT}/mcp")
        mcp.run(transport=transport)


if __name__ == "__main__":
    server = FigmaPlugin()
    server.run()
