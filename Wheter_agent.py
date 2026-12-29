from dotenv import load_dotenv
load_dotenv()
from langchain_groq import ChatGroq
from tavily import TavilyClient
from langchain_core.tools import tool
import os 
import requests
from rich import print
from langchain_core.messages import HumanMessage,ToolMessage,AIMessage

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.7
)
# tool for weather
@tool
def get_wether(city:str) ->str:
    "This tool is use for get the current weather"
    api_key = os.getenv("OPENWEATHERMAP_API_KEY")
    if not api_key:
        return "error: openweathe_api_key is missing"
    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": api_key,
        "units": "metric"  # Returns temperature in Celsius
    }

    response = requests.get(url=url,params=params,timeout=10)
    data = response.json()

    if response.status_code != 200:
        return f"failed to featch the weather {response.status_code}"

    temp = data["main"]["temp"]
    description = data["weather"][0]["description"]

    return f"city : {city}  temp : {temp}  ,  description : {description}"

# tool for letest news
tavily_client = TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
    )
@tool 
def get_letast_news(city:str) -> str:
    "This tool is use for get the latest news "

    response = tavily_client.search(
        query=f"Letest news in :{city}",
        search_depth="basic",
        max_results=4
    )

    results = response.get("results",[])

    if not results:
        return f"no letest news for city : {city}"

    news_list =[]
    for r in results:
        title = r.get("title","No title")
        url = r.get("url","")
        snippet = r.get("content","")

        news_list.append(f"-{title}  # {url}  @ {snippet}")

    return f"letest {city} news :\n\n"+"\n\n".join(news_list)

tools = {
    "get_wether":get_wether,
    "get_letast_news":get_letast_news
}
message = []
llm_with_tool = llm.bind_tools([get_wether,get_letast_news])
print("                          Welcome to AI world")
print("\n\n for quit enter exit")
while True:
    user_query = input("You : ")
    if user_query.lower() == "exit":
        break
    message.append(HumanMessage(user_query))
    while True:
        result = llm_with_tool.invoke(message)
        message.append(result)

        if result.tool_calls:
            for tool_call in result.tool_calls:
                tool_name = tool_call["name"]

                conformation = input(f"Do you want to call {tool_name} enter (Yes/No)")

                if conformation.lower() == "no":
                    print("The tool call not provided")
                    break
                else:
                    tool_result = tools[tool_name].invoke(tool_call)
                    message.append(ToolMessage(content=tool_result,tool_call_id= tool_call["id"]))
            continue
        else:
            print(result.content)
            break


