import asyncio

from agents import Runner, gen_trace_id, trace

from email_agent import email_agent
from planner_agent import WebSearchItem, WebSearchPlan, planner_agent
from search_agent import search_agent
from writer_agent import ReportData, writer_agent


class ResearchManager:
    """Orchestrates the four agents in code, one Runner.run() call per step."""

    async def run(self, query: str):
        """Run the full research flow, yielding status updates then the report."""
        trace_id = gen_trace_id()
        with trace("Research trace", trace_id=trace_id):
            yield (
                "View the trace: "
                f"https://platform.openai.com/traces/trace?trace_id={trace_id}"
            )
            print("Starting research...")

            search_plan = await self.plan_searches(query)
            yield f"Planned {len(search_plan.searches)} searches, searching now..."

            search_results = await self.perform_searches(search_plan)
            yield "Searches complete, writing the report..."

            report = await self.write_report(query, search_results)
            yield "Report written, sending the email..."

            await self.send_email(report)
            yield "Email sent. Research complete."

            yield report.markdown_report

    async def plan_searches(self, query: str) -> WebSearchPlan:
        result = await Runner.run(planner_agent, f"Query: {query}")
        return result.final_output

    async def perform_searches(self, search_plan: WebSearchPlan) -> list[str]:
        # Run every search concurrently rather than one after another.
        tasks = [
            asyncio.create_task(self.search(item)) for item in search_plan.searches
        ]
        results = await asyncio.gather(*tasks)
        return list(results)

    async def search(self, item: WebSearchItem) -> str:
        input_message = (
            f"Search term: {item.query}\nReason for searching: {item.reason}"
        )
        result = await Runner.run(search_agent, input_message)
        return str(result.final_output)

    async def write_report(self, query: str, search_results: list[str]) -> ReportData:
        input_message = (
            f"Original query: {query}\nSummarised search results: {search_results}"
        )
        result = await Runner.run(writer_agent, input_message)
        return result.final_output

    async def send_email(self, report: ReportData) -> None:
        await Runner.run(email_agent, report.markdown_report)
