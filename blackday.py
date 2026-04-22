import os
import requests
from google import genai
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.theme import Theme

# Setup Purple/Black/White Theme
console = Console(theme=Theme({
    "accent": "#800080",  # Purple
    "white": "white",
    "error": "bold red"
}))

# Load 5 keys from environment
keys = [os.environ.get(f"GEMINI_KEY_{i}") for i in range(1, 6) if os.environ.get(f"GEMINI_KEY_{i}")]
if not keys:
    console.print("[bold red]ERROR: No API keys found in .env![/bold red]")
    exit(1)

# Initialize Client Pool
current_idx = 0
clients = [genai.Client(api_key=k) for k in keys]
chat = clients[current_idx].chats.create(model="gemini-2.5-flash-lite")

def get_chennai_weather():
    try:
        response = requests.get("https://wttr.in/Chennai?format=3", timeout=5)
        return response.text.strip() if response.status_code == 200 else "Unavailable"
    except: return "Service Unreachable"

def send_message_with_rotation(user_input):
    global current_idx, chat
    try:
        return chat.send_message(user_input, config={"system_instruction": "You are Blackday."})
    except Exception as e:
        if "429" in str(e):
            current_idx = (current_idx + 1) % len(keys)
            chat = clients[current_idx].chats.create(model="gemini-2.5-flash-lite")
            return chat.send_message(user_input)
        raise e

def blackday_interface():
    weather = get_chennai_weather()
    console.print(Panel.fit(
        f"[white]Hello Hari.[/white]\n[#800080]BLACKDAY v2.0[/#800080]\n[white]Chennai:[/white] [bold white]{weather}[/bold white]",
        border_style="#800080"
    ))
    
    while True:
        try:
            user_input = console.input("[#800080]◎ >>> [/#800080]")
            if user_input.lower() in ["exit", "quit"]: break
            
            with console.status("[bold #800080]Analyzing...[/bold #800080]"):
                response = send_message_with_rotation(user_input)
            
            console.print(Panel(Markdown(response.text), border_style="#800080"))
        except Exception as e:
            console.print(f"[bold red]CRITICAL ERROR:[/bold red] {e}")

if __name__ == "__main__":
    blackday_interface()