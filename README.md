# Receipt Processor

A Python script that uses Ollama's multimodal capabilities to extract invoice data from receipt images.

## Prerequisites

1. **Ollama** must be installed and running
2. Pull the model (currently set to **mistral-small3.2:24b-instruct-2506-q8_0**):
   ```bash
   ollama pull mistral-small3.2:24b-instruct-2506-q8_0
   ```

3. Install the Ollama Python library:
   ```bash
   pip install ollama
   ```

## Configuration

You can change the AI model by editing the `MODEL` variable at the top of `process_files.py`:

```python
# Configuration
MODEL = 'mistral-small3.2:24b-instruct-2506-q8_0'
```

Change this to any multimodal model available in your Ollama instance (e.g., `gemma3`, `llava`, etc.)

You can also configure the input folder:

```python
INPUT_FOLDER = 'input_images'
```

## Usage

### Default Mode (Automatic)

1. Place your receipt images in the `input_images` folder
2. Run the script:

```bash
python process_files.py
```

The script will automatically find and process all image files in the folder.

**Supported image formats:** JPG, JPEG, PNG, GIF, BMP, WEBP, TIFF

### Override Mode (Command Line)

You can provide specific image paths as command line arguments to override the default folder scanning:

```bash
python process_files.py /path/to/receipt1.jpg /path/to/receipt2.png
```

## How It Works

1. **Separate Conversations**: Each receipt image is processed in its own conversation
2. **Single Comprehensive Question**: Each receipt is analyzed with one question that asks for all required information in a structured format:
   - Item title/description
   - Purchase date
   - Quantity
   - Unit cost
3. **Structured Output Parsing**: The AI response is parsed to extract the four key fields
4. **JSON Output**: All extracted data is saved to `output_data.json`

## Output Format

The script generates `output_data.json` with the following structure:

```json
{
  "receipts": [
    {
      "receipt_number": 1,
      "image_path": "/path/to/receipt1.jpg",
      "item_title": "Office supplies - pens and notebooks",
      "purchase_date": "10/15/2025",
      "quantity": "2",
      "unit_cost": "$22.99",
      "raw_response": "ITEM_TITLE: Office supplies - pens and notebooks\nPURCHASE_DATE: 10/15/2025\nQUANTITY: 2\nUNIT_COST: $22.99"
    },
    {
      "receipt_number": 2,
      "image_path": "/path/to/receipt2.png",
      "item_title": "Restaurant meal",
      "purchase_date": "10/20/2025",
      "quantity": "1",
      "unit_cost": "$120.00",
      "raw_response": "ITEM_TITLE: Restaurant meal\nPURCHASE_DATE: 10/20/2025\nQUANTITY: 1\nUNIT_COST: $120.00"
    }
  ],
  "total_receipts": 2
}
```

## Notes

- Each image should contain a single receipt
- Supported image formats: JPG, JPEG, PNG, GIF, BMP, WEBP, TIFF
- The script will display progress and extracted information in real-time
- If an error occurs processing a receipt, it will be noted in the output JSON
- Images are processed in alphabetical order by filename
