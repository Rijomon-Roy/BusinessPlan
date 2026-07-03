import logging
from crewai import Crew, Process
from agents import (
    create_business_analyst,
    create_market_researcher,
    create_business_plan_writer
)
from tasks import (
    create_analysis_task,
    create_research_task,
    create_writing_task
)

logger = logging.getLogger("business-plan-ai.crew")

def run_business_plan_crew(business_name: str, startup_idea: str):
    """
    Sets up and executes the CrewAI multi-agent workflow to generate a business plan.
    """
    logger.info(f"Initializing Crew for Business: {business_name}")
    
    # 1. Instantiate agents
    analyst = create_business_analyst()
    researcher = create_market_researcher()
    writer = create_business_plan_writer()
    
    # 2. Instantiate tasks with inputs
    analysis_task = create_analysis_task(analyst)
    research_task = create_research_task(researcher)
    writing_task = create_writing_task(writer)
    
    # 3. Assemble the Crew
    crew = Crew(
        agents=[analyst, researcher, writer],
        tasks=[analysis_task, research_task, writing_task],
        process=Process.sequential,
        verbose=True
    )
    
    # 4. Execute the Crew
    inputs = {
        "business_name": business_name,
        "startup_idea": startup_idea
    }
    
    logger.info("Starting Crew execution...")
    result = crew.kickoff(inputs=inputs)
    logger.info("Crew execution completed successfully.")
    
    return result
