import requests
from bs4 import BeautifulSoup
import pandas as pd
from rich.console import Console
from rich.table import Table
from rich.progress import track
from rich.panel import Panel
from rich.text import Text
import time

console = Console()

def fetch_books_data(num_pages=2):
    """Scrapes data from the public sandbox site books.toscrape.com."""
    base_url = "http://books.toscrape.com/catalogue/page-{}.html"
    books_data = []

    console.print(Panel.fit("[bold cyan]Starting Web Scraping Job...[/bold cyan]\n[green]Target:[/green] books.toscrape.com", border_style="cyan"))
    
    for page in track(range(1, num_pages + 1), description="[yellow]Scraping Web Pages & Handling HTML...[/yellow]"):
        url = base_url.format(page)
        try:
            # 1. Fetch the webpage
            response = requests.get(url)
            response.raise_for_status()
            
            # 2. Parse HTML structure with BeautifulSoup
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 3. Web Navigation: Identify relevant dataset containers
            books = soup.find_all('article', class_='product_pod')
            
            for book in books:
                title = book.h3.a['title']
                price = book.find('p', class_='price_color').text.strip()
                rating_class = book.p['class'][1]
                availability = book.find('p', class_='instock availability').text.strip()
                
                # 4. Collect Accurate Data
                books_data.append({
                    "Title": title,
                    "Price": price,
                    "Rating": rating_class,
                    "Availability": availability
                })
                
            time.sleep(1) # Be polite to the server by adding a small delay
        except Exception as e:
            console.print(f"[bold red]Error scraping page {page}:[/bold red] {e}")

    return books_data

def display_data(data):
    """Displays the scraped data in a colorful, attractive table."""
    if not data:
        console.print("[bold red]No data to display![/bold red]")
        return
        
    table = Table(title="[bold magenta]Sample Extracted Data[/bold magenta]", show_header=True, header_style="bold yellow")
    table.add_column("Title", style="cyan", max_width=50)
    table.add_column("Price", style="green")
    table.add_column("Rating", style="blue")
    table.add_column("Availability", style="white")

    # Display only first 10 rows for the terminal
    for item in data[:10]:
        table.add_row(item['Title'], item['Price'], item['Rating'], item['Availability'])

    console.print(table)
    if len(data) > 10:
        console.print(f"[italic gray]... and {len(data) - 10} more rows hidden in console view.[/italic gray]")

def save_to_csv(data, filename="custom_books_dataset.csv"):
    """Creates a custom dataset tailored for analysis needs."""
    if not data:
        return
    
    df = pd.DataFrame(data)
    df.to_csv(filename, index=False, encoding='utf-8')
    console.print(f"\n[bold green][OK][/bold green] Successfully created custom dataset tailored for analysis: [bold blue]{filename}[/bold blue]!")
    
    # Dataset Summary Panel
    console.print(Panel(
        f"Total Records Collected: [bold yellow]{len(df)}[/bold yellow]\n"
        f"Columns Extracted: {', '.join(df.columns)}",
        title="[bold green]Dataset Summary[/bold green]",
        border_style="green"
    ))

def main():
    console.clear()
    
    # Attractive header with colors
    title = Text("BeautifulSoup Advanced Web Scraper", justify="center", style="bold magenta on black")
    console.print(title)
    console.print("[italic cyan]Fulfills requirements: Data Extraction, HTML parsing, Custom Datasets[/italic cyan]", justify="center")
    console.print("\n")
    
    # Scrape data from 3 pages
    data = fetch_books_data(num_pages=5) 
    
    console.print("\n")
    # Show it beautifully
    display_data(data)
    # Save the dataset
    save_to_csv(data)
    
if __name__ == "__main__":
    main()
