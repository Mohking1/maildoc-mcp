import os
import sys

# Ensure local core and tools can be imported
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tools import (
    create_folder,
    delete_email,
    delete_folder,
    download_attachment,
    extract_pdf_page_text,
    extract_pdf_text,
    fetch_email_by_uid,
    list_folders,
    mark_email_as_read,
    move_email,
    read_pdf_attachment,
    search_emails,
)

try:
    from mcp.server.mcpserver import MCPServer
    app = MCPServer(
        name="maildoc",
        version="1.0.0",
        description="MailDoc MCP Server for email operations and PDF extraction.",
    )
    
    app.tool(name="search_emails", description="Search emails by sender, subject, date, seen status, attachments.")(search_emails)
    app.tool(name="fetch_email_by_uid", description="Fetch email details by UID.")(fetch_email_by_uid)
    app.tool(name="download_attachment", description="Download attachment bytes from email.")(download_attachment)
    app.tool(name="extract_pdf_text", description="Extract all text from a PDF.")(extract_pdf_text)
    app.tool(name="extract_pdf_page_text", description="Extract text from specific PDF page.")(extract_pdf_page_text)
    app.tool(name="read_pdf_attachment", description="Download and extract text from an email PDF attachment.")(read_pdf_attachment)
    app.tool(name="mark_email_as_read", description="Mark email as read.")(mark_email_as_read)
    app.tool(name="move_email", description="Move email to destination folder.")(move_email)
    app.tool(name="delete_email", description="Delete an email.")(delete_email)
    app.tool(name="create_folder", description="Create a mailbox folder.")(create_folder)
    app.tool(name="delete_folder", description="Delete a mailbox folder.")(delete_folder)
    app.tool(name="list_folders", description="List available mailbox folders.")(list_folders)

    if __name__ == "__main__":
        app.run()

except (ImportError, AttributeError):
    from mcp.server.fastmcp import FastMCP
    mcp = FastMCP("maildoc")
    mcp.tool()(search_emails)
    mcp.tool()(fetch_email_by_uid)
    mcp.tool()(download_attachment)
    mcp.tool()(extract_pdf_text)
    mcp.tool()(extract_pdf_page_text)
    mcp.tool()(read_pdf_attachment)
    mcp.tool()(mark_email_as_read)
    mcp.tool()(move_email)
    mcp.tool()(delete_email)
    mcp.tool()(create_folder)
    mcp.tool()(delete_folder)
    mcp.tool()(list_folders)

    if __name__ == "__main__":
        mcp.run()
