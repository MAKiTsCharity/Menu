from menu.doc import Menu

m = Menu(root_dir=".") # Creates a menu object

m.initialise() # Initialises by creating the ./.docs/

m.add_def_ignore() # Creates an ignore file
m.load_ignore_rules() # Loads the ignore file

m.add_category("module", "A python module", "The menu python module")
m.add_category("system", "A purpose based system", "The example usage of the menu")

# Creating a menu document

m.create_doc(category="module", name="menu")

m.define_purpose("module", "menu", "A single class for handling all the menu related tasks")
m.define_summary("module", "menu", "It includes the methods for initialising, adding categories, creating documents and editing all the meta-documentation")

m.create_file("module", "menu", "doc", "md")

# Creating the example documentation

m.create_doc(category="system", name="example")

m.define_purpose("system", "example", "single file for testing all the menu functionalities")
m.define_summary("system", "example", "First initialises the ./.docs/, then adds default ignore, two categories of \"module\" and \"system\", afterwards adding the menu and example. Afterwords refreshing and evaluating all the docs to test the evaluator")

m.refresh()

m.evaluate()

input()

sources = ["menu/__init__.py","menu/doc.py"]
content = "The hypothetical documentation of the menu module"

m.fill_doc("module","menu","doc","md",content,sources)

sources = ["example.py","menu/doc.py"]
content = "The hypothetical documentation of the example system"

m.fill_doc("system","example","doc","md",content,sources)

m.evaluate()

input()

m._clear_docs()