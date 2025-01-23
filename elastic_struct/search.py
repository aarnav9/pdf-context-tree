import os
import re
from fuzzywuzzy import fuzz
from collections import deque

class TreeNode:
    def __init__(self, text, element_type, level):
        self.text = text
        self.element_type = element_type
        self.level = level
        self.children = []
        self.parent = None

    def add_child(self, child):
        self.children.append(child)
        child.parent = self

class TreeSearcher:
    def __init__(self, database_dir, results_dir):
        self.database_dir = database_dir
        self.results_dir = results_dir
        self.trees = {}
        self.load_trees()

    def load_trees(self):
        for filename in os.listdir(self.database_dir):
            if filename.endswith('_output.txt'):
                tree = self.build_tree_from_file(os.path.join(self.database_dir, filename))
                self.trees[filename] = tree
        print(f"Loaded {len(self.trees)} trees from {self.database_dir}")

    def build_tree_from_file(self, file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        root = TreeNode("Root", "document", -1)
        stack = [root]

        for line in lines:
            level = (len(line) - len(line.lstrip())) // 2
            content = line.strip()
            element_type, text = content.split(': ', 1)
            
            while len(stack) > level + 1:
                stack.pop()
            
            node = TreeNode(text, element_type, level)
            stack[-1].add_child(node)
            stack.append(node)

        return root

    def search(self, query, search_type='normal', max_context_depth=2, similarity_threshold=80):
        query_words = query.lower().split()
        results = {}
        for filename, tree in self.trees.items():
            if search_type == 'normal':
                file_results = self.search_tree(tree, query_words, max_context_depth, similarity_threshold)
            elif search_type == 'relative':
                file_results = self.search_tree_relative(tree, query_words, max_context_depth, similarity_threshold)
            if file_results:
                results[filename] = file_results
        return results

    def search_tree(self, tree, query_words, max_context_depth, similarity_threshold):
        results = []
        self.search_node(tree, query_words, results, [], max_context_depth, similarity_threshold)
        return results

    def search_tree_relative(self, tree, query_words, max_context_depth, similarity_threshold):
        results = []
        self.search_node_relative(tree, query_words, results, [], max_context_depth, similarity_threshold)
        return results

    def search_node(self, node, query_words, results, path, max_context_depth, similarity_threshold):
        node_text = node.text.lower()
        
        if self.fuzzy_match(node_text, query_words, similarity_threshold):
            context = self.get_context(node, path, max_context_depth)
            results.append(context)
        
        for child in node.children:
            self.search_node(child, query_words, results, path + [node], max_context_depth, similarity_threshold)

    def search_node_relative(self, node, query_words, results, path, max_context_depth, similarity_threshold):
        node_text = node.text.lower()
        
        # Check if the node contains at least one query word
        node_matches = [word for word in query_words if self.fuzzy_match_word(node_text, word, similarity_threshold)]
        
        if node_matches:
            # If node contains at least one word, check if remaining words are in relatives
            remaining_words = [word for word in query_words if word not in node_matches]
            relatives_text = self.get_relatives_text(node)
            
            if not remaining_words or self.fuzzy_match_all(relatives_text, remaining_words, similarity_threshold):
                context = self.get_context(node, path, max_context_depth)
                results.append(context)
        
        for child in node.children:
            self.search_node_relative(child, query_words, results, path + [node], max_context_depth, similarity_threshold)

    def get_relatives_text(self, node):
        relatives_text = ''
        if node.parent:
            relatives_text += node.parent.text + ' '
        for sibling in node.parent.children if node.parent else []:
            if sibling != node:
                relatives_text += sibling.text + ' '
        for child in node.children:
            relatives_text += child.text + ' '
        return relatives_text.lower()

    def fuzzy_match(self, text, query_words, similarity_threshold):
        words = text.split()
        for query_word in query_words:
            if not any(fuzz.ratio(query_word, word) >= similarity_threshold for word in words):
                return False
        return True

    def fuzzy_match_word(self, text, query_word, similarity_threshold):
        words = text.split()
        return any(fuzz.ratio(query_word, word) >= similarity_threshold for word in words)

    def fuzzy_match_all(self, text, query_words, similarity_threshold):
        words = text.split()
        return all(any(fuzz.ratio(query_word, word) >= similarity_threshold for word in words) for query_word in query_words)

    def get_context(self, node, path, max_context_depth):
        context = {
            'match': node.text,
            'element_type': node.element_type,
            'level': node.level,
            'ancestors': [],
            'siblings': [],
            'children': []
        }

        # Add ancestors
        for i, ancestor in enumerate(reversed(path[-max_context_depth:])):
            context['ancestors'].append({
                'text': ancestor.text,
                'level': ancestor.level
            })

        # Add siblings
        if node.parent:
            siblings = [sibling for sibling in node.parent.children if sibling != node]
            context['siblings'] = [sibling.text for sibling in siblings]

        # Add children
        context['children'] = [child.text for child in node.children]

        return context

    def write_results(self, results, query):
        if not results:
            print("No results found.")
            return
        
        if not os.path.exists(self.results_dir):
            os.makedirs(self.results_dir)

        for filename, file_results in results.items():
            output_filename = filename.replace('_output.txt', f'_search_result.txt')
            output_path = os.path.join(self.results_dir, output_filename)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f"Search Query: {query}\n\n")
                f.write(f"Results in {filename}:\n\n")
                
                for i, result in enumerate(file_results, 1):
                    f.write(f"Match {i}:\n")
                    f.write(f"{'_' * 40}\n")
                    f.write(f"Text: {result['match']}\n")
                    f.write(f"Element Type: {result['element_type']}\n")
                    f.write(f"Level: {result['level']}\n")
                    
                    if result['ancestors']:
                        f.write("\nAncestors:\n")
                        for ancestor in reversed(result['ancestors']):
                            f.write(f"  {'  ' * ancestor['level']}- {ancestor['text']}\n")
                    
                    if result['siblings']:
                        f.write("\nSiblings:\n")
                        for sibling in result['siblings']:
                            f.write(f"  - {sibling}\n")
                    
                    if result['children']:
                        f.write("\nChildren:\n")
                        for child in result['children']:
                            f.write(f"  - {child}\n")

                    f.write("\n" + "-" * 40 + "\n\n")
            
            print(f"Search results for {filename} written to {output_path}")

if __name__ == "__main__":
    current_directory = os.path.dirname(os.path.abspath(__file__))
    output_directory = os.path.join(current_directory, 'pruned_output')
    results_directory = os.path.join(current_directory, 'search_results')
    searcher = TreeSearcher(output_directory, results_directory)
    query = input("Enter search query: ")
    search_type = input("Enter search type (normal/relative): ")
    results = searcher.search(query, search_type)
    searcher.write_results(results, query)