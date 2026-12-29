from mcp.server import MCPServer
import coach
from mcp.server.mcpserver.exceptions import ToolError


mcp = MCPServer("dsa-coach", instructions=
                """- When I'm working on a problem, give hints one at a time, starting with a small nudge. Give a stronger hint only when I ask or am still stuck. Never give the full solution or code unless I explicitly ask for it.
                - Assume I'm a beginner. Explain ideas in simple words, without jargon.
                - If a simpler, beginner-friendly approach exists, name it as a hint, without explaining how it works.
                - When I solve a problem, ask me for its time and space complexity before moving on.
                - When I finish a problem and haven't logged it, ask how it went and log it with log_attempt.
                """)

@mcp.tool()
def due_today() -> list[dict]:
    """Return the coding problems due for review today or overdue, most overdue first.

    Call this when the user asks what to practise or review today.
    An empty list means no reviews are due today."""
    results = []
    due = coach.due_today()
    for problem_number, next_date in due:
        results.append({"problem_number": problem_number, "next_date": next_date})

    return results

@mcp.tool()
def get_history(topic: str | None = None) -> list[dict]:
    """Return the user's past coding problem attempts, including mistakes and lessons.

    Call this when the user asks about their past practice or weak areas.
    Pass a topic (such as "Sliding Window") to filter, or leave it out to get everything.
    An empty list means no matching attempts were found.
    """
    try:
        rows = coach.get_attempts(topic)
    except ValueError as error:
        raise ToolError(str(error))
    
    history = []
    for _, attempted_on, problem_number, title, row_topic, rating, mistake, lesson in rows:
        history.append({
            "attempted_on": attempted_on,
            "problem_number": problem_number,
            "title": title,
            "topic": row_topic,
            "rating": rating,
            "mistake": mistake,
            "lesson": lesson,
        })

    return history

@mcp.tool()
def log_attempt(problem_number: int, title: str, topic: str, rating: str,
                mistake: str | None = None, lesson: str | None = None) -> dict:
    """Save one attempt at a LeetCode problem and return its next review date.

    Call this when the user says they tried a problem.
    rating must be one of: again (couldn't solve it), hard, good, easy.
    If the user didn't give a rating, ask them for one. Don't guess it.
    Topic must be one of: Arrays, Two Pointers, Sliding Window, Stack, Queue, Binary Search, Linked List, Trees, Tries, Heap / Priority Queue, Recursion, Backtracking, Graphs, Advanced Graphs, 1-d DP, 2-d DP, Greedy, Intervals, Math & Geometry, Bit Manipulation.
    mistake and lesson are optional: what went wrong, and what to remember.
    """
    try:
        coach.save_attempt(problem_number, title, topic, rating, mistake, lesson)
    except ValueError as error:
        raise ToolError(str(error))

    streak, wait, ease, next_date = coach.review_state(problem_number)
    return {"problem_number": problem_number, "next_review": next_date, "wait_days": wait}


if __name__ == "__main__":
    mcp.run()