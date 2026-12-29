Weather and News Assistant
This is a small Python project I built while learning how to use tool calling with LangChain.

Instead of answering every question from the language model's own knowledge, the assistant can call external services when it needs information. At the moment, it has two tools: one checks the current weather for a city, and the other searches the web for news related to that city.

The assistant asks me before running a tool, then uses the returned information to prepare its reply.
What it can do
- Answer normal questions through a Groq-hosted language model.
- Check a city's current temperature and weather description using OpenWeatherMap.
- Search for up to four city-related news results using Tavily.
- Ask for confirmation before it runs a tool.
- Keep the conversation history while the program is running.
This is currently a terminal-based project. It does not have a web interface or a weather forecast feature yet.
Tools and libraries
Tool / Library	How I use it
Python	Main language for the project
LangChain	Defines the tools and manages the tool-calling messages
langchain-groq	Connects LangChain to Groq
Groq (openai/gpt-oss-120b)	Language model used by the assistant
OpenWeatherMap	Gets current weather information
Tavily	Searches for news on the web
Requests	Sends the weather API request
python-dotenv	Loads API keys from .env
Rich	Prints messages in the terminal
How it works
1. I enter a question in the terminal, such as What's the weather in Pune?.
2. The question and conversation history are sent to the language model along with the available tool definitions.
3. The model decides whether it can answer directly or needs one of the tools.
4. If it requests a tool, the program asks me to approve or reject the call.
5. After approval, the selected function calls OpenWeatherMap or Tavily.
6. The tool result is added to the conversation, and the model uses it to write the final reply.