import fitz
from PIL import Image
import io
from typing import List, Dict, Any
import base64


class PDFProcessor:
    """Extract text, tables, and images from PDF files"""
    
    def __init__(self):
        self.supported_formats = ['.pdf']
    
    async def process_pdf(self, file_path: str) -> Dict[str, Any]:
        """
        Process PDF and extract all content including text, tables, and images
        Returns structured data with multimodal content
        """
        doc = fitz.open(file_path)
        
        result = {
            "text_content": [],
            "images": [],
            "tables": [],
            "metadata": {
                "num_pages": len(doc),
                "has_images": False,
                "has_tables": False,
            }
        }
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            
            # Extract text
            text = page.get_text()
            if text.strip():
                result["text_content"].append({
                    "page": page_num + 1,
                    "content": text,
                    "type": "text"
                })
            
            # Extract images
            image_list = page.get_images()
            if image_list:
                result["metadata"]["has_images"] = True
                for img_index, img in enumerate(image_list):
                    try:
                        xref = img[0]
                        base_image = doc.extract_image(xref)
                        image_bytes = base_image["image"]
                        
                        # Store image info
                        result["images"].append({
                            "page": page_num + 1,
                            "index": img_index,
                            "image_data": base64.b64encode(image_bytes).decode('utf-8'),
                            "format": base_image["ext"],
                            "type": "image"
                        })
                    except Exception as e:
                        print(f"Error extracting image on page {page_num + 1}: {e}")
            
            # Extract tables (simple heuristic: look for tab-separated or grid-like content)
            tables = self._extract_tables(page)
            if tables:
                result["metadata"]["has_tables"] = True
                result["tables"].extend(tables)
        
        doc.close()
        return result
    
    def _extract_tables(self, page) -> List[Dict[str, Any]]:
        """
        Simple table extraction using text blocks
        More sophisticated table extraction would use libraries like pdfplumber
        """
        tables = []
        blocks = page.get_text("dict")["blocks"]
        
        # Simple heuristic: if multiple lines have similar x-coordinates, it might be a table
        potential_table_lines = []
        for block in blocks:
            if "lines" in block:
                for line in block["lines"]:
                    spans = line.get("spans", [])
                    if len(spans) > 1:
                        potential_table_lines.append({
                            "page": page.number + 1,
                            "content": " | ".join([span["text"] for span in spans]),
                            "type": "table_row"
                        })
        
        if len(potential_table_lines) > 2:
            tables.append({
                "page": page.number + 1,
                "rows": potential_table_lines,
                "type": "table"
            })
        
        return tables
    
    def extract_text_only(self, file_path: str) -> str:
        """Simple text extraction for quick processing"""
        doc = fitz.open(file_path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return text
