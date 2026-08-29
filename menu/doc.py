import os
import json
import datetime
import fnmatch
from pathlib import Path

# Prints to be replaced with logging once available

class Menu:
    def __init__(self, root_dir="."):
        self.root_dir = Path(root_dir).resolve()
        self.docs_dir = self.root_dir / ".docs"
        self.scp_file = self.docs_dir / "scp.json"
        self.categories_file = self.docs_dir / "categories.json"
        self.docs_json_file = self.docs_dir / "docs.json"
        self.list_json_file = self.docs_dir / "list.json"
        self.ignore_file = self.docs_dir / "ignore"
        self.ignore_patterns = []

    def initialise(self):
        """Creates the .docs/ directory and all meta-documentation files."""
        print(f"Initialising SCP 100 structure in: {self.root_dir}")
        self.docs_dir.mkdir(exist_ok=True)

        self._write_json(self.scp_file, {"maj": 1, "min": 0, "pat": 0})
        self._write_json(self.categories_file, [
            {"name": "untracked", "desc": "Not tracked, no documentation required.", "example": ""}
        ])
        self._write_json(self.docs_json_file, [])
        self._write_json(self.list_json_file, [])
        self._write_text(self.ignore_file,"")
        print("Menu initialisation complete.")

    def add_def_ignore(self):
        """
        Appends standard Python development artifacts to the .docs/ignore file.
        Ensures that compiled files, cache folders, and virtual environments
        are not tracked by the documentation system.
        """
        python_defaults = [
            "__pycache__/*",
            "*.pyc",
            "*.pyo",
            "*.pyd",
            ".pytest_cache/*",
            ".mypy_cache/*",
            ".ipynb_checkpoints/*",
            ".venv/*",
            "venv/*",
            ".git/*",
            ".vscode/*",
            ".idea/*"
        ]

        ignore_file = self.docs_dir / "ignore"
        
        self.docs_dir.mkdir(exist_ok=True)

        existing_rules = []
        if ignore_file.exists():
            with open(ignore_file, 'r') as f:
                existing_rules = [line.strip() for line in f if line.strip() and not line.startswith("#")]

        new_rules = [rule for rule in python_defaults if rule not in existing_rules]

        if not new_rules:
            print("Python default ignore rules are already present.")
            return

        try:
            mode = 'a' if ignore_file.stat().st_size > 0 else 'w'
            
            with open(ignore_file, mode) as f:
                if mode == 'a':
                    with open(ignore_file, 'rb+') as f_check:
                        f_check.seek(0, os.SEEK_END)
                        if f_check.tell() > 0:
                            f_check.seek(f_check.tell() - 1)
                            if f_check.read(1) != b'\n':
                                f.write('\n')

                for rule in new_rules:
                    f.write(rule + "\n")
            
            print(f"Successfully added {len(new_rules)} new Python ignore rules to {ignore_file}.")
        except Exception as e:
            print(f"Error writing to ignore file: {e}")

    def load_ignore_rules(self):
        """
        loads the .docs/ignore
        """
        ignore_file = self.docs_dir / "ignore"
        if not ignore_file.exists():
            print(f"No ignore file found at {ignore_file}")
            return

        self.ignore_patterns = []
        with open(ignore_file, 'r') as f:
            for line in f:
                clean_line = line.strip()
                if clean_line and not clean_line.startswith("#"):
                    self.ignore_patterns.append(clean_line)
        
        print(f"Loaded {len(self.ignore_patterns)} ignore patterns")


    def _is_ignored(self, file_path: Path) -> bool:
        """Checks if a file path matches any of the loaded ignore patterns"""
        try:
            rel_path = file_path.relative_to(self.root_dir).as_posix()
            for pattern in self.ignore_patterns:
                if fnmatch.fnmatch(rel_path, pattern) or fnmatch.fnmatch(file_path.name, pattern):
                    return True
            return False
        except Exception as e:
            return False

    def add_category(self, name: str, desc: str, example: str):
        """Adds a new category and its mandatory metadata folder."""
        if not self.docs_dir.exists():
            raise FileNotFoundError("Run initialise() first.")

        with open(self.categories_file, 'r') as f:
            categories = json.load(f)

        if any(cat['name'] == name for cat in categories):
            print(f"Error: Category '{name}' already exists.")
            return

        categories.append({"name": name, "desc": desc, "example": example})
        self._write_json(self.categories_file, categories)

        cat_dir = self.docs_dir / name
        cat_dir.mkdir(exist_ok=True)

        print(f"Category '{name}' added.")

    def create_doc(self, category: str, name: str):
        """Creates a dedicated documentation folder for an element within a category"""
        doc_folder = self.docs_dir / category / name
        doc_folder.mkdir(parents=True, exist_ok=True)

        self._write_text(doc_folder / "purpose", f"")
        self._write_text(doc_folder / "summary", f"")

        with open(self.docs_json_file, 'r') as f:
            docs_list = json.load(f)

        if any(d['name'] == name and d['category'] == category for d in docs_list):
            print(f"Error: Documentation '{name}' already exists in '{category}'.")
            return

        new_doc_entry = {
            "name": name,
            "category": category,
            "files": []
        }
        docs_list.append(new_doc_entry)
        self._write_json(self.docs_json_file, docs_list)
        
        print(f"Created '{name}' in '{category}'.")

    def define_purpose(self, category: str, folder_name: str, content: str):
        """Updates the purpose file within a documentation folder."""
        target = self.docs_dir / category / folder_name / "purpose"
        if target.exists():
            self._write_text(target, content)
            print(f"Purpose updated for {folder_name}.")
        else:
            print(f"Error: Purpose file not found at {target}")

    def define_summary(self, category: str, folder_name: str, content: str):
        """Updates the summary file within a documentation folder."""
        target = self.docs_dir / category / folder_name / "summary"
        if target.exists():
            self._write_text(target, content)
            print(f"Summary updated for {folder_name}.")
        else:
            print(f"Error: Summary file not found at {target}")

    def create_file(self, category: str, name: str, filename: str, extension: str):
        """Creates a specific documentation file (e.g. doc.md) inside the folder."""
        target = self.docs_dir / category / name / f"{filename}.{extension}"
        target.touch()
        print(f"File '{filename}.{extension}' created in {name}.")
        
        with open(self.docs_json_file, 'r') as f:
            docs_list = json.load(f)
        
        for doc in docs_list:
            if doc['category'] == category and any(f['directory'] == name for f in doc['files']):
                if not any(f['name'] == filename for f in doc['files']):
                    doc['files'].append({"desc": "User file", "name": filename, "directory": folder_name, "type": extension})
                    self._write_json(self.docs_json_file, docs_list)
                    break

    def fill_doc(self, category: str, doc_name: str, filename: str, extension: str, content: str, sources: list):
        """
        Creates a physical documentation file, updates docs.json, and links the documentation to all provided files in list.json
        """
        try:
            self.create_doc(category, doc_name)
        except Exception as e:
            print(f"ERROR: {e}")
            pass

        self.create_file(category, doc_name, filename, extension)

        doc_folder = self.docs_dir / category / doc_name
        target_file = doc_folder / f"{filename}.{extension}"
        self._write_text(target_file, content)

        if self.list_json_file.exists():
            with open(self.list_json_file, 'r') as f:
                list_data = json.load(f)

            now_str = datetime.datetime.now().strftime("%H:%M %d/%m/%Y")
            updated_count = 0

            for path in sources:
                clean_path = f"./{path.replace('\\', '/').lstrip('./')}"
                found_file = False

                for item in list_data:
                    if item.get('path') == clean_path:
                        if 'docs' not in item or not isinstance(item['docs'], list):
                            item['docs'] = []
                        
                        doc_ref = {"cate":category,"name":doc_name}
                        if doc_ref not in item['docs']:
                            item['docs'].append(doc_ref)
                        
                        item['date'] = now_str
                        found_file = True
                        updated_count += 1
                        break
                
                if not found_file:
                    print(f"Warning: File '{path}' not found in list.json. Skipping.")

            if updated_count > 0:
                self._write_json(self.list_json_file, list_data)
                print(f"Success: Content written to '{filename}.{extension}' and {updated_count} files updated in list.json.")
            else:
                print("No matching files found in list.json to update.")
        else:
            print("Error: list.json not found. Cannot update file tracking.")


    def _eval(self):
        """Internal method to calculate documentation score"""
        if not self.list_json_file.exists():
            return 0, 0

        with open(self.list_json_file, 'r') as f:
            list_data = json.load(f)

        total_score = 0
        max_possible_score = 0
        now = datetime.datetime.now()

        for item in list_data:
            docs = item.get('docs', [])
            
            if any(d.get('cate') == 'untracked' for d in docs):
                continue
            
            max_possible_score += 5

            if not docs:
                total_score += 0
                continue

            date_str = item.get('date')
            try:
                date_part = date_str.split(' ')[1]
                last_update = datetime.datetime.strptime(date_part, "%d/%m/%Y")
                days_diff = (now - last_update).days

                if days_diff <= 3: score = 5
                elif days_diff <= 6: score = 4
                elif days_diff <= 10: score = 3
                elif days_diff <= 20: score = 2
                else: score = 1
                total_score += score
            except (IndexError, ValueError):
                total_score += 0

        return total_score, max_possible_score

    def evaluate(self):
        """Public method to print the documentation percentage and a color-coded bar."""
        score, max_score = self._eval()
        percentage = (score / max_score * 100) if max_score > 0 else 0
        
        print(f"\n--- SCP-100 Documentation Evaluation ---")
        print(f"Current Score: {score} / {max_score}")
        print(f"Documentation Freshness: {percentage:.2f}%") # get it? Cause pie

        PURPLE = "\033[95m"
        RED    = "\033[91m"
        ORANGE = "\033[33m"
        YELLOW = "\033[93m"
        GREEN  = "\033[92m"
        BLUE   = "\033[94m"
        RESET  = "\033[0m"

        if percentage < 20: color = PURPLE
        elif percentage < 40: color = RED
        elif percentage < 60: color = ORANGE
        elif percentage < 80: color = YELLOW
        elif percentage < 95: color = GREEN
        else: color = BLUE

        bar_length = 20
        filled_length = int(percentage / 100 * bar_length)
        bar = "█" * filled_length + "░" * (bar_length - filled_length)

        print(f"{color}[{bar}]{RESET}")
        print("----------------------------------------\n")

    def edit_category(self, name: str, desc: str="", example: str=""):
        """Edits an existing category's metadata in categories.json."""
        with open(self.categories_file, 'r') as f:
            categories = json.load(f)

        found = False
        for cat in categories:
            if cat['name'] == name:
                if desc != "":
                    cat['desc'] = desc
                if example != "":
                    cat['example'] = example
                found = True
                break
        if found:
            self._write_json(self.categories_file, categories)
            print(f"Category '{name}' updated.")
        else:
            print(f"Error: Category '{name}' not found.")

    def refresh(self):
        """refreshes the list.json"""
        self.load_ignore_rules() 
        
        if not self.list_json_file.exists():
            print("Error: list.json does not exist. Run initialise() first.")
            return

        with open(self.list_json_file, 'r') as f:
            list_data = json.load(f)

        existing_paths = set()
        for item in list_data:
            path = item.get('path', '').replace('\\', '/').lstrip('./')
            existing_paths.add(path)

        new_files_count = 0
        untracked_count = 0
        undocumented_count = 0
        now_str = datetime.datetime.now().strftime("%H:%M %d/%m/%Y")

        for file_path in self.root_dir.rglob('*'):
            
            if file_path.is_dir():
                continue

            if self.docs_dir in file_path.parents:
                continue

            rel_path_str = file_path.relative_to(self.root_dir).as_posix()
            clean_rel_path = rel_path_str

            if clean_rel_path in existing_paths:
                continue

            if self._is_ignored(file_path):
                docs = [{"cate": "untracked", "name": ""}]
                untracked_count += 1
            else:
                docs = []
                undocumented_count += 1

            list_data.append({
                "path": f"./{rel_path_str}",
                "date": now_str,
                "docs": docs
            })
            existing_paths.add(clean_rel_path)
            new_files_count += 1

        if new_files_count > 0:
            self._write_json(self.list_json_file, list_data)
            print(f"Refresh Complete:")
            print(f"  - {untracked_count} files added as [untracked] (Ignored)")
            print(f"  - {undocumented_count} files added as [] (Needs Documentation)")
            print(f"  - Total new entries: {new_files_count}")
        else:
            print("Refresh complete: No new files detected.")

    def track_file(self, path: str, docs: list, date: str = None):
        """
        Amends list.json by updating the docs and date for a specific file
        If the file doesn't exist in the list, it creates a new entry
        """
        if not self.list_json_file.exists():
            self._write_json(self.list_json_file, [])

        if date is None:
            now = datetime.datetime.now()
            date = now.strftime("%H:%M %d/%m/%Y")
        else:
            pass

        with open(self.list_json_file, 'r') as f:
            list_data = json.load(f)

        found = False
        for item in list_data:
            if item.get('path') == path:
                item['docs'] = docs
                item['date'] = date
                found = True
                print(f"Updated: {path} (Docs: {docs}, Date: {date})")
                break

        if not found:
            new_entry = {
                "path": path,
                "date": date,
                "docs": docs
            }
            list_data.append(new_entry)
            print(f"Tracked new file: {path} (Docs: {docs}, Date: {date})")

        self._write_json(self.list_json_file, list_data)

    def _write_json(self, file_path, data):
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=6)

    def _write_text(self, file_path, content):
        with open(file_path, 'w') as f:
            f.write(content)

    def _clear_docs(self):
        for root, dirs, files in os.walk(self.docs_dir, topdown=False):
            for name in files:
                os.remove(os.path.join(root, name))
            for name in dirs:
                os.rmdir(os.path.join(root, name))
