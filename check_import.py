#!/usr/bin/env python3
# -*- coding: utf-8 """

def check_import():
    print("检查模块导入...")
    
    try:
        from optimized_translation import OptimizedTranslator
        translator = OptimizedTranslator()
        print("✅ 翻译器导入成功")
        return True
    except Exception as e:
        print(f"❌ 翻译器导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    check_import()