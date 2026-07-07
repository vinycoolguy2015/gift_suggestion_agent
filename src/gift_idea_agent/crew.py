from crewai import Agent, Crew, Task, Process, LLM
from crewai.project import CrewBase, agent, crew, task

from gift_idea_agent.tools import SiteSearchTool, MultiSiteSearchTool

bedrock_llm = LLM(
    model="bedrock/amazon.nova-pro-v1:0",
    temperature=0.7,
)


@CrewBase
class GiftIdeaCrew:
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def gift_researcher(self) -> Agent:
        return Agent(
            config=self.agents_config["gift_researcher"],
            tools=[SiteSearchTool(), MultiSiteSearchTool()],
            llm=bedrock_llm,
            verbose=True,
        )

    @agent
    def gift_curator(self) -> Agent:
        return Agent(
            config=self.agents_config["gift_curator"],
            llm=bedrock_llm,
            verbose=True,
        )

    @task
    def research_gifts(self) -> Task:
        return Task(
            config=self.tasks_config["research_gifts"],
            agent=self.gift_researcher(),
        )

    @task
    def curate_recommendations(self) -> Task:
        return Task(
            config=self.tasks_config["curate_recommendations"],
            agent=self.gift_curator(),
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
