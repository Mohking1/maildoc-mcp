from mcp.server.fastmcp import FastMCP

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
