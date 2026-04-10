from playwright.sync_api import sync_playwright
import os

def check_dashboard():
    dashboard_path = "C:/Projects/meta-paradigm-shift/dashboard/index.html"
    file_url = f"file:///{dashboard_path.replace('\\', '/')}"
    
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        
        errors = []
        page.on("console", lambda msg: errors.append(f"Console {msg.type}: {msg.text}"))
        page.on("pageerror", lambda err: errors.append(f"Page Error: {err.message}"))
        
        print(f"Opening: {file_url}")
        page.goto(file_url)
        
        # Check if the title is correct
        title = page.title()
        print(f"Dashboard Title: {title}")
        
        # Check for visible elements
        h1_text = page.inner_text("h1")
        print(f"H1 Text: {h1_text}")
        
        if errors:
            print("\nErrors Found:")
            for err in errors:
                print(err)
        else:
            print("\nNo console errors or page errors found.")
            
        browser.close()

if __name__ == "__main__":
    check_dashboard()
