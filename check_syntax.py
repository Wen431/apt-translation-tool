#!/usr/bin/env python3
# -*- coding: utf-8 -*-

def check_syntax():
    print("检查服务器代码语法...")
    
    try:
        import ast
        with open('final_integrated_server.py', 'r', encoding='utf-8') as f:
            source = f.read()
        
        ast.parse(source)
        print("✅ 语法检查通过")
        return True
        
    except SyntaxError as e:
        print(f"❌ 语法错误: {e}")
        print(f"   行 {e.lineno}: {e.text}")
        return False
    except Exception as e:
        print(f"❌ 其他错误: {e}")
        return False

if __name__ == "__main__":
    check_syntax()