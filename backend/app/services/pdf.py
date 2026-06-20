from __future__ import annotations

def _pdf_escape(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace("(", "\\(")
        .replace(")", "\\)")
        .replace("é", "e")
        .replace("è", "e")
        .replace("à", "a")
        .replace("ù", "u")
        .replace("ç", "c")
        .replace("ê", "e")
        .replace("ë", "e")
        .replace("ï", "i")
        .replace("î", "i")
        .replace("ô", "o")
        .replace("â", "a")
        .replace("É", "E")
    )

def build_report_pdf(report: str) -> bytes:
    """Create a structured PDF with Helvetica and Helvetica-Bold, custom layouts and disclaimer footer."""
    # Pre-process lines
    raw_lines = report.splitlines()
    processed_lines: list[tuple[str, str]] = []  # List of (style, text) where style is 'h1', 'h2', 'body', 'disclaimer', 'bullet'
    
    for raw in raw_lines:
        line = raw.strip()
        if not line:
            processed_lines.append(("empty", ""))
            continue
            
        # Parse styles
        if line.startswith("# "):
            processed_lines.append(("h1", line[2:]))
        elif line.startswith("## ") or line.startswith("### "):
            text = line.lstrip("#").strip()
            processed_lines.append(("h2", text))
        elif line.startswith("* ") or line.startswith("- "):
            text = line[2:]
            processed_lines.append(("bullet", text))
        elif line.startswith(">"):
            text = line.lstrip(">").strip().replace("[!CAUTION]", "").replace("[!IMPORTANT]", "").strip()
            processed_lines.append(("quote", text))
        else:
            processed_lines.append(("body", line))
            
    # Page height calculation. Margins: Top=800, Bottom=80. Spacing is 14pt.
    # Standard page can fit ~48 lines of text.
    pages_data: list[list[tuple[str, str]]] = []
    current_page: list[tuple[str, str]] = []
    
    for style, text in processed_lines:
        # Simple word wrap at 85 chars
        limit = 85 if style != "bullet" else 80
        if len(text) > limit:
            words = text.split(" ")
            current_line = []
            for word in words:
                test_line = " ".join(current_line + [word])
                if len(test_line) > limit:
                    current_page.append((style, " ".join(current_line)))
                    current_line = [word]
                else:
                    current_line.append(word)
            if current_line:
                current_page.append((style, " ".join(current_line)))
        else:
            current_page.append((style, text))
            
        if len(current_page) >= 42:
            pages_data.append(current_page)
            current_page = []
            
    if current_page or not pages_data:
        pages_data.append(current_page)

    # Base PDF Objects
    objects: list[bytes] = [
        b"<< /Type /Catalog /Pages 2 0 R >>", # obj 1: Catalog
        b"",                                   # obj 2: Pages list (placeholder)
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>", # obj 3: Helvetica regular
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>", # obj 4: Helvetica Bold
    ]
    
    page_refs = []
    
    for page_idx, page_lines in enumerate(pages_data, start=1):
        content_object_number = len(objects) + 2
        page_object_number = len(objects) + 1
        page_refs.append(f"{page_object_number} 0 R")
        
        # Define Page object referencing resources (F1 = Fregular, F2 = Fbold)
        objects.append(
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
                f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {content_object_number} 0 R >>"
            ).encode("latin-1")
        )
        
        # Build stream commands
        commands = []
        
        # 1. Draw header background/decoration
        # Set stroke color (Teal blue: 14 165 233 -> 0.05 0.64 0.91)
        commands.append("0.05 0.64 0.91 RG")
        commands.append("2 w")
        commands.append("50 790 m 545 790 l S") # Top blue bar
        
        # Draw small medical cross at top right (x=520, y=805, w=15, h=15)
        commands.append("0.85 0.1 0.1 RG") # Red cross
        commands.append("3 w")
        commands.append("520 812.5 m 535 812.5 l S") # horiz
        commands.append("527.5 805 m 527.5 820 l S") # vert
        
        # Draw header text
        commands.append("BT")
        commands.append("/F2 8 Tf")
        commands.append("0.3 0.4 0.5 rg") # Dark gray text
        commands.append("50 808 Td")
        commands.append("(PLATEFORME MEDICALE MULTI-AGENTS IA - RAPPORT ACADEMIQUE) Tj")
        commands.append("ET")
        
        # Write content lines
        commands.append("BT")
        commands.append("50 765 Td")
        commands.append("14 TL")
        commands.append("0.1 0.15 0.2 rg") # Body text dark color
        
        for style, text in page_lines:
            escaped = _pdf_escape(text)
            
            if style == "empty":
                commands.append("T*")
            elif style == "h1":
                commands.append("T*")
                commands.append("/F2 14 Tf")
                commands.append("0.05 0.3 0.5 rg") # Dark teal for title
                commands.append(f"({escaped}) Tj")
                commands.append("T*")
                commands.append("/F1 10 Tf")
                commands.append("0.1 0.15 0.2 rg") # Restore body color
            elif style == "h2":
                commands.append("T*")
                commands.append("/F2 11 Tf")
                commands.append("0.05 0.4 0.6 rg") # Medium teal for subheads
                commands.append(f"({escaped}) Tj")
                commands.append("T*")
                commands.append("/F1 10 Tf")
                commands.append("0.1 0.15 0.2 rg")
            elif style == "bullet":
                commands.append("/F2 10 Tf")
                commands.append("(- ) Tj")
                commands.append("/F1 10 Tf")
                commands.append(f"({escaped}) Tj")
                commands.append("T*")
            elif style == "quote":
                commands.append("/F2 9.5 Tf")
                commands.append("0.4 0.4 0.4 rg") # Gray italic-like quote
                commands.append(f"(> {escaped}) Tj")
                commands.append("T*")
                commands.append("/F1 10 Tf")
                commands.append("0.1 0.15 0.2 rg")
            else:
                commands.append(f"({escaped}) Tj")
                commands.append("T*")
                
        commands.append("ET")
        
        # 2. Draw footer decoration and legal disclaimer
        commands.append("0.7 0.7 0.7 RG")
        commands.append("0.5 w")
        commands.append("50 65 m 545 65 l S") # Bottom rule
        
        # Footer text
        commands.append("BT")
        commands.append("/F2 9 Tf")
        commands.append("0.7 0.1 0.1 rg") # Red alert text
        commands.append("50 50 Td")
        commands.append("(Ce systeme ne remplace pas une consultation medicale. Projet Academique.) Tj")
        
        # Page numbering
        commands.append("ET")
        commands.append("BT")
        commands.append("/F1 8 Tf")
        commands.append("0.5 0.5 0.5 rg")
        commands.append("500 50 Td")
        commands.append(f"(Page {page_idx} / {len(pages_data)}) Tj")
        commands.append("ET")
        
        stream_content = "\n".join(commands)
        stream_bytes = stream_content.encode("latin-1", errors="replace")
        
        objects.append(
            b"<< /Length " + str(len(stream_bytes)).encode("ascii") + b" >>\nstream\n"
            + stream_bytes
            + b"\nendstream"
        )

    # Re-write pages index
    objects[1] = f"<< /Type /Pages /Kids [{' '.join(page_refs)}] /Count {len(page_refs)} >>".encode("latin-1")

    # Generate offsets
    output = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(output))
        output.extend(f"{index} 0 obj\n".encode("ascii"))
        output.extend(obj)
        output.extend(b"\nendobj\n")

    xref_offset = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    output.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
        
    output.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF"
        ).encode("ascii")
    )
    
    return bytes(output)
