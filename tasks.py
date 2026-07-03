from crewai import Task

def create_analysis_task(agent):
    return Task(
        description=(
            "Analyze the following startup idea for a business named '{business_name}':\n"
            "Startup Idea: {startup_idea}\n\n"
            "Identify and document:\n"
            "1. Target Audience: Define the primary and secondary target customers, their characteristics, and behavior.\n"
            "2. Problem Statement: Clearly articulate the core pain points and challenges this startup intends to solve.\n"
            "3. Solution: Explain how the startup's idea solves these problems.\n"
            "4. Unique Value Proposition (UVP): Formulate a clear and compelling statement of what makes this solution unique and worth paying for."
        ),
        expected_output="A structured analysis report containing the target audience definition, problem statement, solution description, and unique value proposition.",
        agent=agent
    )

def create_research_task(agent):
    return Task(
        description=(
            "Perform market research for '{business_name}' based on the startup idea: {startup_idea}\n\n"
            "Identify and document:\n"
            "1. Competitor Overview: Identify direct and indirect competitors based on general knowledge. Describe their strengths and weaknesses.\n"
            "2. Opportunities: Highlight current market trends, technology advancements, or demographic shifts that present growth opportunities.\n"
            "3. Risks: Outline the primary market, regulatory, operational, or financial risks, and suggest simple mitigation strategies.\n\n"
            "CRITICAL: Do not invent fake statistics, fake market share data, or unsupported facts. Rely on logic and pre-existing knowledge."
        ),
        expected_output="A market research report outlining competitors, opportunities, and risks with mitigation strategies.",
        agent=agent
    )

def create_writing_task(agent):
    return Task(
        description=(
            "Combine the findings from the Business Analyst and the Market Research Specialist into a polished, professional Business Plan for '{business_name}'.\n\n"
            "The final business plan must be written in professional Markdown format and MUST include the following sections:\n"
            "- Business Summary\n"
            "- Problem Statement\n"
            "- Solution\n"
            "- Target Customers\n"
            "- Value Proposition\n"
            "- Competitor Overview\n"
            "- Opportunities\n"
            "- Risks\n"
            "- Simple Revenue Model: A suggested, practical revenue generation strategy tailored to the startup idea.\n"
            "- Conclusion\n\n"
            "Ensure the formatting is clean, with clear headings, bullet points where appropriate, and a cohesive, executive tone."
        ),
        expected_output="A complete, professional, and well-structured business plan in Markdown format containing all required sections.",
        agent=agent
    )
