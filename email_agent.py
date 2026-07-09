from agents import Agent, function_tool

from messenger import send_email


@function_tool
def send_email_tool(subject: str, text_body: str, html_body: str) -> dict[str, str]:
    """Send the finished report as an email.

    Args:
        subject: A short, descriptive subject line for the email.
        text_body: A plain text version of the report, used as a fallback.
        html_body: The report converted into clean, well-presented HTML.
    """
    return send_email(subject, text_body, html_body)


INSTRUCTIONS = (
    "You are able to send a nicely formatted email based on a detailed report. "
    "You will be provided with a detailed report. You should use your tool to send "
    "one email with an appropriate subject line, a plain text version of the "
    "report, and a clean, well-presented HTML version."
)

email_agent = Agent(
    name="EmailAgent",
    instructions=INSTRUCTIONS,
    tools=[send_email_tool],
    model="gpt-4o-mini",
)
