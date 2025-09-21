import json
from playwright.sync_api import sync_playwright

def runMed(start_year, end_year, search_query):
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)  # Cambiar a False para ver el navegador
            context = browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
            page = context.new_page()
            
            # Construct the URL with the year range
            base_url = "https://pubmed.ncbi.nlm.nih.gov/"
            query_param = f"?term={search_query}&filter=years.{start_year}-{end_year}&timeline=expanded"
            full_url = base_url + query_param
            
            # Navigate to the constructed URL
            page.goto(full_url)
            
            # Wait for navigation to complete
            page.wait_for_load_state('networkidle')
            
            # Add additional wait time to ensure all elements are loaded
            page.wait_for_timeout(5000)  # 10 segundos
            
            # Print the URL of the current page to verify navigation
            print(f"Current page URL: {page.url}")
            
            # Extract data from the current page
            articles = page.query_selector_all('.docsum-wrap')
            print(f"Number of articles found: {len(articles)}")
            
            if len(articles) == 0:
                print("No articles found. Checking page content for debugging...")
                print(page.content())  # Imprimir el contenido de la página para depuración
            
            results = []
            for article in articles:
                title_element = article.query_selector('.docsum-title')
                link_element = article.query_selector('.docsum-title')
                authors_element = article.query_selector('.docsum-authors')
                citation_element = article.query_selector('.docsum-journal-citation')
                pmid_element = article.query_selector('.docsum-pmid')
                snippet_element = article.query_selector('.full-view-snippet')
                publication_type_element = article.query_selector('.publication-type')
                
                title = title_element.inner_text() if title_element else 'N/A'
                link = link_element.get_attribute('href') if link_element else 'N/A'
                authors = authors_element.inner_text() if authors_element else 'N/A'
                citation = citation_element.inner_text() if citation_element else 'N/A'
                pmid = pmid_element.inner_text() if pmid_element else 'N/A'
                snippet = snippet_element.inner_text() if snippet_element else 'N/A'
                publication_type = publication_type_element.inner_text() if publication_type_element else 'N/A'
                
                results.append({
                    'title': title,
                    'link': f"https://pubmed.ncbi.nlm.nih.gov{link}" if link != 'N/A' else 'N/A',
                    'authors': authors,
                    'citation': citation,
                    'pmid': pmid,
                    'snippet': snippet,
                    'publication_type': publication_type
                })
            
            browser.close()
            return results
    except Exception as e:
        print(f"Error launching browser: {str(e)}")
        return None

start_year = "2020"
end_year = "2021"
search_query = "(person OR people OR individual OR human OR pedestrian) AND (re-identification OR identification OR detect) AND (face OR facial) AND (soft-biometric OR visual appearance OR visual features OR physical appearance)"
salida_data = runMed(start_year, end_year, search_query)
print(json.dumps(salida_data, indent=2))