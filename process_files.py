#!/usr/bin/env python3
"""
Process receipt images using Ollama to extract invoice data.
Each receipt is processed with a single comprehensive question
to extract item title, purchase date, quantity, and unit cost.
"""

import json
from pathlib import Path
from ollama import chat
from typing import List, Dict, Any
import sys
import re

# Configuration
MODEL = 'mistral-small3.2:24b-instruct-2506-q8_0'
INPUT_FOLDER = 'input_images'
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff', '.tif'}


def parse_receipt_response(response_text: str) -> Dict[str, str]:
    """
    Parse the structured response from the AI to extract receipt data.

    Args:
        response_text: The AI's response containing structured receipt data

    Returns:
        Dictionary containing parsed fields
    """
    data = {
        'item_title': None,
        'purchase_date': None,
        'quantity': None,
        'unit_cost': None
    }

    # Parse using regex to extract fields
    item_match = re.search(r'ITEM_TITLE:\s*(.+?)(?:\n|$)', response_text, re.IGNORECASE)
    date_match = re.search(r'PURCHASE_DATE:\s*(.+?)(?:\n|$)', response_text, re.IGNORECASE)
    qty_match = re.search(r'QUANTITY:\s*(.+?)(?:\n|$)', response_text, re.IGNORECASE)
    cost_match = re.search(r'UNIT_COST:\s*(.+?)(?:\n|$)', response_text, re.IGNORECASE)

    if item_match:
        data['item_title'] = item_match.group(1).strip()
    if date_match:
        data['purchase_date'] = date_match.group(1).strip()
    if qty_match:
        data['quantity'] = qty_match.group(1).strip()
    if cost_match:
        data['unit_cost'] = cost_match.group(1).strip()

    return data


def process_receipt_image(image_path: str, receipt_number: int) -> Dict[str, Any]:
    """
    Process a single receipt image with one comprehensive question.

    Args:
        image_path: Path to the receipt image
        receipt_number: Sequential number for this receipt

    Returns:
        Dictionary containing extracted receipt data
    """
    print(f"\n{'='*60}")
    print(f"Processing receipt #{receipt_number}: {image_path}")
    print(f"{'='*60}")

    # Single comprehensive question with structured output format
    prompt = """This is a receipt for an item or items purchased by a subcontractor who is now compiling their purchases to create an invoice. Provide the item/purchase title, date, qty, and amount, in the following format:
ITEM_TITLE: Widget ab12AB
PURCHASE_DATE: mm/dd/yyyy
QUANTITY: 1
UNIT_COST: $9.99"""

    messages = [
        {
            'role': 'user',
            'content': prompt,
            'images': [image_path],
        }
    ]

    # Get response from AI
    response = chat(model=MODEL, messages=messages)
    response_text = response.message.content.strip()

    print(f"AI Response:\n{response_text}\n")

    # Parse the structured response
    parsed_data = parse_receipt_response(response_text)

    print(f"Parsed Data:")
    print(f"  Item Title: {parsed_data['item_title']}")
    print(f"  Purchase Date: {parsed_data['purchase_date']}")
    print(f"  Quantity: {parsed_data['quantity']}")
    print(f"  Unit Cost: {parsed_data['unit_cost']}")

    # Structure the extracted data
    receipt_data = {
        'receipt_number': receipt_number,
        'image_path': image_path,
        'item_title': parsed_data['item_title'],
        'purchase_date': parsed_data['purchase_date'],
        'quantity': parsed_data['quantity'],
        'unit_cost': parsed_data['unit_cost'],
        'raw_response': response_text
    }

    return receipt_data


def main():
    """Main function to process receipt images and generate JSON output."""

    print("Receipt Processing Script")
    print("=" * 60)
    print(f"Using model: {MODEL}")
    print("=" * 60)

    # Get image paths
    image_paths = []

    if len(sys.argv) > 1:
        # Images provided as command line arguments (override default behavior)
        image_paths = sys.argv[1:]
        print(f"Processing {len(image_paths)} image(s) from command line arguments")
    else:
        # Default: scan input_images folder
        input_dir = Path(INPUT_FOLDER)

        if not input_dir.exists():
            print(f"Error: Input folder '{INPUT_FOLDER}' does not exist.")
            print(f"Please create the folder and add receipt images to it.")
            return

        # Find all image files in the input folder
        for file_path in sorted(input_dir.iterdir()):
            if file_path.is_file() and file_path.suffix.lower() in IMAGE_EXTENSIONS:
                image_paths.append(str(file_path))

        print(f"Found {len(image_paths)} image(s) in '{INPUT_FOLDER}' folder")

        if image_paths:
            print("Images to process:")
            for img_path in image_paths:
                print(f"  - {img_path}")

    if not image_paths:
        print(f"\nNo images to process.")
        print(f"Add images to the '{INPUT_FOLDER}' folder or provide paths as command line arguments.")
        return

    # Process each receipt image
    receipts_data = []

    for idx, image_path in enumerate(image_paths, start=1):
        try:
            receipt_data = process_receipt_image(image_path, idx)
            receipts_data.append(receipt_data)
        except Exception as e:
            print(f"Error processing {image_path}: {e}")
            # Add error entry
            receipts_data.append({
                'receipt_number': idx,
                'image_path': image_path,
                'error': str(e)
            })

    # Save to JSON file
    output_file = 'output_data.json'
    output_data = {
        'receipts': receipts_data,
        'total_receipts': len(receipts_data)
    }

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)

    print(f"\n{'='*60}")
    print(f"Processing complete!")
    print(f"Output saved to: {output_file}")
    print(f"Total receipts processed: {len(receipts_data)}")
    print(f"{'='*60}")


if __name__ == '__main__':
    main()
