import asyncio
from datetime import datetime
from semantic_kernel import Kernel
from semantic_kernel.agents import ChatCompletionAgent, ChatHistoryAgentThread
from semantic_kernel.connectors.ai import FunctionChoiceBehavior
from semantic_kernel.connectors.mcp import MCPSsePlugin
from semantic_kernel.functions import KernelArguments
from ai_model.agent_llm_factory import AgentLLMFactory
from utils.logger import log
from prompt.prompt_factory import PromptFactory
from config.credential_manager import get_key

AGENT_NAME = "figma_agent"

class FigmaAgent:

    def __init__(self):
        self.plugin_config = self._load_plugin_config()

    def _load_plugin_config(self):
        config_path = get_key("PLUGINS_CONFIG_FILE")
        import json
        with open(config_path, "r") as f:
            data = json.load(f)
            for item in data:
                if "figma_plugin" in item:
                    return item["figma_plugin"]
        return {}

    def extract_consumed_token_count(self, result):
        if result and hasattr(result, "metadata"):
            usage = result.metadata.get("usage")
            if usage and hasattr(usage, "total_tokens"):
                return usage.total_tokens
        return 0

    async def get_agent(self):
        kernel = Kernel()

        log.debug(f"Initializing [🤖] {AGENT_NAME}")

        chat_service = AgentLLMFactory.get_chat_completion()
        kernel.add_service(chat_service)

        # 🔥 Attach Figma MCP Server
        figma_mcp_url = self.plugin_config.get("sse_server_url")
        if not figma_mcp_url:
            raise RuntimeError("figma_plugin.sse_server_url not configured")

        figma_plugin = MCPSsePlugin(
            name="figma",
            url=figma_mcp_url
        )

        kernel.add_plugin(figma_plugin)

        # Allow auto tool calling
        settings = kernel.get_prompt_execution_settings_from_service_id(chat_service.service_id)
        settings.function_choice_behavior = FunctionChoiceBehavior.Auto()

        prompt = PromptFactory().get_agent_prompt()

        agent = ChatCompletionAgent(
            kernel=kernel,
            name=AGENT_NAME,
            description="Figma to React JSX Agent",
            instructions=prompt,
            arguments=KernelArguments(settings=settings)
        )

        return agent

    async def run(self):
        """
            Runs the calculation agent in an interactive loop.
        """
        simple_agent = await self.get_agent()

        # Create Chat History

        thread: ChatHistoryAgentThread = None

        total_tokens_consumed = 0

        # while development keep in mind this is a while true loop.
        # ensure you implement the right logic for exit and only for testing
        while True:
            user_input = input("Enter something (type 'q' or 'quit' to exit): ")
            if user_input.lower() in ['q', 'quit']:
                print("Exiting...")
                break

            arguments = KernelArguments(
                now=datetime.now().strftime("%Y-%m-%d %H:%M")
            )

            result = None

            async for response in simple_agent.invoke(messages=user_input, thread=thread, arguments=arguments):
                result = response
                thread = response.thread

            assistant_response = result.content
            current_token_consumed = self.extract_consumed_token_count(result)
            total_tokens_consumed = total_tokens_consumed + current_token_consumed
            # Print the results
            log.debug("Assistant > " + str(assistant_response))
            log.debug("Current Token Consumed : " + str(current_token_consumed))
            log.debug("Total Token Consumed : " + str(total_tokens_consumed))

if __name__ == "__main__":
    asyncio.run(FigmaAgent().run())
