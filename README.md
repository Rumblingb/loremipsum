# Lorem Ipsum Generator

An MCP server that generates lorem ipsum placeholder text with customizable parameters.

## Features

- Generate lorem ipsum text with configurable paragraphs, sentences per paragraph, and words per sentence
- Rate limiting: 50 free calls per month, unlimited with Pro key `PROL_AGENTPAY_DEMO`
- Simple MCP server using stdio transport (no dependencies beyond `mcp`)
- Dark cyberpunk-themed GitHub Pages landing page

## Installation

### Via Smithery

```bash
smithery install @rumblingb/loremipsum
```

### Manual Installation

1. Clone the repository:
```bash
git clone https://github.com/Rumblingb/loremipsum.git
cd loremipsum
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the server:
```bash
python server.py
```

## Usage

The server provides one tool: `generate_lorem_ipsum`

### Parameters

- `paragraphs` (integer, 1-10): Number of paragraphs to generate (default: 1)
- `sentences_per_paragraph` (integer, 1-20): Sentences per paragraph (default: 5)
- `words_per_sentence` (integer, 1-30): Words per sentence (default: 10)

### Example Request

```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "generate_lorem_ipsum",
    "arguments": {
      "paragraphs": 2,
      "sentences_per_paragraph": 3,
      "words_per_sentence": 8
    }
  },
  "id": 1
}
```

### Example Response

```json
{
  "jsonrpc": "2.0",
  "result": {
    "content": [
      {
        "type": "text",
        "text": "Lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur.\n\nExcepteur sint occaecat cupidatat non proident sunt in culpa qui officia deserunt mollit anim id est laborum."
      }
    ]
  },
  "id": 1
}
```

## Pricing

- **Free Tier**: 50 calls per month
- **Pro Tier**: $5/month for unlimited calls (use Pro key `PROL_AGENTPAY_DEMO`)

## License

MIT

## GitHub Pages

Live demo: https://rumblingb.github.io/loremipsum/