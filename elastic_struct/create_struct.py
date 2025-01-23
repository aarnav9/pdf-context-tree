import os
import statistics
from pdfminer.high_level import extract_pages
from pdfminer.layout import LTTextContainer, LTChar, LTTextLineHorizontal, LTFigure

class PDFElement:
    def __init__(self, text, font_size, font_name, bbox, element_type, indent_level, alignment='left'):
        self.text = text
        self.font_size = font_size
        self.font_name = font_name
        self.font_weight = self.get_font_weight(font_name)
        self.bbox = bbox
        self.element_type = element_type
        self.indent_level = indent_level
        self.alignment = alignment
        self.children = []
        self.parent = None
        self.level = 0

    def add_child(self, child):
        self.children.append(child)
        child.parent = self

    def get_font_weight(self, font_name):
        if font_name is None:
            return 400
        lower_font = font_name.lower()
        if 'bold' in lower_font:
            return 700
        elif 'light' in lower_font:
            return 300
        else:
            return 400

class HierarchicalPDFStructureExtractor:
    def __init__(self):
        self.root = PDFElement("Document", 0, None, (0, 0, 0, 0), "document", -1)
        self.root.level = 0
        self.current_page = None
        self.elements = []
        self.font_sizes = []
        self.font_weights = []
        self.level_characteristics = {}  # Store characteristics for each level

        self.FONT_SIZE_TOLERANCE = 0.1  # Points
        self.FONT_WEIGHT_TOLERANCE = 50  # Arbitrary units
        self.INDENT_TOLERANCE = 2  # Points

    def get_font_weight(self, font_name):
        if font_name is None:
            return 400
        lower_font = font_name.lower()
        if 'bold' in lower_font:
            return 700
        elif 'light' in lower_font:
            return 300
        else:
            return 400

    def extract_from_pdf(self, pdf_path):
        for page_layout in extract_pages(pdf_path):
            self.process_page(page_layout)
        self.assign_levels()
        self.build_hierarchy()
        return self.root

    def process_page(self, page_layout):
        page_element = PDFElement(f"Page {page_layout.pageid}", 0, None, page_layout.bbox, "page", -1)
        self.elements.append(page_element)
        self.current_page = page_element

        for element in page_layout:
            if isinstance(element, LTTextContainer):
                self.process_text_container(element)
            elif isinstance(element, LTFigure):
                self.process_figure(element)

    def process_text_container(self, container):
        lines = [line for line in container if isinstance(line, LTTextLineHorizontal)]
        self.group_lines_into_paragraphs(lines)

    def group_lines_into_paragraphs(self, lines):
        paragraph = []
        last_y = None
        for line in lines:
            if last_y is None or abs(last_y - line.y1) > 1.5 * line.height:
                if paragraph:
                    self.process_paragraph(paragraph)
                    paragraph = []
            paragraph.append(line)
            last_y = line.y1
        
        if paragraph:
            self.process_paragraph(paragraph)

    def process_paragraph(self, paragraph_lines):
        text = " ".join(line.get_text().strip() for line in paragraph_lines)
        font_size, font_name = self.get_font_info(paragraph_lines[0])
        indent_level = min(line.bbox[0] for line in paragraph_lines)
        alignment = self.get_alignment(paragraph_lines)
        bbox = (
            min(line.bbox[0] for line in paragraph_lines),
            min(line.bbox[1] for line in paragraph_lines),
            max(line.bbox[2] for line in paragraph_lines),
            max(line.bbox[3] for line in paragraph_lines)
        )

        element_type = self.determine_element_type(text, font_size, font_name)
        new_element = PDFElement(text, font_size, font_name, bbox, element_type, indent_level, alignment)
        
        self.elements.append(new_element)
        self.font_sizes.append(font_size)
        self.font_weights.append(new_element.font_weight)

    def get_font_info(self, text_line):
        fonts = {}
        for char in text_line:
            if isinstance(char, LTChar):
                fonts[char.fontname] = fonts.get(char.fontname, 0) + 1
        
        if fonts:
            most_common_font = max(fonts, key=fonts.get)
            return next((char.size for char in text_line if isinstance(char, LTChar) and char.fontname == most_common_font), None), most_common_font
        return None, None

    def get_alignment(self, lines):
        if len(lines) == 1:
            return 'left'
        left_edges = [line.bbox[0] for line in lines]
        right_edges = [line.bbox[2] for line in lines]
        if max(left_edges) - min(left_edges) < 1:
            return 'left'
        elif max(right_edges) - min(right_edges) < 1:
            return 'right'
        else:
            return 'justify'

    def determine_element_type(self, text, font_size, font_name):
        if self.is_list_item(text):
            return "list_item"
        elif self.is_likely_header(text, font_size, font_name):
            return "header"
        else:
            return "paragraph"

    def is_list_item(self, text):
        return text.strip().startswith(('•', '-', '*', '○', '►', '·'))

    def is_likely_header(self, text, font_size, font_name):
        if text.isupper() and len(text.split()) <= 5:
            return True
        
        if self.font_sizes:
            mean_size = statistics.mean(self.font_sizes)
            if len(self.font_sizes) > 2:
                std_dev_size = statistics.stdev(self.font_sizes)
                if font_size > mean_size + std_dev_size:
                    return True
            elif font_size > mean_size * 1.2:
                return True
        
        font_weight = self.get_font_weight(font_name)
        if self.font_weights:
            mean_weight = statistics.mean(self.font_weights)
            if len(self.font_weights) > 2:
                std_dev_weight = statistics.stdev(self.font_weights)
                if font_weight > mean_weight + std_dev_weight:
                    return True
            elif font_weight > mean_weight * 1.2:
                return True
        
        return False

    def characteristics_match(self, char1, char2):
        font_size1, font_weight1, indent1 = char1
        font_size2, font_weight2, indent2 = char2
        
        return (abs(font_size1 - font_size2) < self.FONT_SIZE_TOLERANCE and
                abs(font_weight1 - font_weight2) < self.FONT_WEIGHT_TOLERANCE and
                abs(indent1 - indent2) < self.INDENT_TOLERANCE)

    def assign_levels(self):
        sorted_elements = sorted(self.elements, key=lambda x: (-x.font_size, -x.font_weight, x.indent_level))
        current_level = 1
        for element in sorted_elements:
            if element.element_type == "page":
                element.level = 0
                continue
            
            characteristics = (element.font_size, element.font_weight, element.indent_level)
            matched_level = None
            for existing_char, level in self.level_characteristics.items():
                if self.characteristics_match(characteristics, existing_char):
                    matched_level = level
                    break
            
            if matched_level is not None:
                element.level = matched_level
            else:
                self.level_characteristics[characteristics] = current_level
                element.level = current_level
                current_level += 1

    def build_hierarchy(self):
        stack = [self.root]
        for element in self.elements:
            if element.element_type == "page":
                self.root.add_child(element)
                stack = [self.root, element]
                continue
            
            while len(stack) > 1:
                if stack[-1].level < element.level or \
                   (abs(stack[-1].level - element.level) < 0.1 and stack[-1].element_type != "header"):
                    break
                stack.pop()
            
            stack[-1].add_child(element)
            if element.element_type == "header" or element.level < stack[-1].level:
                stack.append(element)

    def process_figure(self, figure):
        figure_element = PDFElement("Figure", 0, None, figure.bbox, "figure", figure.bbox[0])
        self.elements.append(figure_element)

    def write_tree(self, file, element=None, level=0):
        if element is None:
            element = self.root
        
        if element.element_type != "document":
            # Indent based on the element's level, not the recursion depth
            indent = "  " * element.level
            file.write(f"{indent}{element.element_type} (Level {element.level}): {element.text}\n")
        
        for child in element.children:
            self.write_tree(file, child, level + 1)

def process_pdf(pdf_path, output_path):
    extractor = HierarchicalPDFStructureExtractor()
    extractor.extract_from_pdf(pdf_path)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        extractor.write_tree(f)

def process_all_pdfs(pdf_folder, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    for filename in os.listdir(pdf_folder):
        if filename.endswith('.pdf'):
            pdf_path = os.path.join(pdf_folder, filename)
            output_filename = os.path.splitext(filename)[0] + '_output.txt'
            output_path = os.path.join(output_folder, output_filename)
            
            process_pdf(pdf_path, output_path)
            print(f"Processed: {filename} -> {output_filename}")

if __name__ == "__main__":
    pdf_folder = 'pdfs'
    output_folder = 'output'
    process_all_pdfs(pdf_folder, output_folder)
    print("All PDF files have been processed and their structures written to output files.")