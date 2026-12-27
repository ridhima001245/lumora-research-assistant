import re
from typing import Dict, List, Tuple, Optional
from pypdf import PdfReader
from pathlib import Path

SECTION_PATTERNS = {
    "abstract": re.compile(r"(?i)\babstract\b"),
    "introduction": re.compile(r"(?i)\b(1[\.\s]+)?introduction\b"),
    "methodology": re.compile(r"(?i)\b([2-5][\.\s]+)?(methodology|methods|proposed methodology|proposed system|system architecture|model architecture)\b"),
    "dataset": re.compile(r"(?i)\b([2-5][\.\s]+)?(dataset|data collection|experimental data|corpus)\b"),
    "results": re.compile(r"(?i)\b([3-6][\.\s]+)?(results|experiments|experimental results|evaluation|findings)\b"),
    "limitations": re.compile(r"(?i)\b(limitations|threats to validity|research constraints)\b"),
    "future_work": re.compile(r"(?i)\b(future work|future directions|future research|open problems)\b"),
    "references": re.compile(r"(?i)\b(references|bibliography)\b"),
}

def extract_text_from_pdf(pdf_path: Path) -> Tuple[str, Dict[str, str], Dict[str, any]]:
    """
    Extracts raw text, detects sections, and metadata from a PDF file.
    """
    reader = PdfReader(str(pdf_path))
    total_pages = len(reader.pages)
    
    extracted_text = []
    for page_idx, page in enumerate(reader.pages):
        page_text = page.extract_text() or ""
        extracted_text.append(page_text)
    
    full_text = "\n\n".join(extracted_text)
    
    # Metadata extraction
    metadata = {}
    if reader.metadata:
        metadata["title"] = reader.metadata.title or ""
        metadata["author"] = reader.metadata.author or ""
    
    # Fallback title if empty: try first non-empty lines
    lines = [l.strip() for l in full_text.splitlines() if l.strip()]
    if not metadata.get("title") and lines:
        metadata["title"] = lines[0][:200]
    
    sections = segment_sections(full_text)
    
    return full_text, sections, metadata

def segment_sections(text: str) -> Dict[str, str]:
    """
    Segments full paper text into canonical academic sections.
    """
    lines = text.splitlines()
    detected_sections: Dict[str, List[str]] = {key: [] for key in SECTION_PATTERNS}
    detected_sections["general"] = []
    
    current_section = "general"
    
    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue
        
        # Check if line matches a section header (usually short lines)
        matched_section = None
        if len(line_clean) < 60:
            for sec_name, pattern in SECTION_PATTERNS.items():
                if pattern.search(line_clean):
                    matched_section = sec_name
                    break
        
        if matched_section:
            current_section = matched_section
            detected_sections[current_section].append(line_clean)
        else:
            detected_sections[current_section].append(line_clean)
            
    # Combine lines
    result = {}
    for sec_name, sec_lines in detected_sections.items():
        if sec_lines:
            result[sec_name] = "\n".join(sec_lines)
            
    # If abstract was not detected by header, heuristic check first 500 words
    if "abstract" not in result or len(result["abstract"]) < 50:
        first_chunk = "\n".join(lines[:35])
        abs_match = re.search(r"(?i)abstract[:\s]*(.*?)(?=(introduction|1\.|keywords|$))", first_chunk, re.DOTALL)
        if abs_match:
            result["abstract"] = abs_match.group(1).strip()
            
    return result

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
    """
    Splits text into chunks by word boundaries with specified overlap.
    """
    words = text.split()
    if not words:
        return []
    
    chunks = []
    i = 0
    step = chunk_size - overlap
    if step <= 0:
        step = chunk_size // 2 or 1
        
    while i < len(words):
        chunk_words = words[i:i + chunk_size]
        chunks.append(" ".join(chunk_words))
        i += step
        
    return chunks
