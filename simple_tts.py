#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===================================================================
簡化版讀稿機程式 - 使用系統內建的 TTS 語音合成引擎
===================================================================

程式功能:
- 支援 Windows SAPI 和 pyttsx3 兩種 TTS 引擎
- 優先使用 Windows SAPI (聲音品質較好)
- 自動偵測和設定中文語音
- 命令列介面，方便批次處理
- 完整的錯誤處理機制

作者: [您的名字]
建立日期: 2025-09-30
版本: 2.0 (SAPI 優先版)

使用方式:
    python simple_tts.py "要朗讀的文字內容"

依賴套件:
    - pyttsx3: 跨平台 TTS 引擎
    - pywin32: Windows SAPI 支援

注意事項:
- 需要在 Windows 環境下執行以使用 SAPI
- 建議在虛擬環境中運行
- 支援中文和英文語音合成
"""

# ==================== 模組導入區 ====================
import argparse  # 命令列參數解析
import sys       # 系統相關功能

# ==================== TTS 引擎模組檢測 ====================
# 嘗試導入 pyttsx3 (跨平台 TTS 引擎)
try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
    print("[DEBUG] pyttsx3 模組載入成功")
except ImportError:
    PYTTSX3_AVAILABLE = False
    print("[DEBUG] pyttsx3 模組不可用")

# 嘗試導入 Windows COM 客戶端 (用於 SAPI)
try:
    import win32com.client
    WIN32_AVAILABLE = True
    print("[DEBUG] win32com.client 模組載入成功")
except ImportError:
    WIN32_AVAILABLE = False
    print("[DEBUG] win32com.client 模組不可用")


# ==================== 主要 TTS 讀稿機類別 ====================
class SimpleTTSReader:
    """
    簡化版 TTS 讀稿機類別
    
    這個類別封裝了 TTS 功能，提供簡單易用的語音合成介面。
    支援多種 TTS 引擎，具有自動引擎選擇和錯誤處理功能。
    
    屬性:
        engine: 當前使用的 TTS 引擎物件
        engine_type: 引擎類型 ('sapi' 或 'pyttsx3')
    
    方法:
        speak(text): 將文字轉換為語音並播放
        _init_engine(): 私有方法，初始化 TTS 引擎
    """
    
    def __init__(self):
        """
        SimpleTTSReader 建構函式
        
        初始化 TTS 讀稿機物件，自動選擇最佳的 TTS 引擎。
        優先順序: Windows SAPI > pyttsx3
        
        屬性初始化:
            self.engine: TTS 引擎物件，初始為 None
        """
        self.engine = None  # TTS 引擎物件
        self._init_engine() # 呼叫引擎初始化方法
    
    def _init_engine(self):
        """
        初始化 TTS 引擎 (私有方法)
        
        按照優先順序嘗試初始化不同的 TTS 引擎:
        1. Windows SAPI - 聲音品質較好，支援多種語音
        2. pyttsx3 - 備用方案，跨平台相容性好
        
        如果所有引擎都無法初始化，self.engine 將保持為 None
        
        引擎特性比較:
        - Windows SAPI: 自然度高，支援多語音，僅限 Windows
        - pyttsx3: 機械感較強，跨平台，相容性好
        """
        print("=" * 50)
        print("正在初始化 TTS 引擎...")
        
        # ========== 第一優先：Windows SAPI ==========
        # Windows Speech API 提供較自然的語音合成
        if WIN32_AVAILABLE:
            try:
                # 建立 Windows SAPI 語音物件
                # SAPI.SpVoice 是 Windows 內建的語音合成 COM 元件
                self.engine = win32com.client.Dispatch("SAPI.SpVoice")
                
                # 獲取系統中所有可用的語音
                # GetVoices() 返回語音集合物件
                voices = self.engine.GetVoices()
                
                # 顯示引擎資訊
                print("✓ 使用 Windows SAPI TTS 引擎")
                print("  類型: Windows 系統內建語音合成")
                print("  特徵: 標準 Windows 語音，相對自然")
                print(f"  可用語音: {voices.Count} 個")
                
                # ========== 智慧語音選擇 ==========
                # 搜尋並設定中文語音，提升中文朗讀效果
                chinese_voice_found = False
                chinese_keywords = ['chinese', 'taiwan', 'hanhan', '中文', 'mandarin']
                
                for i in range(voices.Count):
                    voice = voices.Item(i)  # 獲取第 i 個語音
                    description = voice.GetDescription().lower()  # 取得語音描述並轉小寫
                    
                    # 檢查是否包含中文相關關鍵字
                    if any(keyword in description for keyword in chinese_keywords):
                        self.engine.Voice = voice  # 設定為當前語音
                        chinese_voice_found = True
                        print(f"  當前語音: {voice.GetDescription()}")
                        print("  ✓ 已自動選擇中文語音")
                        break
                
                # 如果沒找到中文語音，使用預設語音
                if not chinese_voice_found:
                    print(f"  當前語音: {self.engine.Voice.GetDescription()} (預設)")
                    print("  ⚠️  未找到中文語音，使用預設語音")
                    print("  💡 提示: 可考慮安裝中文語音包以獲得更好的效果")
                
                print("=" * 50)
                return  # SAPI 初始化成功，直接返回
                
            except Exception as e:
                print(f"❌ Windows SAPI 初始化失敗: {e}")
                print("   可能原因: COM 元件不可用或權限不足")
                print("   將嘗試使用備用引擎...")
        
        # ========== 第二優先：pyttsx3 備用方案 ==========
        # 如果 SAPI 不可用，嘗試使用 pyttsx3 跨平台引擎
        if PYTTSX3_AVAILABLE:
            try:
                # 初始化 pyttsx3 引擎
                # pyttsx3 是跨平台的 TTS 函式庫，相容性較好
                self.engine = pyttsx3.init()
                
                # ========== 引擎參數設定 ==========
                # 設定語速 (每分鐘字數，範圍通常是 50-300)
                self.engine.setProperty('rate', 150)
                
                # 設定音量 (0.0-1.0，1.0 為最大音量)
                self.engine.setProperty('volume', 0.9)
                
                # ========== 引擎資訊獲取 ==========
                # 獲取當前使用的語音 ID
                engine_name = self.engine.getProperty('voice')
                
                # 獲取所有可用語音列表
                voices = self.engine.getProperty('voices')
                
                # 顯示引擎資訊
                print("✓ 使用 pyttsx3 TTS 引擎 (備用方案)")
                print("  類型: 系統內建語音合成")
                print("  特徵: 機械感較強的合成語音")
                print(f"  語速: 150 字/分鐘")
                print(f"  音量: 90%")
                
                # ========== 語音資訊顯示 ==========
                if voices:
                    current_voice = None
                    # 尋找當前使用的語音物件
                    for voice in voices:
                        if voice.id == engine_name:
                            current_voice = voice
                            break
                    
                    if current_voice:
                        print(f"  當前語音: {current_voice.name}")
                        print(f"  支援語言: {current_voice.languages}")
                        print(f"  語音 ID: {current_voice.id[:50]}...")  # 顯示前50字元
                    else:
                        print(f"  當前語音: 未知 (ID: {engine_name[:30]}...)")
                else:
                    print("  ⚠️  無法獲取語音資訊")
                
                print("=" * 50)
                return  # pyttsx3 初始化成功，直接返回
                
            except Exception as e:
                print(f"❌ pyttsx3 初始化失敗: {e}")
                print("   可能原因: 套件損壞或系統 TTS 服務不可用")
        
        print("❌ 警告: 沒有可用的 TTS 引擎")
        print("=" * 50)
        self.engine = None
    
    def speak(self, text):
        """
        將文字轉換為語音並播放
        
        這是 TTS 讀稿機的核心方法，負責將輸入的文字轉換為語音輸出。
        支援多種 TTS 引擎，具有完整的錯誤處理機制。
        
        參數:
            text (str): 要轉換為語音的文字內容
                       支援中文、英文和混合文字
                       建議長度: 1-1000 字元
        
        返回:
            None
        
        拋出異常:
            無 (所有異常都在內部處理)
        
        使用範例:
            reader = SimpleTTSReader()
            reader.speak("你好，世界！")
            reader.speak("Hello, World!")
        """
        
        # ========== 輸入驗證 ==========
        # 檢查文字是否為空或只包含空白字元
        if not text.strip():
            print("⚠️  輸入文字為空或只包含空白字元")
            print("   請輸入有效的文字內容")
            return
        
        # 檢查 TTS 引擎是否已正確初始化
        if self.engine is None:
            print("❌ 錯誤: 沒有可用的 TTS 引擎")
            print("   請確認系統支援 TTS 功能或重新安裝相關套件")
            return
        
        # ========== 語音合成執行 ==========
        try:
            # 顯示朗讀資訊
            text_preview = text[:50] + "..." if len(text) > 50 else text
            print(f"🔊 正在朗讀: {text_preview}")
            print(f"   文字長度: {len(text)} 字元")
            
            # ========== 引擎類型判斷與執行 ==========
            # 優先檢查 Windows SAPI (方法名稱: Speak)
            if WIN32_AVAILABLE and hasattr(self.engine, 'Speak'):
                # Windows SAPI 語音合成
                # Speak() 方法是同步的，會等待朗讀完成才返回
                self.engine.Speak(text)
                print("✓ 朗讀完成 (Windows SAPI)")
                print("   引擎特色: 聲音自然，支援多種語音")
                
            elif PYTTSX3_AVAILABLE and hasattr(self.engine, 'say'):
                # pyttsx3 語音合成
                # say() 加入到佇列，runAndWait() 執行並等待完成
                self.engine.say(text)
                self.engine.runAndWait()  # 等待語音播放完成
                print("✓ 朗讀完成 (pyttsx3)")
                print("   引擎特色: 跨平台相容，機械感較強")
                
            else:
                # 引擎物件存在但不支援預期的方法
                print("❌ 錯誤: TTS 引擎不支援語音合成")
                print(f"   引擎物件類型: {type(self.engine)}")
                print(f"   可用方法: {[attr for attr in dir(self.engine) if not attr.startswith('_')][:5]}...")
                
        except Exception as e:
            # 捕獲並處理所有可能的異常
            print(f"❌ 語音生成失敗: {e}")
            print(f"   錯誤類型: {type(e).__name__}")
            print("   可能原因:")
            print("   - 系統音效裝置問題")
            print("   - TTS 服務暫時不可用")
            print("   - 文字內容包含不支援的字元")
            print("   - 記憶體不足")


# ==================== 主程式進入點 ====================
def main():
    """
    主函數 - 程式的進入點
    
    負責處理命令列參數、初始化 TTS 引擎、執行語音合成任務。
    包含完整的異常處理和使用者互動機制。
    
    返回值:
        int: 程式執行狀態碼
             0 - 成功執行
             1 - 執行過程中發生錯誤
    
    命令列用法:
        python simple_tts.py "要朗讀的文字"
        python simple_tts.py "Hello, 你好！"
    """
    
    # ========== 命令列參數設定 ==========
    # 建立參數解析器，提供豐富的使用說明
    parser = argparse.ArgumentParser(
        description="簡化版讀稿機程式 - 使用系統內建 TTS 語音合成",
        formatter_class=argparse.RawDescriptionHelpFormatter,  # 保持格式
        epilog="""
🔊 使用範例:
  python simple_tts.py "你好，歡迎使用讀稿機程式"
  python simple_tts.py "Hello World"
  python simple_tts.py "這是一個測試，包含中英文混合內容 Test"

📋 功能特色:
  ✓ 優先使用 Windows SAPI (聲音較自然)
  ✓ 自動備用 pyttsx3 引擎
  ✓ 智慧偵測中文語音
  ✓ 完整錯誤處理機制
  ✓ 支援中英文混合朗讀

🛠️  系統需求:
  - Windows 10/11 (建議)
  - Python 3.7+
  - pywin32 (Windows SAPI 支援)
  - pyttsx3 (備用引擎)
        """
    )
    
    # 定義必要的命令列參數
    parser.add_argument(
        "text",
        help="要轉換為語音的文字內容 (支援中文、英文及符號)",
        metavar="文字內容"  # 在幫助訊息中顯示的參數名稱
    )
    
    # 解析命令列參數
    args = parser.parse_args()
    
    # ========== 程式主要執行邏輯 ==========
    try:
        print("\n" + "=" * 60)
        print("🎤 簡化版 TTS 讀稿機程式啟動")
        print(f"📝 輸入文字: {args.text[:100]}{'...' if len(args.text) > 100 else ''}")
        print(f"📊 文字統計: {len(args.text)} 字元")
        print("=" * 60)
        
        # 初始化 TTS 讀稿機物件
        reader = SimpleTTSReader()
        
        # 執行語音轉換和播放
        reader.speak(args.text)
        
        print("\n" + "=" * 60)
        print("🎉 程式執行完成")
        print("=" * 60)
            
    except KeyboardInterrupt:
        # 處理使用者中斷 (Ctrl+C)
        print("\n" + "=" * 60)
        print("⚠️  程式被使用者中斷 (Ctrl+C)")
        print("🔄 正在清理資源...")
        print("👋 程式已安全結束")
        print("=" * 60)
        return 0  # 正常結束
        
    except Exception as e:
        # 處理其他未預期的異常
        print("\n" + "=" * 60)
        print(f"❌ 程式執行發生錯誤: {e}")
        print(f"🔍 錯誤類型: {type(e).__name__}")
        print("📞 如問題持續，請檢查:")
        print("   1. 系統音效裝置是否正常")
        print("   2. TTS 相關套件是否正確安裝")
        print("   3. 是否有足夠的系統權限")
        print("=" * 60)
        return 1  # 異常結束
    
    return 0  # 正常結束


# ==================== 程式執行進入點 ====================
if __name__ == "__main__":
    """
    程式直接執行時的進入點
    
    當此檔案被直接執行 (而非被匯入) 時，會執行 main() 函數。
    使用 exit() 確保程式以正確的狀態碼結束，便於批次處理和腳本整合。
    
    狀態碼說明:
        0: 程式正常執行完成
        1: 程式執行過程中發生錯誤
    """
    exit(main())
