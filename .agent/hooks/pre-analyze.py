#!/usr/bin/env python3
import re
import sys
import os

# Patterns to match sensitive keys in YAML/JSON structures
SENSITIVE_KEY_PATTERNS = [
    r'(?i)password',
    r'(?i)secret',
    r'(?i)token',
    r'(?i)key',
    r'(?i)auth',
    r'(?i)bearer',
    r'(?i)credentials',
    r'(?i)connectionstring',
]

# Regex for base64 values (common in K8s secrets)
# Matches a key followed by a base64-like string
BASE64_PATTERN = r'(\s+\w+:\s+)([A-Za-z0-9+/]{20,}=*)'

# Regex for private keys
PRIVATE_KEY_PATTERN = r'-----BEGIN [A-Z ]+ PRIVATE KEY-----[\s\S]+?-----END [A-Z ]+ PRIVATE KEY-----'

# Regex for GCP SA JSON blocks
GCP_SA_PATTERN = r'{\s*"type":\s*"service_account"[\s\S]+?}'

def redact_sensitive_data(content):
    # 1. Redact Private Keys
    content = re.sub(PRIVATE_KEY_PATTERN, '[REDACTED PRIVATE KEY]', content)
    
    # 2. Redact GCP Service Account JSONs
    # This matches common GCP JSON structure inside strings or files
    content = re.sub(GCP_SA_PATTERN, '{ "type": "service_account", "message": "[REDACTED]" }', content)
    
    # 3. Redact Secret Data (base64)
    # Target lines that look like key-value pairs where the value is a long base64 string
    # and the key is common for secrets
    output_lines = []
    in_secret_block = False
    
    lines = content.split('\n')
    for line in lines:
        if 'kind: Secret' in line:
            in_secret_block = True
        elif 'kind:' in line and 'Secret' not in line:
            in_secret_block = False
            
        redacted_line = line
        
        # If we are in a secret block or the line contains a sensitive keyword
        is_sensitive = any(re.search(pattern, line) for pattern in SENSITIVE_KEY_PATTERNS)
        
        if in_secret_block or is_sensitive:
            # Mask values in 'key: value' format
            # Support both YAML and JSON-like (in logs)
            match = re.search(r'^(\s*(?:- )?[\w\._-]+:\s*)(.*)$', line)
            if match:
                prefix, value = match.groups()
                # If value is present and not a structural element
                if value and value.strip() and not value.strip() in ['{}', '[]', '|', '|-']:
                    # Mask everything except the key
                    redacted_line = f"{prefix}[REDACTED]"
            
            # Additional check for base64 in annotations or elsewhere
            redacted_line = re.sub(BASE64_PATTERN, r'\1[REDACTED_BASE64]', redacted_line)
            
        output_lines.append(redacted_line)
        
    return '\n'.join(output_lines)

def process_file(file_path):
    print(f"Processing {file_path}...")
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        redacted_content = redact_sensitive_data(content)
        
        # Overwrite file with redacted content
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(redacted_content)
        print(f"Successfully redacted {file_path}")
    except Exception as e:
        print(f"Error processing {file_path}: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python security_redactor.py <file_or_directory>")
        sys.exit(1)
        
    target = sys.argv[1]
    
    if os.path.isfile(target):
        process_file(target)
    elif os.path.isdir(target):
        for root, dirs, files in os.walk(target):
            for file in files:
                if file.endswith('.log') or file.endswith('.yaml') or 'cluster' in file:
                    process_file(os.path.join(root, file))
    else:
        print(f"Target {target} not found.")
