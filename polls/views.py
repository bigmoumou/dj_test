import os
import csv
import google.generativeai as genai
from datetime import datetime
from django.shortcuts import render

# --- 1. 設定 API 與 全域變數 ---
# 提醒：真實專案中 API KEY 應該放在環境變數 (.env)，不要直接貼在程式碼裡
GOOGLE_API_KEY = "AIzaSyBhsxll1oJtWi-8YeHuKyqLkFKI6HxSIh0"
genai.configure(api_key=GOOGLE_API_KEY)
# 設定使用的模型 (建議用最新的 Flash 模型，速度快且免費額度夠測試用)
MODEL_NAME = "gemini-2.0-flash" 

# CSV 檔案路徑 (會自動建立在專案根目錄)
CSV_FILE_PATH = 'advisor_data.csv'

def index(request):   
    ai_advice = None # 用來放 AI 的回答
    
    # --- 2. 處理表單提交 (POST Request) ---
    if request.method == 'POST':
        courses = request.POST.get('courses') # 修過的課
        grades = request.POST.get('grades')   # 分數/成績
        
        if courses and grades:
            try:
                # Prompt Engineering
                prompt = f"""
                角色：你是一位專業的大學升學與職涯顧問。
                
                學生資料：
                - 已修習課程：{courses}
                - 成績與強項：{grades}
                
                請根據以上資訊，給予 3 個具體的升學或職涯建議，語氣要正向鼓勵：
                """
                model = genai.GenerativeModel(MODEL_NAME)
                response = model.generate_content(prompt)
                ai_advice = response.text
                
                # 寫入 CSV
                with open(CSV_FILE_PATH, mode='a', newline='', encoding='utf-8-sig') as file:
                    writer = csv.writer(file)
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    writer.writerow([timestamp, courses, grades, ai_advice])
                    
            except Exception as e:
                ai_advice = f"系統繁忙或發生錯誤: {str(e)}"

    # --- 3. 讀取歷史紀錄 ---
    history_data = []
    if os.path.exists(CSV_FILE_PATH):
        with open(CSV_FILE_PATH, mode='r', encoding='utf-8-sig') as file:
            reader = csv.reader(file)
            # 轉成 List 並反轉，讓最新的資料顯示在最上面
            history_data = list(reader)[::-1]

    # --- 4. 回傳 Context 到 Template ---
    context = {
        'advice': ai_advice,      # 這次 AI 的回答 (如果是剛送出的話)
        'history': history_data   # 過去所有的紀錄
    }
    
    return render(request, 'polls/index.html', context)
