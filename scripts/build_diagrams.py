"""Create the project diagrams as standalone, accessible SVG images."""

from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def diagram(path, title, subtitle, height, nodes, connections):
    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(subtitle)}</desc>',
        '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">'
        '<path d="M0 0 L8 4 L0 8 Z" fill="#368d91"/></marker></defs>',
        f'<rect width="1000" height="{height}" rx="18" fill="#f1f6f7"/>',
        f'<text x="36" y="40" font-family="Segoe UI,Arial" font-size="23" font-weight="700" fill="#163249">{escape(title)}</text>',
        f'<text x="36" y="65" font-family="Segoe UI,Arial" font-size="14" fill="#50677a">{escape(subtitle)}</text>',
    ]
    for points in connections:
        elements.append(f'<path d="{points}" fill="none" stroke="#368d91" stroke-width="2.5" marker-end="url(#arrow)"/>')
    for x, y, width, heading, caption, kind in nodes:
        fill = {"service": "#ffffff", "model": "#e2f2ef", "store": "#e8eefb"}[kind]
        elements.extend([
            f'<rect x="{x}" y="{y}" width="{width}" height="62" rx="12" fill="{fill}" stroke="#b8cdd3"/>',
            f'<text x="{x + width/2}" y="{y+25}" text-anchor="middle" font-family="Segoe UI,Arial" font-size="16" font-weight="700" fill="#163249">{escape(heading)}</text>',
            f'<text x="{x + width/2}" y="{y+45}" text-anchor="middle" font-family="Segoe UI,Arial" font-size="12" fill="#50677a">{escape(caption)}</text>',
        ])
    elements.append('</svg>')
    path.write_text("\n".join(elements), encoding="utf-8")


if __name__ == "__main__":
    diagram(ROOT / "ARCHITECTURE.svg", "System architecture",
            "Identity headers come from a trusted gateway in deployment. Arrows show service dependencies.", 480, [
        (36, 110, 205, "Workspace", "HTML / CSS / JS", "service"),
        (280, 110, 205, "API", "FastAPI routes", "service"),
        (524, 110, 205, "Assessment", "LangGraph + Python tools", "model"),
        (768, 110, 205, "Retrieval", "LangChain RAG", "model"),
        (36, 270, 205, "Identity gateway", "Verified role and user ID", "service"),
        (280, 270, 205, "Review database", "SQLite events + checkpoints", "store"),
        (524, 270, 205, "Reference files", "JSON claims and rules", "store"),
        (768, 270, 205, "Vector database", "Chroma chunks + vectors", "store"),
        (524, 385, 205, "Lexical search", "BM25 over allowed chunks", "service"),
        (768, 385, 205, "Model provider", "Gemini chat + embeddings", "model"),
    ], ["M138 270 V172", "M241 141 H280", "M485 141 H524", "M729 141 H768",
        "M382 110 V92 H870 V110",
        "M382 172 V270", "M626 172 V270", "M870 172 V270",
        "M768 155 H746 V416 H729", "M973 141 H987 V416 H973"])
    diagram(ROOT / "AGENT_WORKFLOW.svg", "Assessment workflow",
            "Both specialists contribute before the human review checkpoint", 380, [
        (36, 178, 165, "Claim checks", "Rules + estimate", "service"),
        (237, 178, 165, "Supervisor", "Typed routing", "model"),
        (438, 100, 205, "Policy specialist", "Policy excerpts", "model"),
        (438, 250, 205, "Evidence specialist", "Evidence + procedures", "model"),
        (679, 178, 130, "Coordinator", "Next action", "service"),
        (845, 178, 120, "Reviewer", "Human input", "store"),
    ], ["M201 209 H237", "M402 209 H420 V131 H438",
        "M402 209 H420 V281 H438", "M643 131 H661 V209 H679",
        "M643 281 H661 V209 H679", "M809 209 H845"])
    diagram(ROOT / "docs" / "INGESTION.svg", "Document ingestion",
            "Registered PDF pages become searchable chunks", 230, [
        (28, 112, 165, "PDF pages", "pypdf", "service"),
        (222, 112, 165, "Chunking", "Overlap + IDs", "service"),
        (416, 112, 165, "Embeddings", "Gemini", "model"),
        (610, 112, 165, "Chroma", "Persistent index", "store"),
        (804, 112, 165, "Search", "Role filter", "service"),
    ], ["M193 143 H222", "M387 143 H416", "M581 143 H610", "M775 143 H804"])
    diagram(ROOT / "docs" / "RETRIEVAL.svg", "Grounded retrieval",
            "Authorised search results support a checked response", 230, [
        (28, 112, 165, "Question", "Recent context", "service"),
        (222, 112, 165, "Access filter", "Role scope", "service"),
        (416, 112, 165, "Hybrid search", "Dense + BM25", "store"),
        (610, 112, 165, "Generation", "Gemini", "model"),
        (804, 112, 165, "Citation check", "Verify or abstain", "service"),
    ], ["M193 143 H222", "M387 143 H416", "M581 143 H610", "M775 143 H804"])
