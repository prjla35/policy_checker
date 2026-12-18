# AI Scraping Policy Checker

An experimental Python tool that uses AI to identify a website's Terms and Conditions page and analyze whether its policies mention restrictions on web scraping and automated data extraction.

## How It Works

1. Fetches the target website's HTML.
2. Extracts links from the webpage.
3. Groups extracted links into batches.
4. Uses AI to identify potential Terms and Conditions URLs.
5. Fetches the identified policy page.
6. Uses AI to analyze the policy and classify its scraping-related restrictions.

## Requirements

- Python 3.9+
- TypeSafe API key

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
cd YOUR_REPOSITORY
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
TYPESAFE_API_KEY=your_api_key_here
```

## Usage

Run the script:

```bash
python main.py
```

## Limitations

- AI-generated classifications may be inaccurate.
- Some websites may block automated requests.
- The tool does not guarantee that scraping is legally permitted.
- Always review the website's actual policies before collecting data.

## Disclaimer

This project is intended for educational and experimental purposes. The results should not be treated as legal advice or definitive permission to scrape a website.
