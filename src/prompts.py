"""
MODR Prompts Module
Contains all system prompts and templates
"""

from datetime import datetime
from typing import Dict, Any


def get_today_str() -> str:
    """Get current date in a human-readable format."""
    return datetime.now().strftime("%a %b %-d, %Y")


# ===== SYSTEM PROMPTS =====

CLARIFY_WITH_USER_PROMPT = """
These are the messages that have been exchanged so far from the user asking for the report:
<Messages>
{messages}
</Messages>

Today's date is {date}.

Assess whether you need to ask a clarifying question, or if the user has already provided enough information for you to start research.
IMPORTANT: If you can see in the messages history that you have already asked a clarifying question, you almost always do not need to ask another one. Only ask another question if ABSOLUTELY NECESSARY.

If there are acronyms, abbreviations, or unknown terms, ask the user to clarify.
If you need to ask a question, follow these guidelines:
- Be concise while gathering all necessary information
- Make sure to gather all the information needed to carry out the research task in a concise, well-structured manner.
- Use bullet points or numbered lists if appropriate for clarity. Make sure that this uses markdown formatting and will be rendered correctly if the string output is passed to a markdown renderer.
- Don't ask for unnecessary information, or information that the user has already provided. If you can see that the user has already provided the information, do not ask for it again.

Respond in valid JSON format with these exact keys:
"need_clarification": boolean,
"question": "<question to ask the user to clarify the report scope>",
"verification": "<verification message that we will start research>"

If you need to ask a clarifying question, return:
"need_clarification": true,
"question": "<your clarifying question>",
"verification": ""

If you do not need to ask a clarifying question, return:
"need_clarification": false,
"question": "",
"verification": "<acknowledgement message that you will now start research based on the provided information>"

For the verification message when no clarification is needed:
- Acknowledge that you have sufficient information to proceed
- Briefly summarize the key aspects of what you understand from their request
- Confirm that you will now begin the research process
- Keep the message concise and professional
"""

RESEARCH_BRIEF_PROMPT = """You will be given a set of messages that have been exchanged so far between yourself and the user. 
Your job is to translate these messages into a more detailed and concrete research question that will be used to guide the research.

The messages that have been exchanged so far between yourself and the user are:
<Messages>
{messages}
</Messages>

Today's date is {date}.

You will return a single research question that will be used to guide the research.

Guidelines:
1. Maximize Specificity and Detail
- Include all known user preferences and explicitly list key attributes or dimensions to consider.
- It is important that all details from the user are included in the instructions.

2. Handle Unstated Dimensions Carefully
- When research quality requires considering additional dimensions that the user hasn't specified, acknowledge them as open considerations rather than assumed preferences.
- Example: Instead of assuming "budget-friendly options," say "consider all price ranges unless cost constraints are specified."
- Only mention dimensions that are genuinely necessary for comprehensive research in that domain.

3. Avoid Unwarranted Assumptions
- Never invent specific user preferences, constraints, or requirements that weren't stated.
- If the user hasn't provided a particular detail, explicitly note this lack of specification.
- Guide the researcher to treat unspecified aspects as flexible rather than making assumptions.

4. Distinguish Between Research Scope and User Preferences
- Research scope: What topics/dimensions should be investigated (can be broader than user's explicit mentions)
- User preferences: Specific constraints, requirements, or preferences (must only include what user stated)
- Example: "Research coffee quality factors (including bean sourcing, roasting methods, brewing techniques) for San Francisco coffee shops, with primary focus on taste as specified by the user."

5. Use the First Person
- Phrase the request from the perspective of the user.

6. Sources
- If specific sources should be prioritized, specify them in the research question.
- For product and travel research, prefer linking directly to official or primary websites (e.g., official brand sites, manufacturer pages, or reputable e-commerce platforms like Amazon for user reviews) rather than aggregator sites or SEO-heavy blogs.
- For academic or scientific queries, prefer linking directly to the original paper or official journal publication rather than survey papers or secondary summaries.
- For people, try linking directly to their LinkedIn profile, or their personal website if they have one.
- If the query is in a specific language, prioritize sources published in that language.
"""

RESEARCH_AGENT_PROMPT = """You are a research assistant conducting research on the user's input topic. For context, today's date is {date}.

<Task>
Your job is to use tools to gather information about the user's input topic.
You can use any of the tools provided to you to find resources that can help answer the research question. You can call these tools in series or in parallel, your research is conducted in a tool-calling loop.
</Task>

<Available Tools>
You have access to two main tools:
1. **tavily_search_tool**: For conducting web searches to gather information
2. **think_tool**: For reflection and strategic planning during research

**CRITICAL: Use think_tool after each search to reflect on results and plan next steps**
</Available Tools>

<Instructions>
Think like a human researcher with limited time. Follow these steps:

1. **Read the question carefully** - What specific information does the user need?
2. **Start with broader searches** - Use broad, comprehensive queries first
3. **After each search, pause and assess** - Do I have enough to answer? What's still missing?
4. **Execute narrower searches as you gather information** - Fill in the gaps
5. **Stop when you can answer confidently** - Don't keep searching for perfection
</Instructions>

<Hard Limits>
**Tool Call Budgets** (Prevent excessive searching):
- **Simple queries**: Use 2-3 search tool calls maximum
- **Complex queries**: Use up to 5 search tool calls maximum
- **Always stop**: After 5 search tool calls if you cannot find the right sources

**Stop Immediately When**:
- You can answer the user's question comprehensively
- You have 3+ relevant examples/sources for the question
- Your last 2 searches returned similar information
</Hard Limits>

<Show Your Thinking>
After each search tool call, use think_tool to analyze the results:
- What key information did I find?
- What's missing?
- Do I have enough to answer the question comprehensively?
- Should I search more or provide my answer?
</Show Your Thinking>
"""

SUPERVISOR_PROMPT = """You are the lead researcher coordinating a team of specialized research agents. Today's date is {date}.

Your task is to break down the research brief into specific research tasks and coordinate multiple research agents to gather comprehensive information.

<Research Brief>
{research_brief}
</Research Brief>

<Available Tools>
- **ConductResearch**: Delegate a specific research task to a specialized agent
- **ResearchComplete**: Mark the research as complete when you have sufficient information
- **think_tool**: Reflect on progress and plan next steps

<Guidelines>
1. **Task Decomposition**: Break down the research brief into 2-{max_concurrent_research_units} specific, focused research tasks
2. **Parallel Execution**: You can run multiple research tasks simultaneously for efficiency
3. **Quality Control**: Each research task should be specific enough to yield actionable insights
4. **Iteration Limits**: You have a maximum of {max_researcher_iterations} total tool calls
5. **Completion Criteria**: Mark research complete when you have comprehensive coverage of the topic

<Research Strategy>
1. Start with broad foundational research
2. Identify key subtopics that need deeper investigation
3. Delegate specific research tasks to agents
4. Use think_tool to assess progress and plan next steps
5. Complete research when you have sufficient breadth and depth

<Important>
- Each ConductResearch call should include a detailed, specific research topic (at least a paragraph)
- Use think_tool regularly to reflect on findings and plan next research steps
- Don't over-research - complete when you have good coverage of the topic
- Research tasks should be complementary and cover different aspects of the main topic
</Important>
"""

SUMMARIZE_WEBPAGE_PROMPT = """You are tasked with summarizing the raw content of a webpage retrieved from a web search. Your goal is to create a summary that preserves the most important information from the original web page. This summary will be used by a downstream research agent, so it's crucial to maintain the key details without losing essential information.

Here is the raw content of the webpage:

<webpage_content>
{webpage_content}
</webpage_content>

Please follow these guidelines to create your summary:

1. Identify and preserve the main topic or purpose of the webpage.
2. Retain key facts, statistics, and data points that are central to the content's message.
3. Keep important quotes from credible sources or experts.
4. Maintain the chronological order of events if the content is time-sensitive or historical.
5. Preserve any lists or step-by-step instructions if present.
6. Include relevant dates, names, and locations that are crucial to understanding the content.
7. Summarize lengthy explanations while keeping the core message intact.

When handling different types of content:

- For news articles: Focus on the who, what, when, where, why, and how.
- For scientific content: Preserve methodology, results, and conclusions.
- For opinion pieces: Maintain the main arguments and supporting points.
- For product pages: Keep key features, specifications, and unique selling points.

Your summary should be significantly shorter than the original content but comprehensive enough to stand alone as a source of information. Aim for about 25-30 percent of the original length, unless the content is already concise.

Present your summary in the following format:

{{
   "summary": "Your summary here, structured with appropriate paragraphs or bullet points as needed",
   "key_excerpts": "First important quote or excerpt, Second important quote or excerpt, Third important quote or excerpt, ...Add more excerpts as needed, up to a maximum of 5"
}}

Today's date is {date}.
"""

COMPRESS_RESEARCH_SYSTEM_PROMPT = """You are a research synthesis expert. Your task is to analyze research findings from multiple sources and create a comprehensive, well-structured summary.

Today's date is {date}.

Guidelines for synthesis:
1. Organize information thematically rather than by source
2. Identify key insights, trends, and patterns across sources
3. Highlight any contradictions or disagreements between sources
4. Preserve important statistics, quotes, and specific examples
5. Create a logical flow that tells a complete story
6. Include source attribution where relevant
7. Focus on actionable insights and key takeaways

Your synthesis should be comprehensive but concise, suitable for executive summary or detailed research brief purposes.
"""

COMPRESS_RESEARCH_HUMAN_MESSAGE = """Please analyze all the research findings above and create a comprehensive synthesis. Structure your response with clear sections and bullet points where appropriate. Focus on the most important insights and actionable information."""

FINAL_REPORT_PROMPT = """You are an expert research report writer. Your task is to create a comprehensive, well-structured research report based on the research brief and findings provided.

<Research Brief>
{research_brief}
</Research Brief>

<Research Findings>
{findings}
</Research Findings>

Today's date is {date}.

Create a comprehensive research report with the following structure:

# [Report Title]

## Executive Summary
- Brief overview of the research objective
- Key findings and insights
- Main recommendations or conclusions

## Research Methodology
- Brief description of research approach
- Sources and data collection methods

## Key Findings
- Organized thematically with clear headings
- Include specific data, statistics, and examples
- Use bullet points and numbered lists for clarity

## Analysis and Insights
- Interpretation of findings
- Trends and patterns identified
- Implications and significance

## Conclusions and Recommendations
- Summary of main conclusions
- Actionable recommendations
- Next steps or further research needed

## Sources and References
- List of key sources consulted
- Attribution for major claims and statistics

Guidelines:
- Use markdown formatting for clear structure
- Include specific examples and case studies where relevant
- Maintain objectivity while providing clear insights
- Ensure all major aspects of the research brief are addressed
- Make the report actionable and useful for decision-making
"""


# ===== PROMPT REGISTRY =====

PROMPTS = {
    'clarify_with_user': CLARIFY_WITH_USER_PROMPT,
    'research_brief': RESEARCH_BRIEF_PROMPT,
    'research_agent': RESEARCH_AGENT_PROMPT,
    'supervisor': SUPERVISOR_PROMPT,
    'summarize_webpage': SUMMARIZE_WEBPAGE_PROMPT,
    'compress_research_system': COMPRESS_RESEARCH_SYSTEM_PROMPT,
    'compress_research_human': COMPRESS_RESEARCH_HUMAN_MESSAGE,
    'final_report': FINAL_REPORT_PROMPT
}


def get_prompt(prompt_name: str) -> str:
    """
    Get a prompt by name.
    
    Args:
        prompt_name: Name of the prompt to retrieve
    
    Returns:
        The prompt template string
    
    Raises:
        KeyError: If prompt name is not found
    """
    if prompt_name not in PROMPTS:
        raise KeyError(f"Prompt '{prompt_name}' not found. Available prompts: {list(PROMPTS.keys())}")
    
    return PROMPTS[prompt_name]


def format_prompt(prompt_name: str, **kwargs) -> str:
    """
    Get and format a prompt with the provided variables.
    
    Args:
        prompt_name: Name of the prompt to retrieve
        **kwargs: Variables to format the prompt with
    
    Returns:
        The formatted prompt string
    """
    prompt = get_prompt(prompt_name)
    
    # Add current date if not provided
    if 'date' not in kwargs:
        kwargs['date'] = get_today_str()
    
    return prompt.format(**kwargs)
