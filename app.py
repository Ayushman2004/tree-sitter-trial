import tree_sitter_python as tspython
from tree_sitter import Language, Parser, Query, QueryCursor

PY_LANGUAGE = Language(tspython.language())

parser = Parser(PY_LANGUAGE)


code = """
  # Example with multiple classes

  class Person:
      # Class variable
      species = "Homo sapiens"

      def __init__(self, name, age):
          # Instance variables
          self.name = name
          self.age = age

      # Method
      def introduce(self):
          return f"Hi, I'm years old."

      def is_adult(self):
          return self.age >= 18


  class Student(Person):  # Inherits from Person
      def __init__(self, name, age, student_id):
          super().__init__(name, age)
          self.student_id = student_id
          self.courses = []

      def enroll(self, course):
          self.courses.append(course)
          print(f" has enrolled in .")

      def list_courses(self):
          return self.courses


  class Teacher(Person):  # Inherits from Person
      def __init__(self, name, age, subject):
          super().__init__(name, age)
          self.subject = subject

      def teach(self):
          return f" is teaching."

"""


tree = parser.parse(code.encode(encoding="utf8"))


# QUERY_ONE = """
#   ( class_definition 
# 	  ( identifier ) @thecomment
#   ) @classes
# """

QUERY_ONE = """
(class_definition
    name: (identifier) @class_name
    body: (block
        (function_definition
            name: (identifier) @method_name
        ) @func_code
    )@body_code
) @class_block
"""

query = Query(PY_LANGUAGE, QUERY_ONE)

cursor = QueryCursor(query)

matches = cursor.captures(tree.root_node)

# print(matches)

for node in matches["class_name"]:
    classname = code[node.start_byte:node.end_byte]  
    print("Class:", classname)

    for method_node in matches["method_name"]:
        class_node = method_node.parent
        while class_node and class_node.type != "class_definition":
            class_node = class_node.parent

        if class_node:
            name_node = class_node.child_by_field_name("name")
            class_name = code[name_node.start_byte:name_node.end_byte]
            if classname != class_name:
                continue

            # method name
            method_name = code[method_node.start_byte:method_node.end_byte]

            # method code
            meth_def_node = method_node.parent  
            method_code = code[meth_def_node.start_byte:meth_def_node.end_byte]

            print("  Method: ", method_name)
            print("  Code:\n")
            print("  " + "\n  ".join(method_code.splitlines()))

            

