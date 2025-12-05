import requests
import json
import os
import sys
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.tree import Tree
from rich.prompt import Prompt
from rich.progress import Progress, SpinnerColumn, TextColumn

API_KEY = "8fe23aa6"
BASE_URL = "http://www.omdbapi.com/"
DATA_FILE = "watchlist.json"

console = Console()

def get_watchlist():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r") as file:
            return json.load(file)
    except:
        return []

def save_movie(movie):
    data = get_watchlist()
    
    if any(m['Title'] == movie['Title'] for m in data):
        console.print("[bold red]❌ Movie already in watchlist![/bold red]")
        return

    entry = {
        "Title": movie.get("Title"),
        "Year": movie.get("Year"),
        "Rating": movie.get("imdbRating")
    }
    
    data.append(entry)
    
    with open(DATA_FILE, "w") as file:
        json.dump(data, file, indent=4)
    
    console.print(f"[bold green]✅ Saved '{movie['Title']}' successfully![/bold green]")

def search_movie(name):
    try:
        # Try Exact Match
        params = {'t': name, 'apikey': API_KEY}
        data = requests.get(BASE_URL, params=params).json()
        
        if data.get("Response") == "True":
            return {"status": "found", "data": data}
        
        # Try General Search
        params = {'s': name, 'apikey': API_KEY}
        data = requests.get(BASE_URL, params=params).json()
        
        if data.get("Response") == "True":
            return {"status": "list", "data": data.get("Search")}

        # Try First Word Search (Auto-fix)
        first_word = name.split()[0]
        if len(first_word) > 2 and first_word != name:
            params = {'s': first_word, 'apikey': API_KEY}
            data = requests.get(BASE_URL, params=params).json()
            
            if data.get("Response") == "True":
                return {"status": "list", "data": data.get("Search")}

        return {"status": "error", "msg": "Movie not found"}

    except:
        return {"status": "error", "msg": "Connection Error"}

def show_movie(data):
    grid = Table.grid(expand=True)
    grid.add_column(style="bold yellow")
    grid.add_column(style="white")

    grid.add_row("Year:", data.get('Year'))
    grid.add_row("Rating:", f"{data.get('imdbRating')}/10")
    grid.add_row("Genre:", data.get('Genre'))
    grid.add_row("Director:", data.get('Director'))
    grid.add_row("Cast:", data.get('Actors'))
    grid.add_row("Plot:", f"[italic cyan]{data.get('Plot')}[/italic cyan]")

    panel = Panel(
        grid,
        title=f"[bold green]🎥 {data.get('Title')}[/bold green]",
        border_style="green"
    )
    console.print(panel)

def show_list(results):
    console.print("\n[bold orange1]Did you mean:[/bold orange1]")
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Title")
    table.add_column("Year")

    for item in results[:5]:
        table.add_row(item['Title'], item['Year'])
    console.print(table)

def main():
    console.clear()
    console.print(Panel.fit("[bold magenta]🎬 MOVIE MANAGER PROJECT[/bold magenta]"))
    
    while True:
        console.print("\n[1] Search Movie  [2] Watchlist  [3] Exit")
        choice = Prompt.ask("Choose", choices=["1", "2", "3"], default="1")

        if choice == "3":
            console.print("[red]Exiting...[/red]")
            break

        elif choice == "2":
            movies = get_watchlist()
            if not movies:
                console.print("[yellow]Watchlist is empty.[/yellow]")
            else:
                tree = Tree(f"[blue]Saved Movies ({len(movies)})[/blue]")
                for m in movies:
                    tree.add(f"{m['Title']} ({m['Year']})")
                console.print(tree)

        elif choice == "1":
            query = console.input("[green]Enter Name: [/green]").strip()
            if not query: continue

            with Progress(SpinnerColumn(), TextColumn("[cyan]Searching...[/cyan]"), transient=True) as progress:
                progress.add_task("", total=None)
                result = search_movie(query)

            if result["status"] == "error":
                console.print(f"[red]❌ {result['msg']}[/red]")
            elif result["status"] == "list":
                show_list(result["data"])
            elif result["status"] == "found":
                show_movie(result["data"])
                if Prompt.ask("Save?", choices=["y", "n"]) == "y":
                    save_movie(result["data"])

if __name__ == "__main__":
    main()