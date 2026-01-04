"""
Generate PDF Documentation using ReportLab (more portable)

This script creates a comprehensive PDF document from the markdown documentation.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, KeepTogether
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
import re

def parse_markdown_to_elements(md_file, custom_styles, base_styles):
    """Parse markdown file and convert to ReportLab elements."""
    elements = []
    
    with open(md_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    i = 0
    
    while i < len(lines):
        line = lines[i].strip()
        
        if not line:
            elements.append(Spacer(1, 0.1*inch))
            i += 1
            continue
        
        # Title (single #)
        if line.startswith('# ') and not line.startswith('##'):
            text = line[2:].strip()
            elements.append(Spacer(1, 0.3*inch))
            elements.append(Paragraph(text, custom_styles['doc_title']))
            elements.append(Spacer(1, 0.2*inch))
        
        # Heading 1 (##)
        elif line.startswith('## '):
            text = line[3:].strip()
            elements.append(Spacer(1, 0.2*inch))
            elements.append(Paragraph(text, custom_styles['doc_heading1']))
            elements.append(Spacer(1, 0.15*inch))
        
        # Heading 2 (###)
        elif line.startswith('### '):
            text = line[4:].strip()
            elements.append(Spacer(1, 0.15*inch))
            elements.append(Paragraph(text, custom_styles['doc_heading2']))
            elements.append(Spacer(1, 0.1*inch))
        
        # Heading 3 (####)
        elif line.startswith('#### '):
            text = line[5:].strip()
            elements.append(Spacer(1, 0.1*inch))
            elements.append(Paragraph(text, custom_styles['doc_heading3']))
            elements.append(Spacer(1, 0.08*inch))
        
        # Bullet points
        elif line.startswith('- ') or line.startswith('* '):
            text = line[2:].strip()
            # Clean up markdown formatting
            text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
            text = re.sub(r'`(.*?)`', r'<font name="Courier">\1</font>', text)
            elements.append(Paragraph('• ' + text, custom_styles['doc_bullet']))
        
        # Numbered list
        elif re.match(r'^\d+\.\s', line):
            text = re.sub(r'^\d+\.\s', '', line)
            text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
            elements.append(Paragraph(text, custom_styles['doc_normal']))
        
        # Code blocks
        elif line.startswith('```'):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith('```'):
                code_lines.append(lines[i])
                i += 1
            code_text = '\n'.join(code_lines)
            elements.append(Spacer(1, 0.1*inch))
            elements.append(Paragraph(f'<font name="Courier" size="9">{code_text}</font>', 
                                     custom_styles['doc_code']))
            elements.append(Spacer(1, 0.1*inch))
        
        # Horizontal rule
        elif line.startswith('---'):
            elements.append(Spacer(1, 0.2*inch))
            # Add a line
            elements.append(Paragraph('_' * 80, custom_styles['doc_normal']))
            elements.append(Spacer(1, 0.2*inch))
        
        # Regular paragraph
        else:
            # Clean up markdown formatting
            text = line
            text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
            text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
            text = re.sub(r'`(.*?)`', r'<font name="Courier">\1</font>', text)
            text = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text)  # Remove links, keep text
            
            if text:
                elements.append(Paragraph(text, custom_styles['doc_normal']))
        
        i += 1
    
    return elements

def create_pdf():
    """Create PDF document."""
    md_file = 'HR_ANALYTICS_COMPLETE_DOCUMENTATION.md'
    pdf_file = 'HR_Analytics_Complete_Documentation.pdf'
    
    print("="*60)
    print("HR Analytics PDF Documentation Generator")
    print("="*60)
    print(f"\nReading: {md_file}")
    
    if not os.path.exists(md_file):
        print(f"Error: {md_file} not found!")
        return False
    
    # Create document
    doc = SimpleDocTemplate(pdf_file, pagesize=A4,
                           rightMargin=2*cm, leftMargin=2*cm,
                           topMargin=2*cm, bottomMargin=2*cm)
    
    # Define styles
    styles = getSampleStyleSheet()
    
    # Custom styles (use unique names)
    custom_styles = {}
    
    custom_styles['doc_title'] = ParagraphStyle(
        name='DocTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1f77b4'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    custom_styles['doc_heading1'] = ParagraphStyle(
        name='DocHeading1',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=12,
        spaceBefore=20,
        fontName='Helvetica-Bold'
    )
    
    custom_styles['doc_heading2'] = ParagraphStyle(
        name='DocHeading2',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#34495e'),
        spaceAfter=10,
        spaceBefore=15,
        fontName='Helvetica-Bold'
    )
    
    custom_styles['doc_heading3'] = ParagraphStyle(
        name='DocHeading3',
        parent=styles['Heading3'],
        fontSize=12,
        textColor=colors.HexColor('#555555'),
        spaceAfter=8,
        spaceBefore=10,
        fontName='Helvetica-Bold'
    )
    
    custom_styles['doc_normal'] = ParagraphStyle(
        name='DocNormal',
        parent=styles['Normal'],
        fontSize=11,
        leading=14,
        alignment=TA_JUSTIFY,
        spaceAfter=6
    )
    
    custom_styles['doc_bullet'] = ParagraphStyle(
        name='DocBullet',
        parent=styles['Normal'],
        fontSize=11,
        leading=14,
        leftIndent=20,
        spaceAfter=4
    )
    
    custom_styles['doc_code'] = ParagraphStyle(
        name='DocCode',
        parent=styles['Code'],
        fontSize=9,
        leading=12,
        backColor=colors.HexColor('#f4f4f4'),
        leftIndent=20,
        rightIndent=20,
        borderWidth=1,
        borderColor=colors.HexColor('#cccccc'),
        borderPadding=10
    )
    
    # Update parse function to use custom styles
    def get_style(style_name):
        return custom_styles.get(style_name, styles['Normal'])
    
    # Parse markdown and create elements
    print("Parsing markdown content...")
    elements = parse_markdown_to_elements(md_file, custom_styles, styles)
    
    # Build PDF
    print("Building PDF document...")
    doc.build(elements)
    
    print(f"\n✓ PDF generated successfully: {pdf_file}")
    print(f"  File size: {os.path.getsize(pdf_file) / 1024:.1f} KB")
    
    return True

if __name__ == "__main__":
    import os
    success = create_pdf()
    if success:
        print("\n" + "="*60)
        print("PDF Documentation Generated Successfully!")
        print("="*60)
        print("\nThe PDF document includes:")
        print("  - Complete analysis methodology")
        print("  - Feature selection methods explanation")
        print("  - Sample data structure and distributions")
        print("  - Usage guide and best practices")
        print("\nYou can now:")
        print("  - Open HR_Analytics_Complete_Documentation.pdf")
        print("  - Share it with stakeholders")
        print("  - Print it for reference")
    else:
        print("\nFailed to generate PDF. Please check the error messages above.")

