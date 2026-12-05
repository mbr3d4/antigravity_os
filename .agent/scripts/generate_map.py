import os

def generate_tree(startpath, output_file):
    exclude_dirs = {'.git', '.idea', '__pycache__', 'node_modules', '.agent'}
    exclude_files = {'.DS_Store'}
    
    with open(output_file, 'w') as f:
        f.write("# Project Map / Index\n\n")
        f.write("This file is an auto-generated index of the project structure to help the AI agent navigate quickly.\n\n")
        f.write("## Directory Structure\n\n")
        f.write("```text\n")
        
        for root, dirs, files in os.walk(startpath):
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            level = root.replace(startpath, '').count(os.sep)
            indent = ' ' * 4 * (level)
            f.write(f"{indent}{os.path.basename(root)}/\n")
            
            subindent = ' ' * 4 * (level + 1)
            for file in sorted(files):
                if file not in exclude_files:
                    f.write(f"{subindent}{file}\n")
        
        f.write("```\n")

if __name__ == "__main__":
    generate_tree('.', '.agent/PROJECT_MAP.md')
    print("✅ Project Map generated at .agent/PROJECT_MAP.md")
