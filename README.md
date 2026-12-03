# Generate Descriptions

A Python tool for generating product descriptions from Excel spreadsheets using an AI API.

## Features

- Reads product data from an Excel file.
- Generates product descriptions using an AI model.
- Saves the results to a new Excel file.
- Loads the API key from environment variables instead of hardcoding secrets.

## Technologies

- Python
- Pandas
- Requests
- python-dotenv
- Excel (`.xlsx`)

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/lirikaqq/generate_descriptions.git
cd generate_descriptions
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the API key

Create a `.env` file in the project directory:

```dotenv
API_KEY=your_actual_api_key
```

Replace the placeholder with your own API key. Never commit your `.env` file to Git.

The API provider may require a paid account or have usage limits.

### 5. Prepare the input file

Place `goods.xlsx` in the project directory and ensure it contains the product data expected by the script.

### 6. Run the program

```bash
python generate_descriptions.py
```

The generated descriptions are saved to `goods_with_descriptions.xlsx`.

## Security

- API credentials are loaded from environment variables.
- The `.env` file is excluded from Git using `.gitignore`.
- Never publish API keys, passwords, or other credentials.

## License

See the [LICENSE](LICENSE) file.
