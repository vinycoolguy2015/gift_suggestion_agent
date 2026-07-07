# Gift Idea Agent

A multi-agent gift recommendation system for kids powered by **CrewAI** and **AWS Bedrock Nova Pro**. It searches across major Indian e-commerce sites and returns curated, high-rated product recommendations with direct links.

## How It Works

```
User Input (age, gender, budget, interests)
    → Gift Researcher Agent (searches 7 e-commerce sites via Google)
    → Gift Curator Agent (filters, ranks, formats recommendations)
    → Final Output (top-rated gifts with links + prices)
```

### Agents

| Agent | Role |
|-------|------|
| **Gift Researcher** | Searches Amazon, Flipkart, FirstCry, Myntra, Hamleys, ToysRUs, and Crossword using Serper API (Google site-search) |
| **Gift Curator** | Deduplicates, filters by budget, ranks by relevance, and formats a readable recommendation list |

### Key Features

- Searches **7 e-commerce sites** simultaneously
- Returns **direct product page links** (not category pages)
- Filters to only show products **rated 4+ stars**
- Uses **AWS Bedrock Nova Pro** as the LLM (no OpenAI dependency)
- **Streamlit UI** for easy interaction

## Setup

### Prerequisites

- Python 3.10+
- AWS CLI configured with a profile that has Bedrock access (Nova Pro enabled)
- Serper API key (free at [serper.dev](https://serper.dev) — 2500 searches free)

### Installation

```bash
# Create a virtual environment
python -m venv venv
source venv/bin/activate

# Install the package
pip install -e .

# Copy and fill in your API keys
cp .env.example .env
```

### Environment Variables (.env)

```
SERPER_API_KEY=your_serper_api_key
AWS_PROFILE=default
AWS_DEFAULT_REGION=us-east-1
```

## Running

### Streamlit UI (Recommended)

```bash
streamlit run app.py
```

This opens a browser with input fields for age, gender, budget, and interests.

### Command Line

```bash
python -m gift_idea_agent.main
```

## Project Structure

```
gift_idea_agent/
├── app.py                          # Streamlit UI (entry point)
├── pyproject.toml                  # Dependencies and build config
├── .env.example                    # Environment variable template
├── README.md
├── knowledge/                      # For future knowledge base
└── src/
    └── gift_idea_agent/
        ├── __init__.py
        ├── main.py                 # CLI entry point
        ├── crew.py                 # CrewAI crew definition
        ├── config/
        │   ├── agents.yaml         # Agent roles and backstories
        │   └── tasks.yaml          # Task descriptions and expected output
        └── tools/
            ├── __init__.py
            └── search_tool.py      # Serper-based site search with rating filter
```

## Sites Searched

| Site | Product URL Pattern |
|------|-------------------|
| amazon.in | `/dp/ASIN` |
| flipkart.com | `/p/item-id` |
| firstcry.com | `/product-detail/id.html` |
| myntra.com | `/buy/id` |
| hamleys.in | `/product/` |
| toysrus.co.in | `/product/` |
| crossword.in | `/product/` |

## Example

**Input:**
- Age: 5 years
- Gender: Boy
- Budget: ₹1000
- Interests: dinosaurs, STEM

**Output:** A curated list of 8-10 products with name, price, rating, site, direct link, and why it's a good fit — all rated 4+ stars.
