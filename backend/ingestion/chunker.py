import tiktoken
from typing import List, Dict, Any


class TextChunker:
    """Chunk text into semantic pieces using tiktoken"""
    
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50, model: str = "gpt-3.5-turbo"):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.encoding = tiktoken.encoding_for_model(model)
    
    def chunk_text(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Split text into chunks with overlap
        Returns list of chunks with metadata
        """
        if not text or not text.strip():
            return []
        
        # Encode the entire text
        tokens = self.encoding.encode(text)
        
        chunks = []
        start = 0
        chunk_index = 0
        
        while start < len(tokens):
            # Get chunk tokens
            end = min(start + self.chunk_size, len(tokens))
            chunk_tokens = tokens[start:end]
            
            # Decode back to text
            chunk_text = self.encoding.decode(chunk_tokens)
            
            chunk_data = {
                "index": chunk_index,
                "content": chunk_text,
                "token_count": len(chunk_tokens),
                "start_token": start,
                "end_token": end,
            }
            
            if metadata:
                chunk_data["metadata"] = metadata
            
            chunks.append(chunk_data)
            
            # Move start position with overlap
            start += self.chunk_size - self.chunk_overlap
            chunk_index += 1
        
        return chunks
    
    def chunk_multimodal_content(self, content: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Chunk multimodal content (text, images, tables) intelligently
        """
        chunks = []
        chunk_index = 0
        
        # Process text content
        for text_item in content.get("text_content", []):
            text_chunks = self.chunk_text(
                text_item["content"],
                metadata={
                    "page": text_item["page"],
                    "type": "text"
                }
            )
            for chunk in text_chunks:
                chunk["index"] = chunk_index
                chunks.append(chunk)
                chunk_index += 1
        
        # Add images as separate chunks with context
        for image_item in content.get("images", []):
            chunks.append({
                "index": chunk_index,
                "content": f"[Image on page {image_item['page']}]",
                "type": "image",
                "image_data": image_item.get("image_data"),
                "metadata": {
                    "page": image_item["page"],
                    "type": "image",
                    "format": image_item.get("format")
                }
            })
            chunk_index += 1
        
        # Add tables as separate chunks
        for table_item in content.get("tables", []):
            table_text = "\n".join([row["content"] for row in table_item.get("rows", [])])
            chunks.append({
                "index": chunk_index,
                "content": f"[Table on page {table_item['page']}]\n{table_text}",
                "type": "table",
                "metadata": {
                    "page": table_item["page"],
                    "type": "table"
                }
            })
            chunk_index += 1
        
        return chunks
