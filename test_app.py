import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import configparser
import csv
from datetime import datetime
import os


class TestApp:
    def __init__(self, root):
        self.root = root
        self.root.title("DSP408-裸板量測程式")
        self.root.geometry("1000x750")
        self.root.configure(bg='#f0f0f0')
        
        # 讀取配置檔案
        self.config = configparser.ConfigParser()
        self.load_config()
        
        # 儲存輸入欄位的字典
        self.entries = {}
        
        # 創建 UI
        self.create_ui()
        
    def load_config(self):
        """載入配置檔案"""
        if os.path.exists('config.ini'):
            self.config.read('config.ini', encoding='utf-8')
        else:
            # 如果配置檔案不存在，創建預設配置
            for i in range(1, 9):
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
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # 序列號輸入
        sn_label = tk.Label(
            main_frame, 
            text="序列號:", 
            font=('Arial', 12),
            bg='#f0f0f0',
            fg='#000000'
        )
        sn_label.grid(row=1, column=0, sticky='e', padx=(0, 10), pady=5)
        
        self.sn_entry = tk.Entry(
            main_frame, 
            font=('Arial', 12),
            bg='#ffffff',
            fg='#000000',
            insertbackground='#000000',
            width=30
        )
        self.sn_entry.grid(row=1, column=1, sticky='w', pady=5)
        
        # OUT1 ~ OUT8 輸入欄位
        for i in range(1, 9):
            row = i + 1
            
            # 標籤
            label = tk.Label(
                main_frame,
                text=f"OUT{i}:",
                font=('Arial', 12),
                bg='#f0f0f0',
                fg='#000000'
            )
            label.grid(row=row, column=0, sticky='e', padx=(0, 10), pady=5)
            
            # 輸入欄位
            entry = tk.Entry(
                main_frame,
                font=('Arial', 12),
                bg='#ffffff',
                fg='#000000',
                insertbackground='#000000',
                width=30
            )
            entry.grid(row=row, column=1, sticky='w', pady=5)
            entry.bind('<KeyRelease>', lambda e, idx=i: self.validate_value(idx))
            
            self.entries[f'OUT{i}'] = entry
        
        # Measured 按鈕（移到 OUT8 下方）
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.grid(row=10, column=0, columnspan=2, pady=(10, 0), sticky='w')
        
        self.measured_button = tk.Button(
            button_frame,
            text="紀錄測量值",
            font=('Arial', 12, 'bold'),
            bg='#4CAF50',
            fg='#ffffff',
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
        self.filename_label.grid(row=11, column=0, columnspan=2, pady=(10, 0))
        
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
        columns = ('時間', '序列號', 'OUT1', 'OUT2', 'OUT3', 'OUT4', 'OUT5', 'OUT6', 'OUT7', 'OUT8', '結果')
        self.result_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar.set,
            height=12
        )
        
        # 設定欄位標題和寬度
        self.result_tree.heading('時間', text='時間')
        self.result_tree.column('時間', width=130, anchor='center')
        
        self.result_tree.heading('序列號', text='序列號')
        self.result_tree.column('序列號', width=100, anchor='center')
        
        for i in range(1, 9):
            col = f'OUT{i}'
            self.result_tree.heading(col, text=col)
            self.result_tree.column(col, width=50, anchor='center')
        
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
            font=('Arial', 9),
            bg='#2196F3',
            fg='#ffffff',
            activebackground='#1976D2',
            activeforeground='#ffffff',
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
            font=('Arial', 10, 'bold'),
            bg='#FF9800',
            fg='#ffffff',
            activebackground='#F57C00',
            activeforeground='#ffffff',
            padx=20,
            pady=5,
            command=self.search_serial_numbers
        )
        search_button.grid(row=3, column=2, padx=(10, 0), pady=(5, 0))
        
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
                    values = (
                        row.get('時間', ''),
                        row.get('序列號', ''),
                        row.get('OUT1', ''),
                        row.get('OUT2', ''),
                        row.get('OUT3', ''),
                        row.get('OUT4', ''),
                        row.get('OUT5', ''),
                        row.get('OUT6', ''),
                        row.get('OUT7', ''),
                        row.get('OUT8', ''),
                        row.get('結果', '')
                    )
                    # 根據結果設定標籤顏色
                    tag = 'pass' if row.get('結果', '') == 'PASS' else 'fail'
                    self.result_tree.insert('', 'end', values=values, tags=(tag,))
            
            # 設定標籤顏色
            self.result_tree.tag_configure('pass', foreground='#009900')
            self.result_tree.tag_configure('fail', foreground='#cc0000')
            
        except Exception as e:
            print(f"載入 CSV 數據時發生錯誤: {e}")
    
    def add_result_to_list(self, timestamp, serial_number, values, result):
        """添加測量結果到列表"""
        row_values = (
            timestamp,
            serial_number,
            values['OUT1'],
            values['OUT2'],
            values['OUT3'],
            values['OUT4'],
            values['OUT5'],
            values['OUT6'],
            values['OUT7'],
            values['OUT8'],
            result
        )
        tag = 'pass' if result == 'PASS' else 'fail'
        self.result_tree.insert('', 'end', values=row_values, tags=(tag,))
        
        # 自動滾動到最新項目
        self.result_tree.see(self.result_tree.get_children()[-1])
    
    def validate_value(self, output_index):
        """驗證輸入值並設定顏色"""
        output_name = f'OUT{output_index}'
        entry = self.entries[output_name]
        value_str = entry.get().strip()
        
        if not value_str:
            entry.config(fg='#000000')
            return
        
        try:
            value = float(value_str)
            low_limit = float(self.config[output_name]['low_limit'])
            high_limit = float(self.config[output_name]['high_limit'])
            
            if value < low_limit:
                entry.config(fg='#0066cc')  # 藍色
            elif value > high_limit:
                entry.config(fg='#cc0000')  # 紅色
            else:
                entry.config(fg='#009900')  # 綠色（正常範圍）
        except ValueError:
            entry.config(fg='#000000')  # 無效輸入，恢復黑色
    
    def check_pass_fail(self):
        """檢查所有測量值是否通過"""
        for i in range(1, 9):
            output_name = f'OUT{i}'
            entry = self.entries[output_name]
            value_str = entry.get().strip()
            
            if not value_str:
                return 'FAIL'
            
            try:
                value = float(value_str)
                low_limit = float(self.config[output_name]['low_limit'])
                high_limit = float(self.config[output_name]['high_limit'])
                
                if value < low_limit or value > high_limit:
                    return 'FAIL'
            except ValueError:
                return 'FAIL'
        
        return 'PASS'
    
    def save_measurement(self):
        """保存測量數據到 CSV 檔案"""
        # 檢查序列號
        serial_number = self.sn_entry.get().strip()
        if not serial_number:
            messagebox.showwarning("警告", "請輸入序列號！")
            return
        
        # 檢查所有 OUT 值
        values = {}
        for i in range(1, 9):
            output_name = f'OUT{i}'
            value_str = self.entries[output_name].get().strip()
            if not value_str:
                messagebox.showwarning("警告", f"請輸入 {output_name} 的值！")
                return
            try:
                values[output_name] = float(value_str)
            except ValueError:
                messagebox.showwarning("警告", f"{output_name} 的值無效！")
                return
        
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
                fieldnames = ['時間', '序列號'] + [f'OUT{i}' for i in range(1, 9)] + ['結果']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                if not file_exists:
                    writer.writeheader()
                
                row_data = {
                    '時間': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    '序列號': serial_number,
                    **values,
                    '結果': result
                }
                writer.writerow(row_data)
            
            # 更新檔案名稱標籤
            self.filename_label.config(text=f"保存檔案: {csv_filename}")
            
            # 添加到列表視圖
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            self.add_result_to_list(timestamp, serial_number, values, result)
            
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
        for entry in self.entries.values():
            entry.delete(0, tk.END)
            entry.config(fg='#000000')
    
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
        # 清空之前的結果
        self.result_text.delete('1.0', tk.END)
        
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
        
        try:
            # 讀取 CSV 文件中的序列號
            serial_numbers_in_csv = set()
            pass_count = 0
            fail_count = 0
            
            with open(csv_file, 'r', newline='', encoding='utf-8-sig') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    sn = row.get('序列號', '').strip()
                    if sn:
                        serial_numbers_in_csv.add(sn)
                        # 統計 PASS/FAIL
                        result = row.get('結果', '').strip().upper()
                        if result == 'PASS':
                            pass_count += 1
                        elif result == 'FAIL':
                            fail_count += 1
            
            # 生成範圍內的序列號列表
            # 假設序列號是數字或字符串，這裡需要根據實際格式調整
            expected_serials = self.generate_serial_range(range_start, range_end)
            
            if expected_serials is None:
                messagebox.showerror("錯誤", "無法生成序列號範圍，請檢查輸入格式！")
                return
            
            # 找出缺失的序列號
            missing_serials = []
            for sn in expected_serials:
                if sn not in serial_numbers_in_csv:
                    missing_serials.append(sn)
            
            # 顯示結果
            total_expected = len(expected_serials)
            total_found = len(serial_numbers_in_csv & set(expected_serials))
            
            result_text = f"=== 搜索結果 ===\n\n"
            result_text += f"CSV 文件: {os.path.basename(csv_file)}\n"
            result_text += f"搜索範圍: {range_start} ~ {range_end}\n\n"
            result_text += f"總預期數量: {total_expected}\n"
            result_text += f"總找到數量: {total_found}\n"
            result_text += f"總 OK 數量: {pass_count}\n"
            result_text += f"總 FAIL 數量: {fail_count}\n"
            result_text += f"缺失數量: {len(missing_serials)}\n\n"
            
            if missing_serials:
                result_text += "=== 缺失的序列號 ===\n"
                for sn in missing_serials:
                    result_text += f"  • {sn}\n"
            else:
                result_text += "✓ 所有序列號都已找到！\n"
            
            self.result_text.insert('1.0', result_text)
            
            # 保存結果到 CSV 文件
            self.save_search_result(
                csv_file, 
                range_start, 
                range_end, 
                total_expected, 
                total_found, 
                pass_count, 
                fail_count, 
                missing_serials
            )
            
        except Exception as e:
            messagebox.showerror("錯誤", f"搜索時發生錯誤：\n{str(e)}")
    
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
                return [str(i).zfill(width) for i in range(start_num, end_num + 1)]
            else:
                return [str(i) for i in range(start_num, end_num + 1)]
                
        except ValueError:
            # 如果不是純數字，嘗試提取數字部分
            # 例如：SN0001 到 SN0100
            import re
            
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
                return [f"{start_prefix}{str(i).zfill(width)}" for i in range(start_num, end_num + 1)]
            
            return None


def main():
    root = tk.Tk()
    app = TestApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
