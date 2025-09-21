import json
from playwright.sync_api import sync_playwright

def run(start_year, end_year, search_query):
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            #context = browser.new_context()
            context = browser.new_context(user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
              # Bloquea la carga de imágenes, estilos y otros recursos innecesarios
            context.route("**/*", lambda route, request: route.abort() if request.resource_type in ["image", "stylesheet", "font"] else route.continue_())

            page = context.new_page()
            # Abre la página
            page.goto("https://ieeexplore.ieee.org/search/advanced/command")
            page.wait_for_selector("#cmdTextArea", timeout=2000)
            # Encuentra el textarea e ingresa la cadena de búsqueda
            page.fill("#cmdTextArea", search_query)
            # Encuentra el botón de búsqueda y haz clic en él
            page.click("button.xpl-btn-primary.stats-Adv_Command_search")
            # Espera a que la página cargue
            page.wait_for_timeout(2000)
            # Llena los campos de año
            page.fill('input[aria-label="Enter start year of range"]', start_year)
            page.fill('input[aria-label="Enter end year of range"]', end_year)
            # Haz clic en el botón de aplicar
            page.click('button#Year-apply-btn')
            # Espera a que la página se recargue completamente
            page.wait_for_load_state('networkidle')
            # Extrae los títulos, autores, revistas y detalles de los artículos
            resultados = []
            articles = page.query_selector_all('div.List-results-items xpl-results-item')
            for article in articles:
                title_element = article.query_selector('h3 a.fw-bold')
                authors_element = article.query_selector('xpl-authors-name-list')
                revista_element = article.query_selector('a[xplhighlight]')
                publisher_info_element = article.query_selector('div.publisher-info-container')
                if title_element and authors_element and revista_element and publisher_info_element:
                    title = title_element.inner_text()
                    authors = authors_element.inner_text()
                    revista = revista_element.inner_text()
                    year_element = publisher_info_element.query_selector('span[xplhighlight]:first-child')
                    document_type_elements = publisher_info_element.query_selector_all('span[xplhighlight]')
                    publisher_element = publisher_info_element.query_selector('span.publisher-info-container button span:last-child')
                    year = year_element.inner_text() if year_element else "N/A"
                    document_type = document_type_elements[1].inner_text() if len(document_type_elements) > 1 else "N/A"
                    publisher = publisher_element.inner_text() if publisher_element else "N/A"
                    resultados.append({
                        "title": title,
                        "authors": authors,
                        "revista": revista,
                        "year": year,
                        "document_type": document_type,
                        "publisher": publisher
                    })
                else:
                    print("Some elements were not found for an article.")

            # Cierra el navegador
            browser.close()

            # Crea el JSON
            respuesta_fuentes = {
                "resultados_web": resultados,
                "consulta_utilizada": search_query,
                "total_encontrados": len(resultados)
            }

            # Imprime el JSON
            salida = json.dumps(respuesta_fuentes, ensure_ascii=False, indent=4)
            return salida
    except Exception as e:
        print(f"An error occurred: {e}")

start_year = "2020"
end_year = "2021"
search_query = "(person OR people OR individual OR human OR pedestrian) AND (re-identification OR identification OR detect) AND  (face OR facial) AND  (soft-biometric OR visual appearance OR visual features OR physical appearance)"
salida_data = run(start_year, end_year, search_query)
print(salida_data)