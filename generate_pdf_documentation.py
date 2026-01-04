"""
Generate PDF Documentation for HR Analytics

This script converts the markdown documentation to PDF format.
"""

import sys
import os
from pathlib import Path

def generate_pdf_from_markdown():
    """Generate PDF from markdown documentation."""
    
    markdown_file = 'HR_ANALYTICS_COMPLETE_DOCUMENTATION.md'
    pdf_file = 'HR_Analytics_Complete_Documentation.pdf'
    
    print("="*60)
    print("HR Analytics PDF Documentation Generator")
    print("="*60)
    
    if not os.path.exists(markdown_file):
        print(f"Error: {markdown_file} not found!")
        return False
    
    print(f"\nReading markdown file: {markdown_file}")
    
    # Try different PDF generation methods
    try:
        # Method 1: Using weasyprint (best for markdown)
        try:
            import weasyprint
            from markdown import markdown
            
            print("Using WeasyPrint for PDF generation...")
            
            with open(markdown_file, 'r', encoding='utf-8') as f:
                md_content = f.read()
            
            # Convert markdown to HTML
            html_content = markdown(md_content, extensions=['extra', 'codehilite', 'tables'])
            
            # Add CSS styling
            html_with_style = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <style>
                    @page {{
                        size: A4;
                        margin: 2cm;
                    }}
                    body {{
                        font-family: 'Helvetica', 'Arial', sans-serif;
                        font-size: 11pt;
                        line-height: 1.6;
                        color: #333;
                    }}
                    h1 {{
                        color: #1f77b4;
                        font-size: 24pt;
                        margin-top: 30pt;
                        margin-bottom: 15pt;
                        border-bottom: 2px solid #1f77b4;
                        padding-bottom: 10pt;
                    }}
                    h2 {{
                        color: #2c3e50;
                        font-size: 18pt;
                        margin-top: 25pt;
                        margin-bottom: 12pt;
                        border-bottom: 1px solid #ddd;
                        padding-bottom: 8pt;
                    }}
                    h3 {{
                        color: #34495e;
                        font-size: 14pt;
                        margin-top: 20pt;
                        margin-bottom: 10pt;
                    }}
                    h4 {{
                        color: #555;
                        font-size: 12pt;
                        margin-top: 15pt;
                        margin-bottom: 8pt;
                    }}
                    p {{
                        margin-bottom: 10pt;
                        text-align: justify;
                    }}
                    ul, ol {{
                        margin-bottom: 10pt;
                        padding-left: 25pt;
                    }}
                    li {{
                        margin-bottom: 5pt;
                    }}
                    code {{
                        background-color: #f4f4f4;
                        padding: 2pt 4pt;
                        border-radius: 3pt;
                        font-family: 'Courier New', monospace;
                        font-size: 10pt;
                    }}
                    pre {{
                        background-color: #f4f4f4;
                        padding: 10pt;
                        border-radius: 5pt;
                        overflow-x: auto;
                        border-left: 4px solid #1f77b4;
                    }}
                    table {{
                        width: 100%;
                        border-collapse: collapse;
                        margin: 15pt 0;
                    }}
                    th, td {{
                        border: 1px solid #ddd;
                        padding: 8pt;
                        text-align: left;
                    }}
                    th {{
                        background-color: #1f77b4;
                        color: white;
                        font-weight: bold;
                    }}
                    tr:nth-child(even) {{
                        background-color: #f9f9f9;
                    }}
                    blockquote {{
                        border-left: 4px solid #1f77b4;
                        margin: 15pt 0;
                        padding-left: 15pt;
                        color: #666;
                        font-style: italic;
                    }}
                    .page-break {{
                        page-break-before: always;
                    }}
                </style>
            </head>
            <body>
                {html_content}
            </body>
            </html>
            """
            
            # Generate PDF
            weasyprint.HTML(string=html_with_style).write_pdf(pdf_file)
            print(f"✓ PDF generated successfully: {pdf_file}")
            return True
            
        except ImportError:
            print("WeasyPrint not available, trying alternative method...")
            
            # Method 2: Using reportlab (fallback)
            try:
                from reportlab.lib.pagesizes import A4
                from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
                from reportlab.lib.units import inch
                from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
                from reportlab.lib import colors
                from markdown import markdown
                import re
                
                print("Using ReportLab for PDF generation...")
                
                # Read markdown
                with open(markdown_file, 'r', encoding='utf-8') as f:
                    md_content = f.read()
                
                # Convert markdown to HTML first, then parse
                html_content = markdown(md_content, extensions=['extra', 'codehilite', 'tables'])
                
                # Create PDF
                doc = SimpleDocTemplate(pdf_file, pagesize=A4,
                                       rightMargin=72, leftMargin=72,
                                       topMargin=72, bottomMargin=72)
                
                styles = getSampleStyleSheet()
                story = []
                
                # Custom styles
                title_style = ParagraphStyle(
                    'CustomTitle',
                    parent=styles['Heading1'],
                    fontSize=24,
                    textColor=colors.HexColor('#1f77b4'),
                    spaceAfter=30,
                )
                
                heading1_style = ParagraphStyle(
                    'CustomHeading1',
                    parent=styles['Heading1'],
                    fontSize=18,
                    textColor=colors.HexColor('#2c3e50'),
                    spaceAfter=12,
                )
                
                heading2_style = ParagraphStyle(
                    'CustomHeading2',
                    parent=styles['Heading2'],
                    fontSize=14,
                    textColor=colors.HexColor('#34495e'),
                    spaceAfter=10,
                )
                
                # Parse and add content (simplified - would need more sophisticated parsing)
                lines = md_content.split('\n')
                for line in lines:
                    line = line.strip()
                    if not line:
                        story.append(Spacer(1, 0.2*inch))
                        continue
                    
                    if line.startswith('# '):
                        story.append(Paragraph(line[2:], title_style))
                    elif line.startswith('## '):
                        story.append(Paragraph(line[3:], heading1_style))
                    elif line.startswith('### '):
                        story.append(Paragraph(line[4:], heading2_style))
                    elif line.startswith('- ') or line.startswith('* '):
                        story.append(Paragraph('• ' + line[2:], styles['Normal']))
                    else:
                        story.append(Paragraph(line, styles['Normal']))
                
                doc.build(story)
                print(f"✓ PDF generated successfully: {pdf_file}")
                print("Note: This is a simplified version. For full formatting, install WeasyPrint.")
                return True
                
            except ImportError:
                print("ReportLab not available. Installing required packages...")
                print("\nPlease install one of the following:")
                print("  pip install weasyprint  (Recommended)")
                print("  pip install reportlab markdown")
                return False
    
    except Exception as e:
        print(f"Error generating PDF: {str(e)}")
        print("\nAlternative: Use an online markdown to PDF converter")
        print("Or install: pip install weasyprint markdown")
        return False

if __name__ == "__main__":
    success = generate_pdf_from_markdown()
    if success:
        print("\n" + "="*60)
        print("PDF Documentation Generated Successfully!")
        print("="*60)
        print(f"\nFile: HR_Analytics_Complete_Documentation.pdf")
        print("\nYou can now:")
        print("  - Open the PDF in any PDF viewer")
        print("  - Share it with stakeholders")
        print("  - Print it for reference")
    else:
        print("\n" + "="*60)
        print("PDF Generation Failed")
        print("="*60)
        print("\nTo generate PDF, please install:")
        print("  pip install weasyprint markdown")
        print("\nOr use an online markdown to PDF converter with:")
        print("  HR_ANALYTICS_COMPLETE_DOCUMENTATION.md")

