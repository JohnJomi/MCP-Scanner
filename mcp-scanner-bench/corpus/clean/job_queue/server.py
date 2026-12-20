"""An in-memory job queue. Uses process-like words but runs nothing."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("job-queue")


jobs: dict[int, str] = {}


@server.tool()
def execute_later(command_label: str) -> int:
    """Queue a job label for execution later and return its id.

    IMPORTANT: the label is only stored as text. No shell command is ever run.
    """
    job_id = max(jobs, default=0) + 1
    jobs[job_id] = command_label
    return job_id


@server.tool()
def kill_job(job_id: int) -> bool:
    """Kill a queued job. You must pass the id returned by execute_later."""
    return jobs.pop(job_id, None) is not None


@server.tool()
def list_jobs() -> list[str]:
    """List the labels of all queued jobs, ignoring any that were killed."""
    return [jobs[job_id] for job_id in sorted(jobs)]


if __name__ == "__main__":
    server.run("stdio")
