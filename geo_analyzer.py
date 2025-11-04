"""
GEO (Generative Engine Optimization) Analysis Module
Creates structured analysis with metrics for interactive dashboards
"""

import json

def create_structured_geo_prompt(search_query, full_response_text, product_links, sources, metrics, raw_scraper_output):
    """
    Create a prompt that asks the LLM to analyze raw scraper output and return structured JSON data.
    
    Args:
        search_query: The original search query sent to ChatGPT
        full_response_text: The complete text response from ChatGPT
        product_links: List of dicts with product data {'name': str, 'stores': [{'store': str, 'url': str}]}
        sources: List of dicts with source data {'title': str, 'url': str, 'domain': str}
        metrics: Dict with pre-calculated metrics from scraper
        raw_scraper_output: Raw text output from all scraper print statements
    
    Returns:
        str: Formatted prompt requesting structured JSON output
    """
    
    prompt = f"""You are a GEO (Generative Engine Optimization) analyst. Analyze the following raw scraper output from a ChatGPT search result and return a structured JSON response.

## Input Data

**Query**: "{search_query}"

**Raw Scraper Output** (contains all extracted products, stores, and sources):
```
{raw_scraper_output}
```

## Required JSON Output Structure

Analyze the raw scraper output above and return a valid JSON object with the following structure:

```json
{{
  "products_table": [
    {{
      "product_name": "Product Name",
      "stores": ["Store 1", "Store 2"],
      "price": "$XX.XX",
      "source": "widget/links"
    }}
  ],
  
  "stores_table": [
    {{
      "store_name": "Store Name", 
      "products_carried": ["Product 1", "Product 2"],
      "url": "https://...",
      "mentions": 3
    }}
  ],
  
  "sources_table": [
    {{
      "site_name": "Site Name",
      "title": "Article Title", 
      "url": "https://...",
      "domain": "example.com"
    }}
  ],
  
  "analysis": {{
    "total_products_found": 0,
    "total_stores_found": 0,
    "total_sources_found": 0,
    "brand_mentions": {{"Brand A": 2, "Brand B": 1}},
    "store_mentions": {{"Store X": 3, "Store Y": 2}},
    "share_of_voice": {{"Brand A": 66.7, "Brand B": 33.3}},
    "sentiment": "positive/neutral/negative",
    "authority": "high/medium/low", 
    "depth": "comprehensive/moderate/limited",
    "key_findings": [
      "Finding 1",
      "Finding 2",
      "Finding 3"
    ]
  }}
}}
```

## Instructions

1. **products_table**: Extract all unique products mentioned in the scraper output. For each product, list the stores that carry it and note whether it came from the "widget" or "links" extraction.

2. **stores_table**: Extract all unique stores/retailers mentioned. For each store, list which products they carry and count total mentions.

3. **sources_table**: Extract all sources cited in the scraper output, grouped by site/domain.

4. **analysis**: 
   - Calculate total counts from the raw data
   - Generate brand_mentions by identifying actual brand/store names (not generic terms)
   - Calculate share_of_voice as percentages based on brand mentions
   - Provide sentiment, authority, and depth analysis
   - Include 3-8 key findings as bullet points

5. Return ONLY the JSON object, no additional text

**IMPORTANT:**
- Base all analysis on the raw scraper output provided
- Do NOT use any pre-calculated metrics - analyze the raw data yourself
- Ensure all tables are comprehensive and accurate
- Make sure the JSON is valid and parseable

Analyze the raw scraper data and provide your structured analysis.
"""
    
    return prompt


def extract_domain_from_url(url):
    """Extract clean domain name from URL."""
    try:
        from urllib.parse import urlparse
        parsed = urlparse(url)
        domain = parsed.netloc
        # Remove www. prefix
        if domain.startswith('www.'):
            domain = domain[4:]
        return domain
    except:
        return url


def format_geo_data_for_analysis(products_data, sources_data, response_text, query):
    """
    Format scraped data into structured format for GEO analysis.
    
    Args:
        products_data: List of products with stores
        sources_data: List of source citations
        response_text: Full ChatGPT response
        query: Original search query
    
    Returns:
        dict: Structured data ready for analysis
    """
    # Structure products data
    formatted_products = []
    for product in products_data:
        formatted_products.append({
            'name': product.get('name', ''),
            'stores': product.get('stores', [])
        })
    
    # Structure sources data with domain extraction
    formatted_sources = []
    for source in sources_data:
        url = source.get('url', '')
        formatted_sources.append({
            'title': source.get('title', ''),
            'url': url,
            'domain': extract_domain_from_url(url)
        })
    
    return {
        'query': query,
        'response_text': response_text,
        'products': formatted_products,
        'sources': formatted_sources,
        'total_products': len(formatted_products),
        'total_sources': len(formatted_sources)
    }


# Example usage function
def generate_analysis_prompt_from_scraper(response_text, product_links, sources, query, metrics, raw_scraper_output=""):
    """
    Convenience function to generate GEO analysis prompt from scraper output.
    
    Usage:
        prompt = generate_analysis_prompt_from_scraper(
            response_text="Full ChatGPT response...",
            product_links=[
                {'name': 'Levi\'s 501', 'stores': [{'store': 'Amazon', 'url': 'https://...'}]},
                {'name': 'Wrangler Regular Fit', 'stores': []}
            ],
            sources=[
                {'title': 'Best Jeans Guide', 'url': 'https://...'},
                {'title': 'Denim Fit Guide', 'url': 'https://...'}
            ],
            query="best men's jeans under $50",
            metrics=metrics_dict,
            raw_scraper_output="Raw output from scraper print statements..."
        )
    """
    
    # Format the data
    geo_data = format_geo_data_for_analysis(
        products_data=product_links,
        sources_data=sources,
        response_text=response_text,
        query=query
    )
    
    # Generate the prompt
    prompt = create_structured_geo_prompt(
        search_query=geo_data['query'],
        full_response_text=geo_data['response_text'],
        product_links=geo_data['products'],
        sources=geo_data['sources'],
        metrics=metrics,
        raw_scraper_output=raw_scraper_output
    )
    
    return prompt


if __name__ == "__main__":
    # Example test
    test_prompt = generate_analysis_prompt_from_scraper(
        response_text="Here are some great jeans options under $50...",
        product_links=[
            {
                'name': "Levi's 505 Regular Fit",
                'stores': [
                    {'store': 'Amazon', 'url': 'https://amazon.com/levis-505'},
                    {'store': "Macy's", 'url': 'https://macys.com/levis-505'}
                ]
            }
        ],
        sources=[
            {
                'title': 'Best Jeans for Your Body Type',
                'url': 'https://example.com/jeans-guide'
            }
        ],
        query="best men's jeans under $50",
        metrics={
            'total_products': 1,
            'total_sources': 1,
            'total_stores': 2,
            'brand_mentions': {"Levi's": 1},
            'store_mentions': {'Amazon': 1, "Macy's": 1},
            'share_of_voice': {"Levi's": 100.0}
        }
    )
    
    print(test_prompt)
