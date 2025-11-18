#!/usr/bin/env python3
"""
Fix all fetch calls to use household headers
"""

import re

# Read the current app.js
with open('app.js', 'r') as f:
    content = f.read()

# Pattern to find fetch calls without headers or with just Content-Type
patterns = [
    # fetch(url) without any options
    (r'fetch\(`\$\{this\.API_URL\}([^`]+)`\)(?![,;])', 
     r'fetch(`${this.API_URL}\1`, {\n                    headers: this.getApiHeaders()\n                })'),
    
    # fetch with only Content-Type header
    (r"headers: \{ 'Content-Type': 'application/json' \}",
     r"headers: this.getApiHeaders()"),
     
    # fetch with method but no headers
    (r"(fetch\(`[^`]+`, \{\s*method: '[A-Z]+'\s*\})",
     r"\1, headers: this.getApiHeaders()}")
]

# Apply replacements
for pattern, replacement in patterns:
    content = re.sub(pattern, replacement, content)

# Write back
with open('app.js', 'w') as f:
    f.write(content)

print("Fixed all fetch calls to use household headers")