import re

def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> list[str]:
    """
    Splits text into chunks, attempting to break at paragraphs and maintain overlap.
    """
    if not text:
        return []

    # Split by double newlines (paragraphs)
    paragraphs = re.split(r'\n\s*\n', text)
    
    chunks = []
    current_chunk = ""
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
            
        # If adding this paragraph exceeds chunk size, save current and start new
        if len(current_chunk) + len(para) > chunk_size:
            if current_chunk:
                chunks.append(current_chunk)
                # Maintain overlap by taking the last 'overlap' characters
                current_chunk = current_chunk[-overlap:] + "\n\n" + para
            else:
                # Single paragraph is larger than chunk_size, split it by sentences
                sentences = re.split(r'(?<=[.!?])\s+', para)
                for sentence in sentences:
                    if len(current_chunk) + len(sentence) > chunk_size:
                        if current_chunk:
                            chunks.append(current_chunk)
                            current_chunk = current_chunk[-overlap:] + " " + sentence
                        else:
                            # Sentence itself is huge, just hard cut (rare)
                            chunks.append(sentence[:chunk_size])
                            current_chunk = sentence[chunk_size-overlap:]
                    else:
                        current_chunk += " " + sentence if current_chunk else sentence
        else:
            current_chunk += ("\n\n" + para) if current_chunk else para
            
    if current_chunk:
        chunks.append(current_chunk)
        
    return [c.strip() for c in chunks if c.strip()]
