import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import configparser
import csv
from datetime import datetime
import os
import threading
import re


class TestApp:
    def __init__(self, root):
        self.root = root
        self.root.title("DSP408-裸板量測程式")
        self.root.state('zoomed')  # 視窗最大化
        self.root.configure(bg='#f0f0f0')
        
        # 讀取配置檔案
        self.config = configparser.ConfigParser()
        self.load_config()
        
        # 儲存輸入欄位的字典
        self.entries = {}
        
        # Power LED 狀態 (初始為 FAIL)
        self.power_led_state = "FAIL"
        
        # RM LCM 狀態 (初始為 FAIL)
        self.rm_led_state = "FAIL"
        
        # BT LED 狀態 (初始為 FAIL)
        self.bt_led_state = "FAIL"
        
        # 創建 UI
        self.create_ui()
        
    def load_config(self):
        """載入配置檔案"""
        if os.path.exists('config.ini'):
            self.config.read('config.ini', encoding='utf-8')
        else:
            # 如果配置檔案不存在，創建預設配置
            for i in range(1, 5):
                section = f'OUT{i}'
                self.config[section] = {
                    'low_limit': '0.0',
                    'high_limit': '100.0'
                }
            with open('config.ini', 'w', encoding='utf-8') as configfile:
                self.config.write(configfile)
    
    def create_ui(self):
        """創建使用者介面"""
        # 先創建右側列表視圖
        self.create_result_list()
        
        # 左側主框架
        main_frame = tk.Frame(self.root, bg='#f0f0f0', padx=20, pady=20)
        main_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False)
        
        # 標題
        title_label = tk.Label(
            main_frame, 
            text="DSP408 裸版量測程式-V1.0", 
            font=('Arial', 18, 'bold'),
            bg='#f0f0f0',
            fg='#000000'
        )
        title_label.grid(row=0, column=0, columnspan=5, pady=(0, 20))
        
        # Power LED 控制區域
        power_led_frame = tk.Frame(main_frame, bg='#ffffff', relief=tk.RAISED, bd=2)
        power_led_frame.grid(row=1, column=0, columnspan=5, pady=(0, 15), sticky='ew')
        
        # Power LED 標籤
        self.power_led_label = tk.Label(
            power_led_frame,
            text="Power LED",
            font=('Arial', 12, 'bold'),
            bg='#ffffff',
            fg='#000000'
        )
        self.power_led_label.pack(side=tk.LEFT, padx=(10, 20), pady=8)
        
        # Power LED 狀態按鈕 (初始為 FAIL/白色)
        self.power_led_button = tk.Button(
            power_led_frame,
            text="FAIL",
            font=('Arial', 11, 'bold'),
            bg='#ffffff',
            fg='#000000',
            activebackground='#f0f0f0',
            activeforeground='#000000',
            padx=25,
            pady=5,
            relief=tk.RAISED,
            bd=2,
            command=self.toggle_power_led
        )
        self.power_led_button.pack(side=tk.LEFT, padx=5, pady=5)
        
        # Power LED 功能啟用 Checkbox
        self.power_led_enabled = tk.BooleanVar(value=True)  # 預設為啟用
        self.power_led_checkbox = tk.Checkbutton(
            power_led_frame,
            text="啟用測試功能",
            variable=self.power_led_enabled,
            font=('Arial', 10),
            bg='#ffffff',
            fg='#000000',
            activebackground='#ffffff',
            activeforeground='#000000',
            command=self.toggle_power_led_features
        )
        self.power_led_checkbox.pack(side=tk.LEFT, padx=(20, 10), pady=5)
        
        # RM LCM 控制區域
        rm_led_frame = tk.Frame(main_frame, bg='#ffffff', relief=tk.RAISED, bd=2)
        rm_led_frame.grid(row=2, column=0, columnspan=5, pady=(0, 15), sticky='ew')
        
        # RM LCM 標籤
        rm_led_label = tk.Label(
            rm_led_frame,
            text="RM LCM",
            font=('Arial', 12, 'bold'),
            bg='#ffffff',
            fg='#000000'
        )
        rm_led_label.pack(side=tk.LEFT, padx=(10, 20), pady=8)
        
        # RM LCM 狀態按鈕 (初始為禁用/灰色)
        self.rm_led_button = tk.Button(
            rm_led_frame,
            text="FAIL",
            font=('Arial', 11, 'bold'),
            bg='#e0e0e0',
            fg='#999999',
            activebackground='#e0e0e0',
            activeforeground='#999999',
            padx=25,
            pady=5,
            relief=tk.RAISED,
            bd=2,
            state='disabled',
            command=self.toggle_rm_led
        )
        self.rm_led_button.pack(side=tk.LEFT, padx=5, pady=5)
        
        # RM 序號啟用 Checkbox
        self.rm_sn_enabled = tk.BooleanVar(value=False)  # 預設為不啟用
        self.rm_sn_checkbox = tk.Checkbutton(
            rm_led_frame,
            text="啟用 RM 序號",
            variable=self.rm_sn_enabled,
            font=('Arial', 10),
            bg='#ffffff',
            fg='#000000',
            activebackground='#ffffff',
            activeforeground='#000000',
            command=self.toggle_rm_sn_field
        )
        self.rm_sn_checkbox.pack(side=tk.LEFT, padx=(20, 10), pady=5)
        
        # BT LED 控制區域
        self.bt_led_frame = tk.Frame(main_frame, bg='#ffffff', relief=tk.RAISED, bd=2)
        self.bt_led_frame.grid(row=3, column=0, columnspan=5, pady=(0, 15), sticky='ew')
        
        # BT LED 標籤
        bt_led_label = tk.Label(
            self.bt_led_frame,
            text="BT LED",
            font=('Arial', 12, 'bold'),
            bg='#ffffff',
            fg='#000000'
        )
        bt_led_label.pack(side=tk.LEFT, padx=(10, 20), pady=8)
        
        # BT LED 狀態按鈕 (初始為 FAIL/白色)
        self.bt_led_button = tk.Button(
            self.bt_led_frame,
            text="FAIL",
            font=('Arial', 11, 'bold'),
            bg='#ffffff',
            fg='#000000',
            activebackground='#f0f0f0',
            activeforeground='#000000',
            padx=25,
            pady=5,
            relief=tk.RAISED,
            bd=2,
            command=self.toggle_bt_led
        )
        self.bt_led_button.pack(side=tk.LEFT, padx=5, pady=5)
        
        # 序列號輸入
        self.sn_label = tk.Label(
            main_frame, 
            text="PRE-序號:", 
            font=('Arial', 12),
            bg='#f0f0f0',
            fg='#000000'
        )
        self.sn_label.grid(row=4, column=0, sticky='e', padx=(0, 10), pady=5)
        
        self.sn_entry = tk.Entry(
            main_frame, 
            font=('Arial', 12),
            bg='#ffffff',
            fg='#000000',
            insertbackground='#000000',
            width=30
        )
        self.sn_entry.grid(row=4, column=1, columnspan=4, sticky='w', pady=5)
        
        # RM 序號輸入
        self.rm_sn_label = tk.Label(
            main_frame, 
            text="RM-序號:", 
            font=('Arial', 12),
            bg='#f0f0f0',
            fg='#999999',  # 初始為灰色(禁用狀態)
            state='disabled'
        )
        self.rm_sn_label.grid(row=5, column=0, sticky='e', padx=(0, 10), pady=5)
        
        self.rm_sn_entry = tk.Entry(
            main_frame, 
            font=('Arial', 12),
            bg='#e0e0e0',  # 初始為灰色背景(禁用狀態)
            fg='#999999',
            insertbackground='#999999',
            width=30,
            state='disabled'  # 初始為禁用狀態
        )
        self.rm_sn_entry.grid(row=5, column=1, columnspan=4, sticky='w', pady=5)
        
        # OUT1 ~ OUT4 輸入欄位 (L / R)
        self.out_labels = {}  # 保存 OUT 標籤引用
        for i in range(1, 5):
            row = i + 5
            
            # 輸出通道標籤
            label = tk.Label(
                main_frame,
                text=f"OUT{i}:",
                font=('Arial', 12, 'bold'),
                bg='#f0f0f0',
                fg='#000000'
            )
            label.grid(row=row, column=0, sticky='e', padx=(0, 10), pady=5)
            self.out_labels[f'OUT{i}'] = label
            
            # L 標籤
            l_label = tk.Label(
                main_frame,
                text="L",
                font=('Arial', 12),
                bg='#f0f0f0',
                fg='#000000'
            )
            l_label.grid(row=row, column=1, sticky='e', padx=(5, 2))
            self.out_labels[f'OUT{i}_L_label'] = l_label
            
            # L 輸入欄位
            l_entry = tk.Entry(
                main_frame,
                font=('Arial', 12),
                bg='#ffffff',
                fg='#000000',
                insertbackground='#000000',
                width=12
            )
            l_entry.grid(row=row, column=2, sticky='w', pady=5)
            l_entry.bind('<KeyRelease>', lambda e, idx=i, side='L': self.validate_value(idx, side))
            self.entries[f'OUT{i}_L'] = l_entry
            
            # R 標籤
            r_label = tk.Label(
                main_frame,
                text="R",
                font=('Arial', 12),
                bg='#f0f0f0',
                fg='#000000'
            )
            r_label.grid(row=row, column=3, sticky='e', padx=(10, 2))
            self.out_labels[f'OUT{i}_R_label'] = r_label
            
            # R 輸入欄位
            r_entry = tk.Entry(
                main_frame,
                font=('Arial', 12),
                bg='#ffffff',
                fg='#000000',
                insertbackground='#000000',
                width=12
            )
            r_entry.grid(row=row, column=4, sticky='w', pady=5)
            r_entry.bind('<KeyRelease>', lambda e, idx=i, side='R': self.validate_value(idx, side))
            self.entries[f'OUT{i}_R'] = r_entry
        
        # Measured 按鈕（移到 OUT4 下方）
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.grid(row=10, column=0, columnspan=5, pady=(10, 0), sticky='w')
        
        self.measured_button = tk.Button(
            button_frame,
            text="紀錄測量值",
            font=('Arial', 12, 'bold'),
            bg='#4CAF50',
            fg='#000000',
            activebackground='#45a049',
            activeforeground='#ffffff',
            padx=30,
            pady=10,
            relief=tk.RAISED,
            bd=3,
            command=self.save_measurement
        )
        self.measured_button.pack()
        
        # CSV 檔案名稱標籤
        today = datetime.now().strftime('%Y%m%d')
        csv_filename = f'Measure_{today}.csv'
        
        self.filename_label = tk.Label(
            main_frame,
            text=f"保存檔案: {csv_filename}",
            font=('Arial', 10),
            bg='#f0f0f0',
            fg='#666666'
        )
        self.filename_label.grid(row=11, column=0, columnspan=5, pady=(10, 0))
        
        # 載入現有的 CSV 數據
        self.load_csv_data()
    
    def create_result_list(self):
        """創建右側測量結果列表"""
        # 右側框架
        right_frame = tk.Frame(self.root, bg='#f0f0f0', padx=10, pady=20)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # 列表標題
        list_title = tk.Label(
            right_frame,
            text="測量記錄",
            font=('Arial', 14, 'bold'),
            bg='#f0f0f0',
            fg='#000000'
        )
        list_title.pack(pady=(0, 10))
        
        # 創建 Treeview 和滾動條
        tree_frame = tk.Frame(right_frame, bg='#f0f0f0')
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # 垂直滾動條
        scrollbar = tk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview
        columns = ['時間', '序列號', 'RM 序號', 'Power LED', 'RM LCM', 'BT LED']
        for i in range(1, 5):
            columns.append(f'OUT{i}_L')
            columns.append(f'OUT{i}_R')
        columns.append('結果')
        
        self.result_tree = ttk.Treeview(
            tree_frame,
            columns=tuple(columns),
            show='headings',
            yscrollcommand=scrollbar.set,
            height=12
        )
        
        # 設定欄位標題和寬度
        self.result_tree.heading('時間', text='時間')
        self.result_tree.column('時間', width=130, anchor='center')
        
        self.result_tree.heading('序列號', text='序列號')
        self.result_tree.column('序列號', width=100, anchor='center')
        
        self.result_tree.heading('RM 序號', text='RM 序號')
        self.result_tree.column('RM 序號', width=100, anchor='center')
        
        self.result_tree.heading('Power LED', text='Power LED')
        self.result_tree.column('Power LED', width=80, anchor='center')
        
        self.result_tree.heading('RM LCM', text='RM LCM')
        self.result_tree.column('RM LCM', width=80, anchor='center')
        
        self.result_tree.heading('BT LED', text='BT LED')
        self.result_tree.column('BT LED', width=80, anchor='center')
        
        for i in range(1, 5):
            for side in ['L', 'R']:
                col = f'OUT{i}_{side}'
                self.result_tree.heading(col, text=f'O{i}_{side}')
                self.result_tree.column(col, width=45, anchor='center')
        
        self.result_tree.heading('結果', text='結果')
        self.result_tree.column('結果', width=60, anchor='center')
        
        # 設定樣式
        style = ttk.Style()
        style.configure("Treeview", rowheight=25)
        style.configure("Treeview.Heading", font=('Arial', 10, 'bold'))
        
        self.result_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.result_tree.yview)
        
        # CSV 搜索功能區域
        search_frame = tk.Frame(right_frame, bg='#f0f0f0', pady=10)
        search_frame.pack(fill=tk.X, padx=5)
        
        # 搜索區域標題
        search_title = tk.Label(
            search_frame,
            text="序列號範圍搜索",
            font=('Arial', 12, 'bold'),
            bg='#f0f0f0',
            fg='#000000'
        )
        search_title.grid(row=0, column=0, columnspan=4, pady=(0, 10), sticky='w')
        
        # CSV 文件選擇
        csv_label = tk.Label(
            search_frame,
            text="CSV檔案:",
            font=('Arial', 10),
            bg='#f0f0f0',
            fg='#000000'
        )
        csv_label.grid(row=1, column=0, sticky='e', padx=(0, 5))
        
        self.csv_path_var = tk.StringVar()
        csv_path_entry = tk.Entry(
            search_frame,
            textvariable=self.csv_path_var,
            font=('Arial', 9),
            bg='#ffffff',
            fg='#000000',
            width=30,
            state='readonly'
        )
        csv_path_entry.grid(row=1, column=1, columnspan=2, sticky='ew', padx=5)
        
        browse_button = tk.Button(
            search_frame,
            text="瀏覽...",
            font=('Arial', 12),
            bg='#2196F3',
            fg='#000000',
            activebackground='#1976D2',
            activeforeground='#000000',
            padx=10,
            pady=3,
            command=self.browse_csv_file
        )
        browse_button.grid(row=1, column=3, padx=(5, 0))
        
        # 範圍起始
        start_label = tk.Label(
            search_frame,
            text="起始序號:",
            font=('Arial', 10),
            bg='#f0f0f0',
            fg='#000000'
        )
        start_label.grid(row=2, column=0, sticky='e', padx=(0, 5), pady=(5, 0))
        
        self.range_start_entry = tk.Entry(
            search_frame,
            font=('Arial', 10),
            bg='#ffffff',
            fg='#000000',
            width=20
        )
        self.range_start_entry.grid(row=2, column=1, sticky='w', padx=5, pady=(5, 0))
        
        # 範圍結束（移到起始序號下方）
        end_label = tk.Label(
            search_frame,
            text="結束序號:",
            font=('Arial', 10),
            bg='#f0f0f0',
            fg='#000000'
        )
        end_label.grid(row=3, column=0, sticky='e', padx=(0, 5), pady=(5, 0))
        
        self.range_end_entry = tk.Entry(
            search_frame,
            font=('Arial', 10),
            bg='#ffffff',
            fg='#000000',
            width=20
        )
        self.range_end_entry.grid(row=3, column=1, sticky='w', padx=5, pady=(5, 0))
        
        # 搜索按鈕（在結束序號同一行）
        search_button = tk.Button(
            search_frame,
            text="搜索",
            font=('Arial', 12, 'bold'),
            bg='#FF9800',
            fg='#000000',
            activebackground='#F57C00',
            activeforeground='#ffffff',
            padx=20,
            pady=5,
            command=self.search_serial_numbers
        )
        search_button.grid(row=3, column=2, padx=(10, 0), pady=(5, 0))
        
        self.is_searching = False # 搜尋狀態
        
        # 搜索結果顯示區域
        result_display_frame = tk.Frame(search_frame, bg='#ffffff', relief=tk.SUNKEN, bd=2)
        result_display_frame.grid(row=4, column=0, columnspan=4, sticky='ew', pady=(10, 0))
        
        # 結果文字區域（帶滾動條）
        result_scroll = tk.Scrollbar(result_display_frame)
        result_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.result_text = tk.Text(
            result_display_frame,
            font=('Arial', 9),
            bg='#ffffff',
            fg='#000000',
            height=8,
            wrap=tk.WORD,
            yscrollcommand=result_scroll.set
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)
        result_scroll.config(command=self.result_text.yview)
        
        # 設定列的權重以支持自適應寬度
        search_frame.columnconfigure(1, weight=1)
        search_frame.columnconfigure(2, weight=0)
    
    def load_csv_data(self):
        """載入現有的 CSV 數據到列表"""
        today = datetime.now().strftime('%Y%m%d')
        csv_filename = f'measure_{today}.csv'
        
        if not os.path.exists(csv_filename):
            return
        
        try:
            with open(csv_filename, 'r', newline='', encoding='utf-8-sig') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    values_list = [
                        row.get('時間', ''),
                        row.get('序列號', ''),
                        row.get('RM 序號', ''),
                        row.get('Power LED', ''),
                        row.get('RM LCM', ''),
                        row.get('BT LED', '')
                    ]
                    for i in range(1, 5):
                        values_list.append(row.get(f'OUT{i}_L', ''))
                        values_list.append(row.get(f'OUT{i}_R', ''))
                    values_list.append(row.get('結果', ''))
                    
                    values = tuple(values_list)
                    # 根據結果設定標籤顏色
                    tag = 'pass' if row.get('結果', '') == 'PASS' else 'fail'
                    self.result_tree.insert('', 'end', values=values, tags=(tag,))
            
            # 設定標籤顏色
            self.result_tree.tag_configure('pass', foreground='#009900')
            self.result_tree.tag_configure('fail', foreground='#cc0000')
            
        except Exception as e:
            print(f"載入 CSV 數據時發生錯誤: {e}")
    
    def add_result_to_list(self, timestamp, serial_number, rm_serial_number, power_led_state, rm_led_state, bt_led_state, values, result):
        """添加測量結果到列表"""
        row_values_list = [
            timestamp,
            serial_number,
            rm_serial_number,
            power_led_state,
            rm_led_state,
            bt_led_state
        ]
        for i in range(1, 5):
            row_values_list.append(values[f'OUT{i}_L'])
            row_values_list.append(values[f'OUT{i}_R'])
        row_values_list.append(result)
        
        row_values = tuple(row_values_list)
        tag = 'pass' if result == 'PASS' else 'fail'
        self.result_tree.insert('', 'end', values=row_values, tags=(tag,))
        
        # 自動滾動到最新項目
        self.result_tree.see(self.result_tree.get_children()[-1])
    
    def validate_value(self, output_index, side):
        """驗證輸入值並設定顏色"""
        output_section = f'OUT{output_index}'
        entry_key = f'OUT{output_index}_{side}'
        entry = self.entries[entry_key]
        value_str = entry.get().strip()
        
        if not value_str:
            entry.config(fg='#000000')
            return
        
        try:
            value = float(value_str)
            low_limit = float(self.config[output_section]['low_limit'])
            high_limit = float(self.config[output_section]['high_limit'])
            
            if value < low_limit:
                entry.config(fg='#0066cc')  # 藍色
            elif value > high_limit:
                entry.config(fg='#cc0000')  # 紅色
            else:
                entry.config(fg='#009900')  # 綠色（正常範圍）
        except (ValueError, KeyError):
            entry.config(fg='#000000')  # 無效輸入，恢復黑色
    
    def check_pass_fail(self):
        """檢查所有測量值是否通過"""
        # 1. 檢查 Power LED 相關 (如果已勾選)
        if self.power_led_enabled.get():
            # 檢查 Power LED 按鈕狀態
            if self.power_led_state == "FAIL":
                return 'FAIL'
            # 檢查 BT LED 按鈕狀態
            if self.bt_led_state == "FAIL":
                return 'FAIL'
            
            # 檢查 OUT 數值
            for i in range(1, 5):
                output_section = f'OUT{i}'
                for side in ['L', 'R']:
                    entry_key = f'OUT{i}_{side}'
                    entry = self.entries[entry_key]
                    value_str = entry.get().strip()
                    
                    if not value_str:
                        return 'FAIL'
                    
                    try:
                        value = float(value_str)
                        low_limit = float(self.config[output_section]['low_limit'])
                        high_limit = float(self.config[output_section]['high_limit'])
                        
                        if value < low_limit or value > high_limit:
                            return 'FAIL'
                    except (ValueError, KeyError):
                        return 'FAIL'
        
        # 2. 檢查 RM LCM 相關 (如果已勾選)
        if self.rm_sn_enabled.get():
            # 檢查 RM LCM 按鈕狀態
            if self.rm_led_state == "FAIL":
                return 'FAIL'
        
        return 'PASS'
    
    def save_measurement(self):
        """保存測量數據到 CSV 檔案"""
        # 檢查序列號邏輯
        # 如果 Power LED 未勾選但 RM LCM 已勾選,使用 RM 序號作為主序號
        if not self.power_led_enabled.get() and self.rm_sn_enabled.get():
            # Power LED 未勾選,RM LCM 已勾選:使用 RM 序號作為主序號
            rm_serial_number = self.rm_sn_entry.get().strip()
            if not rm_serial_number:
                messagebox.showwarning("警告", "請輸入 RM 序號!")
                return
            serial_number = rm_serial_number  # 將 RM 序號作為主序號
        else:
            # 正常情況:檢查 PRE 序號
            serial_number = self.sn_entry.get().strip()
            if not serial_number:
                messagebox.showwarning("警告", "請輸入序列號!")
                return
                
            # 檢查 RM 序列號 (只在啟用時檢查)
            if self.rm_sn_enabled.get():
                rm_serial_number = self.rm_sn_entry.get().strip()
                if not rm_serial_number:
                    messagebox.showwarning("警告", "請輸入 RM 序號!")
                    return
            else:
                rm_serial_number = ""  # 如果未啟用,使用空字串
        
        # 檢查所有 OUT 值
        values = {}
        if self.power_led_enabled.get():
            # Power LED 已勾選:正常檢查 OUT 值
            for i in range(1, 5):
                output_section = f'OUT{i}'
                for side in ['L', 'R']:
                    entry_key = f'OUT{i}_{side}'
                    value_str = self.entries[entry_key].get().strip()
                    if not value_str:
                        messagebox.showwarning("警告", f"請輸入 {output_section} {side} 的值!")
                        return
                    try:
                        values[entry_key] = float(value_str)
                    except ValueError:
                        messagebox.showwarning("警告", f"{output_section} {side} 的值無效!")
                        return
        else:
            # Power LED 未勾選:不檢查 OUT 值,設為 "-"
            for i in range(1, 5):
                for side in ['L', 'R']:
                    entry_key = f'OUT{i}_{side}'
                    values[entry_key] = "-"
        
        # 判斷 PASS/FAIL
        result = self.check_pass_fail()
        
        # 生成 CSV 檔案名稱（使用今天的日期時間）
        today = datetime.now().strftime('%Y%m%d')
        csv_filename = f'measure_{today}.csv'
        
        # 檢查檔案是否存在，決定是否寫入標題
        file_exists = os.path.exists(csv_filename)
        
        try:
            # 寫入 CSV
            with open(csv_filename, 'a', newline='', encoding='utf-8-sig') as csvfile:
                out_fields = []
                for i in range(1, 5):
                    out_fields.append(f'OUT{i}_L')
                    out_fields.append(f'OUT{i}_R')
                fieldnames = ['時間', '序列號', 'RM 序號', 'Power LED', 'RM LCM', 'BT LED'] + out_fields + ['結果']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                if not file_exists:
                    writer.writeheader()
                
                # 根據功能啟用狀態準備 LED 狀態數據
                save_power_led = self.power_led_state if self.power_led_enabled.get() else "-"
                save_bt_led = self.bt_led_state if self.power_led_enabled.get() else "-"  # BT 跟隨 Power LED
                save_rm_led = self.rm_led_state if self.rm_sn_enabled.get() else "-"
                
                row_data = {
                    '時間': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    '序列號': serial_number,
                    'RM 序號': rm_serial_number,
                    'Power LED': save_power_led,
                    'RM LCM': save_rm_led,
                    'BT LED': save_bt_led,
                    **values,
                    '結果': result
                }
                writer.writerow(row_data)
            
            # 更新檔案名稱標籤
            self.filename_label.config(text=f"保存檔案: {csv_filename}")
            
            # 添加到列表視圖
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            self.add_result_to_list(timestamp, serial_number, rm_serial_number, 
                                    save_power_led, save_rm_led, save_bt_led, 
                                    values, result)
            
            # 顯示成功訊息
            messagebox.showinfo("成功", f"測量數據已保存到 {csv_filename}\n結果: {result}")
            
            # 清空輸入欄位
            self.clear_fields()
            
        except PermissionError:
            # 檔案被其他程式開啟時的錯誤處理
            messagebox.showerror(
                "錯誤", 
                f"無法保存到 {csv_filename}\n\n"
                f"檔案可能正被其他程式（如 Excel）開啟。\n"
                f"請關閉該檔案後再試一次。"
            )
        except Exception as e:
            # 其他未預期的錯誤
            messagebox.showerror(
                "錯誤", 
                f"保存數據時發生錯誤：\n{str(e)}"
            )
    
    def clear_fields(self):
        """清空所有輸入欄位"""
        self.sn_entry.delete(0, tk.END)
        self.rm_sn_entry.delete(0, tk.END)
        for entry in self.entries.values():
            entry.delete(0, tk.END)
            entry.config(fg='#000000')
        
        # 重置三個 LED 按鈕為 FAIL 狀態和白色背景
        self.power_led_state = "FAIL"
        self.power_led_button.config(text="FAIL", bg='#ffffff', fg='#000000')
        
        self.rm_led_state = "FAIL"
        self.rm_led_button.config(text="FAIL", bg='#ffffff', fg='#000000')
        
        self.bt_led_state = "FAIL"
        self.bt_led_button.config(text="FAIL", bg='#ffffff', fg='#000000')
    
    def browse_csv_file(self):
        """瀏覽並選擇 CSV 文件"""
        filename = filedialog.askopenfilename(
            title="選擇 CSV 文件",
            filetypes=[("CSV 文件", "*.csv"), ("所有文件", "*.*")],
            initialdir=os.getcwd()
        )
        if filename:
            self.csv_path_var.set(filename)
    
    def search_serial_numbers(self):
        """搜索序列號範圍並顯示結果"""
        if self.is_searching:
            return
            
        # 檢查是否選擇了 CSV 文件
        csv_file = self.csv_path_var.get()
        if not csv_file:
            messagebox.showwarning("警告", "請先選擇 CSV 文件！")
            return
        
        # 檢查文件是否存在
        if not os.path.exists(csv_file):
            messagebox.showerror("錯誤", "選擇的 CSV 文件不存在！")
            return
        
        # 獲取範圍起始和結束
        range_start = self.range_start_entry.get().strip()
        range_end = self.range_end_entry.get().strip()
        
        if not range_start or not range_end:
            messagebox.showwarning("警告", "請輸入起始序號和結束序號！")
            return
        
        # 顯示正在搜索中
        self.result_text.delete('1.0', tk.END)
        self.result_text.insert('1.0', "正在搜索中，請稍候...\n")
        self.is_searching = True
        
        # 啟動背景執行緒進行搜尋
        thread = threading.Thread(
            target=self._search_worker, 
            args=(csv_file, range_start, range_end),
            daemon=True
        )
        thread.start()

    def _search_worker(self, csv_file, range_start, range_end):
        """背景搜尋工作執行緒"""
        try:
            # 讀取 CSV 文件中的序列號和結果
            serial_data_map = {} # SN -> Result
            
            with open(csv_file, 'r', newline='', encoding='utf-8-sig') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    sn = row.get('序列號', '').strip()
                    if sn:
                        # 如果有重複的序列號，保留最後一個結果
                        serial_data_map[sn] = row.get('結果', '').strip().upper()
            
            # 生成範圍內的序列號列表
            expected_serials = self.generate_serial_range(range_start, range_end)
            
            if expected_serials is None:
                self.root.after(0, lambda: self._on_search_error("無法生成序列號範圍，請檢查輸入格式！"))
                return
            
            if len(expected_serials) > 50000:
                self.root.after(0, lambda: self._on_search_error("搜索範圍過大 (上限 50,000)，請縮小範圍！"))
                return
            
            # 統計範圍內的數據
            missing_serials = []
            pass_count = 0
            fail_count = 0
            found_count = 0
            
            for sn in expected_serials:
                if sn in serial_data_map:
                    found_count += 1
                    result = serial_data_map[sn]
                    if result == 'PASS':
                        pass_count += 1
                    elif result == 'FAIL':
                        fail_count += 1
                else:
                    missing_serials.append(sn)
            
            # 準備顯示結果
            total_expected = len(expected_serials)
            
            results = {
                'csv_file': csv_file,
                'range_start': range_start,
                'range_end': range_end,
                'total_expected': total_expected,
                'total_found': found_count,
                'pass_count': pass_count,
                'fail_count': fail_count,
                'missing_serials': missing_serials
            }
            
            # 回到主執行緒顯示結果
            self.root.after(0, lambda: self._display_search_results(results))
            
        except Exception as e:
            self.root.after(0, lambda: self._on_search_error(f"搜索時發生錯誤：\n{str(e)}"))
        finally:
            self.is_searching = False

    def _on_search_error(self, message):
        """在主執行緒處理錯誤"""
        self.is_searching = False
        self.result_text.delete('1.0', tk.END)
        messagebox.showerror("錯誤", message)

    def _display_search_results(self, results):
        """在主執行緒顯示搜尋結果"""
        self.result_text.delete('1.0', tk.END)
        
        csv_basename = os.path.basename(results['csv_file'])
        
        # 使用列表 joined 方式構建大字符串，效率更高
        lines = [
            f"=== 搜索結果 ===",
            f"CSV 文件: {csv_basename}",
            f"搜索範圍: {results['range_start']} ~ {results['range_end']}",
            "",
            f"總預期數量: {results['total_expected']}",
            f"總找到數量: {results['total_found']}",
            f"總 OK 數量: {results['pass_count']}",
            f"總 FAIL 數量: {results['fail_count']}",
            f"缺失數量: {len(results['missing_serials'])}",
            ""
        ]
        
        if results['missing_serials']:
            lines.append("=== 缺失的序列號 ===")
            # 限制顯示數量，避免 UI 凍結
            max_display = 1000
            for i, sn in enumerate(results['missing_serials']):
                if i >= max_display:
                    lines.append(f"  ... 還有 {len(results['missing_serials']) - max_display} 個未列出")
                    break
                lines.append(f"  • {sn}")
        else:
            lines.append("✓ 所有序列號都已找到！")
            
        final_text = "\n".join(lines)
        self.result_text.insert('1.0', final_text)
        
        # 自動保存結果
        self.save_search_result(
            results['csv_file'], 
            results['range_start'], 
            results['range_end'], 
            results['total_expected'], 
            results['total_found'], 
            results['pass_count'], 
            results['fail_count'], 
            results['missing_serials']
        )
    
    def save_search_result(self, csv_file, range_start, range_end, total_expected, 
                          total_found, pass_count, fail_count, missing_serials):
        """保存搜索結果到 CSV 文件"""
        try:
            # 生成結果文件名：result_日期時間.csv
            now = datetime.now()
            result_filename = f"result_{now.strftime('%Y%m%d_%H%M%S')}.csv"
            
            # 寫入 CSV 文件
            with open(result_filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
                writer = csv.writer(csvfile)
                
                # 寫入標題信息
                writer.writerow(['搜索結果報告'])
                writer.writerow(['生成時間', now.strftime('%Y-%m-%d %H:%M:%S')])
                writer.writerow(['來源文件', os.path.basename(csv_file)])
                writer.writerow(['搜索範圍', f'{range_start} ~ {range_end}'])
                writer.writerow([])
                
                # 寫入統計信息
                writer.writerow(['統計項目', '數量'])
                writer.writerow(['總預期數量', total_expected])
                writer.writerow(['總找到數量', total_found])
                writer.writerow(['總 OK 數量', pass_count])
                writer.writerow(['總 FAIL 數量', fail_count])
                writer.writerow(['缺失數量', len(missing_serials)])
                writer.writerow([])
                
                # 寫入缺失的序列號
                if missing_serials:
                    writer.writerow(['缺失的序列號'])
                    for sn in missing_serials:
                        writer.writerow([sn])
                else:
                    writer.writerow(['所有序列號都已找到'])
            
            # 在結果文字區域添加保存信息
            self.result_text.insert(tk.END, f"\n✓ 結果已保存到: {result_filename}\n")
            
        except Exception as e:
            messagebox.showerror("錯誤", f"保存搜索結果時發生錯誤：\n{str(e)}")
    
    def generate_serial_range(self, start, end):
        """生成序列號範圍"""
        try:
            # 嘗試作為純數字處理
            start_num = int(start)
            end_num = int(end)
            
            if start_num > end_num:
                messagebox.showwarning("警告", "起始序號不能大於結束序號！")
                return None
            
            # 保持原始字符串的前綴和位數
            # 例如：如果輸入 "0001"，則保持 4 位數格式
            if start.isdigit() and end.isdigit():
                width = len(start)  # 使用起始序號的位數
                count = end_num - start_num + 1
                if count > 50000:
                    return None
                return [str(i).zfill(width) for i in range(start_num, end_num + 1)]
            else:
                count = end_num - start_num + 1
                if count > 50000:
                    return None
                return [str(i) for i in range(start_num, end_num + 1)]
                
        except ValueError:
            # 如果不是純數字，嘗試提取數字部分
            # 例如：SN0001 到 SN0100
            
            start_match = re.match(r'([^\d]*)(\d+)', start)
            end_match = re.match(r'([^\d]*)(\d+)', end)
            
            if start_match and end_match:
                start_prefix = start_match.group(1)
                end_prefix = end_match.group(1)
                
                if start_prefix != end_prefix:
                    messagebox.showwarning("警告", "起始和結束序號的前綴不一致！")
                    return None
                
                start_num = int(start_match.group(2))
                end_num = int(end_match.group(2))
                
                if start_num > end_num:
                    messagebox.showwarning("警告", "起始序號不能大於結束序號！")
                    return None
                
                width = len(start_match.group(2))
                count = end_num - start_num + 1
                if count > 50000:
                    return None
                    
                return [f"{start_prefix}{str(i).zfill(width)}" for i in range(start_num, end_num + 1)]
            
            return None


    def toggle_power_led(self):
        """切換 Power LED 狀態"""
        if self.power_led_state == "FAIL":
            # 從 FAIL 切換到 PASS
            self.power_led_state = "PASS"
            self.power_led_button.config(text="PASS", bg='#4CAF50', fg='#ffffff')
            print("Power LED: PASS")
        else:
            # 從 PASS 切換到 FAIL
            self.power_led_state = "FAIL"
            self.power_led_button.config(text="FAIL", bg='#ffffff', fg='#000000')
            print("Power LED: FAIL")
        # TODO: 在這裡添加實際的 LED 控制邏輯
    
    def toggle_rm_led(self):
        """切換 RM LCM 狀態"""
        if self.rm_led_state == "FAIL":
            # 從 FAIL 切換到 PASS
            self.rm_led_state = "PASS"
            self.rm_led_button.config(text="PASS", bg='#4CAF50', fg='#ffffff')
            print("RM LCM: PASS")
        else:
            # 從 PASS 切換到 FAIL
            self.rm_led_state = "FAIL"
            self.rm_led_button.config(text="FAIL", bg='#ffffff', fg='#000000')
            print("RM LCM: FAIL")
        # TODO: 在這裡添加實際的 LED 控制邏輯
    
    def toggle_bt_led(self):
        """切換 BT LED 狀態"""
        if self.bt_led_state == "FAIL":
            # 從 FAIL 切換到 PASS
            self.bt_led_state = "PASS"
            self.bt_led_button.config(text="PASS", bg='#4CAF50', fg='#ffffff')
            print("BT LED: PASS")
        else:
            # 從 PASS 切換到 FAIL
            self.bt_led_state = "FAIL"
            self.bt_led_button.config(text="FAIL", bg='#ffffff', fg='#000000')
            print("BT LED: FAIL")
        # TODO: 在這裡添加實際的 LED 控制邏輯
    
    def toggle_rm_sn_field(self):
        """切換 RM 序號欄位的啟用/禁用狀態"""
        if self.rm_sn_enabled.get():
            # 啟用 RM 序號欄位和 RM LCM 按鈕
            self.rm_sn_label.config(fg='#000000', state='normal')
            self.rm_sn_entry.config(
                state='normal',
                bg='#ffffff',
                fg='#000000',
                insertbackground='#000000'
            )
            # 啟用 RM LCM 按鈕並重置為 FAIL 狀態
            self.rm_led_state = "FAIL"
            self.rm_led_button.config(
                state='normal',
                text="FAIL",
                bg='#ffffff',
                fg='#000000'
            )
            print("RM 序號欄位和 RM LCM 按鈕已啟用")
        else:
            # 禁用 RM 序號欄位和 RM LCM 按鈕
            self.rm_sn_label.config(fg='#999999', state='disabled')
            self.rm_sn_entry.delete(0, tk.END)  # 清空內容
            self.rm_sn_entry.config(
                state='disabled',
                bg='#e0e0e0',
                fg='#999999',
                insertbackground='#999999'
            )
            # 禁用 RM LCM 按鈕並重置為 FAIL 狀態
            self.rm_led_state = "FAIL"
            self.rm_led_button.config(
                state='disabled',
                text="FAIL",
                bg='#e0e0e0',
                fg='#999999'
            )
            print("RM 序號欄位和 RM LCM 按鈕已禁用")
    
    def toggle_power_led_features(self):
        """切換 Power LED 相關功能的啟用/禁用狀態"""
        if self.power_led_enabled.get():
            # 啟用所有功能
            self.power_led_label.config(fg='#000000', state='normal')
            # 啟用 Power LED 按鈕並重置為 FAIL 狀態
            self.power_led_state = "FAIL"
            self.power_led_button.config(state='normal', text="FAIL", bg='#ffffff', fg='#000000')
            self.bt_led_frame.grid()  # 顯示 BT LED 容器
            self.sn_label.config(fg='#000000', state='normal')
            self.sn_entry.config(state='normal', bg='#ffffff', fg='#000000', insertbackground='#000000')
            
            # 啟用所有 OUT 標籤和輸入欄位
            for i in range(1, 5):
                self.out_labels[f'OUT{i}'].config(fg='#000000', state='normal')
                self.out_labels[f'OUT{i}_L_label'].config(fg='#000000', state='normal')
                self.out_labels[f'OUT{i}_R_label'].config(fg='#000000', state='normal')
                self.entries[f'OUT{i}_L'].config(state='normal', bg='#ffffff', fg='#000000', insertbackground='#000000')
                self.entries[f'OUT{i}_R'].config(state='normal', bg='#ffffff', fg='#000000', insertbackground='#000000')
            
            print("Power LED 相關功能已啟用")
        else:
            # 禁用所有功能
            self.power_led_label.config(fg='#999999', state='disabled')
            # 禁用 Power LED 按鈕並重置為 FAIL 狀態
            self.power_led_state = "FAIL"
            self.power_led_button.config(state='disabled', text="FAIL", bg='#e0e0e0', fg='#999999')
            self.bt_led_frame.grid_remove()  # 隱藏 BT LED 容器
            self.sn_label.config(fg='#999999', state='disabled')
            self.sn_entry.delete(0, tk.END)
            self.sn_entry.config(state='disabled', bg='#e0e0e0', fg='#999999', insertbackground='#999999')
            
            # 禁用所有 OUT 標籤和輸入欄位
            for i in range(1, 5):
                self.out_labels[f'OUT{i}'].config(fg='#999999', state='disabled')
                self.out_labels[f'OUT{i}_L_label'].config(fg='#999999', state='disabled')
                self.out_labels[f'OUT{i}_R_label'].config(fg='#999999', state='disabled')
                self.entries[f'OUT{i}_L'].delete(0, tk.END)
                self.entries[f'OUT{i}_L'].config(state='disabled', bg='#e0e0e0', fg='#999999', insertbackground='#999999')
                self.entries[f'OUT{i}_R'].delete(0, tk.END)
                self.entries[f'OUT{i}_R'].config(state='disabled', bg='#e0e0e0', fg='#999999', insertbackground='#999999')
            
            print("Power LED 相關功能已禁用")


def main():
    root = tk.Tk()
    app = TestApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
