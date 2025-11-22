import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import requests
from bs4 import BeautifulSoup
import csv
import os
import threading

class WebScraperApp:
    def __init__(self, master):
        self.master = master
        master.title("Web Scraper - Task 04")
        
        master.attributes('-fullscreen', True)
        
        self.primary_color = "#3498DB"
        self.secondary_color = "#2ECC71"
        self.bg_color = "#ECF0F1"
        self.text_color = "#2C3E50"
        
        self.title_font = ('Arial', 30, 'bold')
        self.label_font = ('Arial', 18)
        self.input_font = ('Arial', 16)
        self.button_font = ('Arial', 16, 'bold')

        # Updated default URL to the Books to Scrape website
        self.url_input = tk.StringVar(value="http://books.toscrape.com/")
        self.status_text = tk.StringVar(value="Ready to scrape! Selectors are tuned for Books to Scrape.")
        
        self.apply_styles()
        self.create_widgets()

    def apply_styles(self):
        self.master.configure(bg=self.bg_color)
        
        self.style = ttk.Style()
        self.style.theme_use('alt') 

        self.style.configure('.', background=self.bg_color, foreground=self.text_color, font=self.label_font)
        self.style.configure('TFrame', background=self.bg_color)
        self.style.configure('TLabel', background=self.bg_color, foreground=self.text_color, font=self.label_font)
        
        self.style.configure('TEntry', fieldbackground='white', foreground=self.text_color, font=self.input_font, padding=10, relief="solid")
        
        self.style.configure('TButton', background=self.secondary_color, foreground='white', 
                             font=self.button_font, borderwidth=0, relief="flat", padding=[20, 10])
        self.style.map('TButton',
                       background=[('active', '#27AE60')], 
                       foreground=[('active', 'white')])

        self.style.configure('Status.TLabel', font=('Arial', 20, 'bold'), foreground=self.primary_color,
                             background=self.bg_color)

        self.style.configure('Exit.TButton', background='#E74C3C', foreground='white', font=('Arial', 14, 'bold'), padding=[10, 5])
        self.style.map('Exit.TButton', background=[('active', '#C0392B')])

    def create_widgets(self):
        main_frame = ttk.Frame(self.master, padding="60")
        
        self.master.grid_rowconfigure(0, weight=1)
        self.master.grid_columnconfigure(0, weight=1)
        main_frame.grid(row=0, column=0, sticky='nsew')
        main_frame.grid_columnconfigure(0, weight=1)
        
        title_label = ttk.Label(main_frame, text="🔍 E-COMMERCE DATA EXTRACTOR", 
                                font=self.title_font, foreground=self.primary_color)
        title_label.grid(row=0, column=0, pady=(0, 40), sticky='ew')

        url_label = ttk.Label(main_frame, text="Enter Target URL:")
        url_label.grid(row=1, column=0, pady=(10, 5), sticky='w')
        
        url_entry = ttk.Entry(main_frame, textvariable=self.url_input, width=80)
        url_entry.grid(row=2, column=0, pady=(0, 30), sticky='ew')

        self.scrape_button = ttk.Button(main_frame, text="🚀 START SCRAPING & SAVE", command=self.start_scraping_thread)
        self.scrape_button.grid(row=3, column=0, pady=30, sticky='ew')
        
        status_label = ttk.Label(main_frame, text="STATUS:", font=('Arial', 20, 'bold'))
        status_label.grid(row=4, column=0, pady=(30, 5), sticky='w')
        
        status_display = ttk.Label(main_frame, textvariable=self.status_text, style='Status.TLabel', wraplength=700)
        status_display.grid(row=5, column=0, pady=(0, 40), sticky='ew')

        exit_button = ttk.Button(main_frame, text="EXIT", command=self.master.destroy, 
                                 style='Exit.TButton', width=10) 
        exit_button.grid(row=6, column=0, pady=40)

    def fetch_and_parse(self, url):
        self.status_text.set(f"Fetching data from {url}...")
        self.scrape_button.config(state=tk.DISABLED) 
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept-Language': 'en-US,en;q=0.9',
            }
            response = requests.get(url, headers=headers, timeout=25)
            response.raise_for_status() 

            soup = BeautifulSoup(response.content, 'html.parser')
            products = []
            
            # --- BOOKS TO SCRAPE SPECIFIC SELECTORS ---
            # Main container for book listings
            product_containers = soup.find_all('article', class_='product_pod')
            
            if not product_containers:
                self.status_text.set("Warning: No product containers found on the page.")
                return []

            for item in product_containers:
                # Name: title is in the 'title' attribute of the <a> tag inside the <h3>
                name_tag = item.find('h3').find('a')
                # Price: price is inside a <p> tag with class 'price_color'
                price_tag = item.find('p', class_='price_color')
                # Rating: rating is in the 'class' attribute of the <p> tag
                rating_tag = item.find('p', class_='star-rating')
                
                name = name_tag['title'].strip() if name_tag and 'title' in name_tag.attrs else "N/A"
                price = price_tag.text.strip() if price_tag else "N/A"
                
                rating_class = rating_tag['class'] if rating_tag and 'class' in rating_tag.attrs else []
                # The second class is the rating (e.g., 'One', 'Two', 'Five')
                rating = rating_class[1] if len(rating_class) > 1 else "N/A"
                
                products.append({
                    'Name': name,
                    'Price': price,
                    'Rating': rating
                })
            
            return products

        except requests.exceptions.RequestException as e:
            self.status_text.set(f"❌ Connection or Request Error: {e}. Check URL and internet connection.")
            return []
        finally:
            self.scrape_button.config(state=tk.NORMAL)

    def save_to_csv(self, data):
        if not data:
            self.status_text.set("Error: No data extracted to save.")
            return False

        filepath = filedialog.asksaveasfilename(
            defaultext=".csv",
            filetypes=[("CSV files", "*.csv")],
            title="Save Extracted Product Data"
        )
        
        if not filepath:
            self.status_text.set("Save cancelled by user.")
            return False

        try:
            fieldnames = ['Name', 'Price', 'Rating']
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            
            self.status_text.set(f"✅ Success! Data saved to: {os.path.basename(filepath)}. Found {len(data)} products.")
            return True
        except Exception as e:
            self.status_text.set(f"❌ Error saving file: {e}")
            return False

    def scrape_and_save(self):
        url = self.url_input.get()
        self.status_text.set("Starting web request...")
        
        extracted_data = self.fetch_and_parse(url)
            
        if extracted_data:
            self.status_text.set(f"Data extraction complete. Found {len(extracted_data)} products. Preparing to save...")
            self.master.update() 
            self.save_to_csv(extracted_data)
        elif self.status_text.get() == "Starting web request...":
            self.status_text.set("Extraction failed. No products found or an unknown error occurred.")
    
    def start_scraping_thread(self):
        thread = threading.Thread(target=self.scrape_and_save)
        thread.start()

if __name__ == "__main__":
    root = tk.Tk()
    app = WebScraperApp(root)
    root.mainloop()