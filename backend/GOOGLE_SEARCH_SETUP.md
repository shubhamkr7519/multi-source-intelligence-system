# Google Custom Search API Setup Guide

This guide will help you set up Google Custom Search API for enhanced web search functionality in your RAG system.

## Prerequisites

1. Google Cloud Platform account
2. Billing enabled on your GCP project (Google Custom Search API has usage limits)

## Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Note down your project ID

## Step 2: Enable Google Custom Search API

1. In the Google Cloud Console, go to "APIs & Services" > "Library"
2. Search for "Custom Search API"
3. Click on it and press "Enable"

## Step 3: Create API Credentials

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "API Key"
3. Copy the API key (you'll need this for `GOOGLE_SEARCH_API_KEY`)
4. (Optional) Restrict the API key to only work with Custom Search API for security

## Step 4: Create a Custom Search Engine

1. Go to [Google Custom Search Engine](https://cse.google.com/cse/)
2. Click "Add" to create a new search engine
3. In "Sites to search", you can:
   - Enter specific financial websites (recommended for better results)
   - Or enter "*" to search the entire web
4. Give your search engine a name (e.g., "Financial Intelligence Search")
5. Click "Create"
6. Go to "Setup" > "Basics" and copy the "Search engine ID" (you'll need this for `GOOGLE_SEARCH_ENGINE_ID`)

## Step 5: Configure Environment Variables

Add these to your `.env` file:

```bash
# Google Custom Search API
GOOGLE_SEARCH_API_KEY=your_actual_api_key_here
GOOGLE_SEARCH_ENGINE_ID=your_actual_search_engine_id_here
```

## Step 6: Recommended Financial Sites for Custom Search

For better financial search results, consider adding these sites to your custom search engine:

### Indian Financial Sites:
- `rbi.org.in` - Reserve Bank of India
- `sebi.gov.in` - Securities and Exchange Board of India
- `nseindia.com` - National Stock Exchange
- `bseindia.com` - Bombay Stock Exchange
- `moneycontrol.com` - Financial news and data
- `economictimes.indiatimes.com` - Economic Times
- `livemint.com` - LiveMint financial news
- `business-standard.com` - Business Standard
- `financialexpress.com` - Financial Express

### International Financial Sites:
- `reuters.com` - Reuters financial news
- `bloomberg.com` - Bloomberg
- `wsj.com` - Wall Street Journal
- `ft.com` - Financial Times
- `cnbc.com` - CNBC

## Step 7: Test the Setup

You can test your setup by making a simple API call:

```bash
curl "https://www.googleapis.com/customsearch/v1?key=YOUR_API_KEY&cx=YOUR_SEARCH_ENGINE_ID&q=UPI+payments"
```

## Usage Limits and Costs

- **Free Tier**: 100 searches per day
- **Paid Tier**: $5 per 1,000 queries (after free tier)
- **Rate Limits**: 10 queries per second

## Security Best Practices

1. **Restrict API Key**: Limit your API key to only work with Custom Search API
2. **Environment Variables**: Never commit API keys to version control
3. **Monitor Usage**: Set up billing alerts in Google Cloud Console
4. **Rate Limiting**: Implement rate limiting in your application

## Troubleshooting

### Common Issues:

1. **"API key not valid"**: Check if the API key is correct and the Custom Search API is enabled
2. **"Search engine not found"**: Verify the Search Engine ID is correct
3. **"Quota exceeded"**: You've hit the daily limit; wait for reset or upgrade to paid tier
4. **"No results found"**: Check if your custom search engine is configured to search the right sites

### Debug Mode:

Set `DEBUG=true` in your environment to see detailed logs of search requests and responses.

## Advanced Configuration

### Search Parameters:

You can customize search behavior by modifying the `_google_search` method in `google_search_service.py`:

```python
params = {
    'key': self.api_key,
    'cx': self.search_engine_id,
    'q': query,
    'num': min(num_results, 10),
    'safe': 'medium',  # Safe search level
    'lr': 'lang_en',   # Language restriction
    'sort': 'date',    # Sort by date
    'dateRestrict': 'd7'  # Last 7 days
}
```

### Financial Domain Prioritization:

The service automatically prioritizes financial domains. You can modify the `financial_domains` list in the `GoogleSearchService` class to add or remove preferred domains.

## Monitoring and Analytics

1. **Google Cloud Console**: Monitor API usage and costs
2. **Custom Search Analytics**: View search performance in the Custom Search Engine dashboard
3. **Application Logs**: Check your application logs for search performance metrics

## Support

- [Google Custom Search API Documentation](https://developers.google.com/custom-search/v1/introduction)
- [Google Cloud Console](https://console.cloud.google.com/)
- [Custom Search Engine Setup](https://cse.google.com/cse/)
