#!/usr/bin/env python3
import ast

try:
    with open('app.py', 'r', encoding='utf-8') as f:
        source = f.read()
    
    ast.parse(source)
    print("✅ Syntax is valid!")
    print("🚀 You can now run: python app.py")
    
except SyntaxError as e:
    print(f"❌ Syntax Error at line {e.lineno}:")
    print(f"   {e.text}")
    print(f"   Error: {e.msg}")
except Exception as e:
    print(f"❌ Error: {e}")
