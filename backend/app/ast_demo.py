
import ast

class CodeAnalyzer:
    def __init__(self, code):
        self.code = code
        self.tree = ast.parse(code)

    def get_functions(self):
        functions = []

        for node in self.tree.body:
            if isinstance(node, ast.FunctionDef):
                function_info = {
                    "name": node.name,
                    "parameters": [arg.arg for arg in node.args.args],
                    "start_line": node.lineno,
                    "end_line": node.end_lineno
                }

                functions.append(function_info)

        return functions

    def get_classes(self):
        classes = []

        for node in self.tree.body:
            if isinstance(node, ast.ClassDef):
                methods = []

                for item in node.body:
                    if isinstance(item, ast.FunctionDef):
                        methods.append(item.name)

                class_info = {
                    "name": node.name,
                    "methods": methods,
                    "start_line": node.lineno,
                    "end_line": node.end_lineno
                }

                classes.append(class_info)

        return classes


code = """
import math

def calculate_area(radius):
    return math.pi * radius ** 2

class Calculator:
    def add(self, a, b):
        return a + b

    def multiply(self, a, b):
        return a * b
"""

analyzer = CodeAnalyzer(code)

print("FUNCTIONS:")
print(analyzer.get_functions())

print("\nCLASSES:")
print(analyzer.get_classes())
