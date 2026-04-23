import os
import requests
import base64
import datetime
from google import genai
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.theme import Theme
from prompt_toolkit import PromptSession
from prompt_toolkit.history import InMemoryHistory
from prompt_toolkit.key_binding import KeyBindings

# --- UI Setup ---
console = Console(theme=Theme({"accent": "#800080", "white": "white"}))

# --- Global State ---
LAST_QUESTION = ""
LAST_RESPONSE = ""
current_idx = 0
kb = KeyBindings()

# --- API Key Setup ---
# Looks for GEMINI_KEY_1 through GEMINI_KEY_5 in your environment
keys = [os.environ.get(f"GEMINI_KEY_{i}") for i in range(1, 6) if os.environ.get(f"GEMINI_KEY_{i}")]

if not keys:
    console.print("[bold red]ERROR: No API keys found! Set GEMINI_KEY_1 to 5.[/bold red]")
    exit(1)

clients = [genai.Client(api_key=k) for k in keys]

# --- Helper Functions ---

def copy_to_clipboard_osc52(text):
    """Copies text to host clipboard using terminal escape sequences (OSC52)."""
    try:
        b64_text = base64.b64encode(text.encode()).decode()
        print(f"\033]52;c;{b64_text}\a", end="", flush=True)
    except:
        pass

def save_to_log(question, response):
    """Appends the Q&A to a text file with clean formatting."""
    try:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open("blackday_chat.txt", "a", encoding="utf-8") as f:
            f.write(f"{'='*60}\n")
            f.write(f"TIMESTAMP: {timestamp}\n")
            f.write(f"QUESTION:  {question}\n")
            f.write(f"{'-'*60}\n")
            f.write(f"RESPONSE:\n{response}\n")
            f.write(f"{'='*60}\n\n")
    except Exception as e:
        console.print(f"[bold red]Save Error:[/bold red] {e}")

def get_chennai_weather():
    """Fetches current weather for Chennai."""
    try:
        # format: %t (temp), %C (condition)
        response = requests.get("https://wttr.in/Chennai?format=%t+%C", timeout=5)
        return response.text.strip().encode('ascii', 'ignore').decode('ascii')
    except:
        return "Weather Unavailable"

def get_round_robin_response(user_input):
    """Rotates keys uniformly for every request."""
    global current_idx
    client = clients[current_idx]
    
    # Move to next key for next time
    current_idx = (current_idx + 1) % len(keys)
    
    chat = client.chats.create(model="gemini-2.5-flash-lite")
    return chat.send_message(user_input, config={"system_instruction": "You are Blackday AI. Be sharp, concise, and helpful."})

# --- Key Bindings ---

@kb.add('c-n') 
def _(event):
    """Ctrl+N: Copy last response and Save to file."""
    global LAST_QUESTION, LAST_RESPONSE
    if LAST_RESPONSE:
        copy_to_clipboard_osc52(LAST_RESPONSE)
        save_to_log(LAST_QUESTION, LAST_RESPONSE)
        console.print("[italic #800080]✓ Copied & Logged[/italic #800080]", end="\r")

@kb.add('c-y')
def _(event):
    """Ctrl+Y: Paste from macOS clipboard using pbpaste."""
    try:
        with os.popen('pbpaste') as f:
            clipboard_content = f.read()
        if clipboard_content:
            event.current_buffer.insert_text(clipboard_content)
    except:
        pass

# --- Main Interface ---

def blackday_interface():
    global LAST_QUESTION, LAST_RESPONSE
    weather = get_chennai_weather()
    
    console.print(Panel.fit(
        f"[white]Hello Hari.[/white]\n[#800080]BLACKDAY v2.0[/#800080]\n[white]Chennai:[/white] [bold white]{weather}[/bold white]",
        border_style="#800080"
    ))
    
    session = PromptSession(history=InMemoryHistory(), key_bindings=kb)
    
    while True:
        try:
            user_input = session.prompt("◎ >>> ")
            
            if not user_input.strip():
                continue
            if user_input.lower() in ["exit", "quit"]:
                break
            
            # Store question for logging
            LAST_QUESTION = user_input
            
            with console.status("[bold #800080]Analyzing...[/bold #800080]"):
                response = get_round_robin_response(user_input)
                LAST_RESPONSE = response.text 
            
            console.print(Panel(Markdown(LAST_RESPONSE), border_style="#800080"))

        except (KeyboardInterrupt, EOFError):
            break
        except Exception as e:
            console.print(f"[bold red]ERROR:[/bold red] {e}")

if __name__ == "__main__":
    blackday_interface()