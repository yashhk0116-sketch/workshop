"""
Bonus: your agent as an MCP server.

MCP (Model Context Protocol) lets AI apps such as Claude Desktop or VS Code's agent mode
call your agent as a tool. Ask one of them "prepare me for the Software Developer role at
Zoho, my resume is at C:\\...\\my_resume.pdf" and it runs your agent.

Install:  pip install -r bonus/requirements-bonus.txt
Run:      python bonus/mcp_server.py      (the AI app starts it for you; see below)

Claude Desktop: Settings → Developer → Edit Config, then add (with your own paths):

    {
      "mcpServers": {
        "career-prep-agent": {
          "command": "C:\\\\path\\\\to\\\\python.exe",
          "args": ["C:\\\\path\\\\to\\\\career-prep-agent\\\\bonus\\\\mcp_server.py"]
        }
      }
    }

This uses the MCP Python SDK version 2 (MCPServer). Older guides say FastMCP: that was
version 1.
"""
import sys
from pathlib import Path

# Windows 11 "Smart App Control" blocks meteorjson (a new JSON library used in place of orjson);
# orjson does the same job and is trusted, so it stands in.
try:
    import meteorjson  # noqa: F401
except ImportError:
    import orjson
    sys.modules["meteorjson"] = orjson

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402
from mcp.server.mcpserver import MCPServer  # noqa: E402

load_dotenv(ROOT / ".env")

from graph import build_agent  # noqa: E402

server = MCPServer("career-prep-agent")


@server.tool()
def prepare_for_job(resume_pdf_path: str, company: str, role: str) -> dict:
    """Research a company and role on the web, compare them with a resume (PDF path),
    and return a match score with proof, a 7-day plan, 5 likely interview questions
    and a message for the recruiter."""
    state = build_agent().invoke({"pdf_path": resume_pdf_path, "company": company, "role": role})
    return {
        "score": state["score"],
        "skills": state["matches"],
        "plan": state["report"]["plan"],
        "questions": state["report"]["questions"],
        "recruiter_message": state["report"]["message"],
        "sources": state["research"]["sources"],
    }


if __name__ == "__main__":
    server.run()  # talks to the AI app over stdio
