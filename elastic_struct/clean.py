import os

class TreeNode:
    def __init__(self, element_type, text, level):
        self.element_type = element_type
        self.text = text
        self.level = level
        self.children = []

def parse_tree(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    root = TreeNode("root", "", -1)
    stack = [root]
    for line in lines:
        level = (len(line) - len(line.lstrip())) // 2
        content = line.strip()
        element_type, text = content.split(': ', 1)
        while len(stack) > level + 1:
            stack.pop()
        node = TreeNode(element_type, text, level)
        stack[-1].children.append(node)
        stack.append(node)
    return root

def compress_tree(node):
    if not node.children:
        return

    # First, compress all children
    for child in node.children:
        compress_tree(child)

    # Then, compress current level
    i = 0
    while i < len(node.children):
        current_child = node.children[i]
        j = i + 1
        while j < len(node.children):
            next_child = node.children[j]
            if (current_child.element_type == next_child.element_type and
                current_child.text == next_child.text):
                if not current_child.children and next_child.children:
                    current_child.children = next_child.children
                    node.children.pop(j)
                elif current_child.children and not next_child.children:
                    node.children.pop(j)
                else:
                    j += 1
            else:
                j += 1
        i += 1

    # Remove children that are identical to parent and have no children
    node.children = [child for child in node.children 
                     if not (child.element_type == node.element_type and
                             child.text == node.text and
                             not child.children)]

def write_tree(node, file, level=0):
    if node.element_type != "root":
        file.write("  " * node.level + f"{node.element_type} (Level {node.level}): {node.text}\n")
    for child in node.children:
        write_tree(child, file)

def process_file(input_path, output_path):
    root = parse_tree(input_path)
    compress_tree(root)
    with open(output_path, 'w', encoding='utf-8') as f:
        write_tree(root, f)

def process_all_files(input_dir, output_dir):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    for filename in os.listdir(input_dir):
        if filename.endswith('_output.txt'):
            input_path = os.path.join(input_dir, filename)
            output_path = os.path.join(output_dir, filename.replace('_output.txt', '_compressed_output.txt'))
            process_file(input_path, output_path)
            print(f"Processed: {filename} -> {os.path.basename(output_path)}")

if __name__ == "__main__":
    current_directory = os.path.dirname(os.path.abspath(__file__))
    input_directory = os.path.join(current_directory, 'output')
    output_directory = os.path.join(current_directory, 'compressed_output')
    process_all_files(input_directory, output_directory)
    print("All files have been processed and compressed structures written to compressed_output/")