import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import requests
from bs4 import BeautifulSoup
import genanki
import os
import random
import threading

# --- 配置部分 ---
TEMP_AUDIO_DIR = "temp_audio"  # 临时存放音频的文件夹
if not os.path.exists(TEMP_AUDIO_DIR):
    os.makedirs(TEMP_AUDIO_DIR)

class WordScraper:
    """负责从有道词典抓取数据"""
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

    # 改进后的爬取方式示例
    def search_word(self, word):
        url = f"https://www.youdao.com/w/{word}/"  # ✓ 用 HTTPS
        try:
            response = requests.get(
                url, 
                headers=self.headers,
                timeout=10,  # ✓ 设置超时
                verify=True   # ✓ 验证 SSL
            )
            response.raise_for_status()  # ✓ 检查 HTTP 状态码
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # 1. 获取音标
                phonetic = ""
                phonetic_span = soup.find('span', class_='phonetic')
                if phonetic_span:
                    phonetic = phonetic_span.text

                # 2. 获取释义 (取前3个)
                meanings = []
                trans_container = soup.find('div', class_='trans-container')
                if trans_container:
                    ul = trans_container.find('ul')
                    if ul:
                        for li in ul.find_all('li'):
                            meanings.append(li.text.strip())
                
                # 3. 获取例句 (取前2个)
                examples = []
                # 有道例句结构较复杂，这里做简化处理，尝试抓取双语例句
                example_divs = soup.find_all('div', class_='examples')
                # 这里的解析依赖于网页结构，可能会随网站更新而失效，这里做简单适配
                if not examples:
                     # 备用方案：查找 id="bilingual"
                    bilingual = soup.find('div', id='bilingual')
                    if bilingual:
                        lis = bilingual.find_all('li')
                        for li in lis[:2]: # 只取前两个
                            en = li.find('p').text.strip() if li.find('p') else ""
                            cn = li.find_all('p')[1].text.strip() if len(li.find_all('p')) > 1 else ""
                            if en:
                                examples.append(f"{en}\n({cn})")

                # 4. 下载音频
                audio_path = self.download_audio(word)

                return {
                    "word": word,
                    "phonetic": phonetic,
                    "meaning": "\n".join(meanings[:5]), # 最多显示5条
                    "examples": "\n\n".join(examples),
                    "audio_path": audio_path
                }
            else:
                return None
                
        except requests.RequestException as e:  # ✓ 具体的异常类型
            print(f"Request failed: {e}")
            return None

    def download_audio(self, word):
        """下载发音音频"""
        audio_url = f"https://dict.youdao.com/dictvoice?audio={word}&type=2" # type=2 是美音
        try:
            r = requests.get(audio_url, headers=self.headers)
            filename = f"{word}.mp3"
            filepath = os.path.join(TEMP_AUDIO_DIR, filename)
            with open(filepath, 'wb') as f:
                f.write(r.content)
            return filepath
        except Exception:
            return None

class AnkiCardApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Auto Anki Card Maker")
        self.root.geometry("600x750")
        self.scraper = WordScraper()
        self.card_list = [] # 存储待生成的卡片数据

        self.setup_ui()

    def setup_ui(self):
        # 1. 搜索区
        frame_top = tk.Frame(self.root, pady=10)
        frame_top.pack()
        
        tk.Label(frame_top, text="输入单词:").pack(side=tk.LEFT)
        self.entry_word = tk.Entry(frame_top, width=30)
        self.entry_word.pack(side=tk.LEFT, padx=10)
        self.entry_word.bind('<Return>', lambda event: self.start_search()) # 回车搜索
        
        btn_search = tk.Button(frame_top, text="🔍 搜索并抓取", command=self.start_search, bg="#e1f5fe")
        btn_search.pack(side=tk.LEFT)

        # 2. 编辑预览区
        frame_edit = tk.LabelFrame(self.root, text="卡片内容预览 (可手动修改)", padx=10, pady=10)
        frame_edit.pack(fill="both", expand=True, padx=10)

        # 单词 (Front)
        tk.Label(frame_edit, text="正面 (单词):").pack(anchor="w")
        self.var_front = tk.StringVar()
        tk.Entry(frame_edit, textvariable=self.var_front, state='readonly', bg="#f0f0f0").pack(fill="x")

        # 音标
        tk.Label(frame_edit, text="音标:").pack(anchor="w", mt=5)
        self.var_phonetic = tk.StringVar()
        tk.Entry(frame_edit, textvariable=self.var_phonetic).pack(fill="x")

        # 释义
        tk.Label(frame_edit, text="背面 (释义 & 词性):").pack(anchor="w", mt=5)
        self.text_meaning = scrolledtext.ScrolledText(frame_edit, height=5)
        self.text_meaning.pack(fill="x")

        # 例句
        tk.Label(frame_edit, text="例句:").pack(anchor="w", mt=5)
        self.text_examples = scrolledtext.ScrolledText(frame_edit, height=5)
        self.text_examples.pack(fill="x")

        # 状态栏 (显示音频状态等)
        self.lbl_status = tk.Label(frame_edit, text="就绪", fg="gray")
        self.lbl_status.pack(pady=5)
        
        # 临时存储当前的音频路径
        self.current_audio_path = None

        # 3. 操作按钮区
        frame_action = tk.Frame(self.root, pady=10)
        frame_action.pack()

        btn_add = tk.Button(frame_action, text="⬇️ 加入待生成列表", command=self.add_to_list, bg="#c8e6c9", width=20)
        btn_add.pack(pady=5)

        self.lbl_count = tk.Label(frame_action, text="当前列表: 0 张卡片")
        self.lbl_count.pack()

        tk.Frame(self.root, height=1, bg="grey").pack(fill="x", pady=10)

        # 导出区
        frame_export = tk.Frame(self.root, pady=10)
        frame_export.pack()
        
        tk.Label(frame_export, text="Deck 名称:").pack(side=tk.LEFT)
        self.entry_deck = tk.Entry(frame_export, width=15)
        self.entry_deck.insert(0, "My Python Vocab")
        self.entry_deck.pack(side=tk.LEFT, padx=5)

        btn_export = tk.Button(frame_export, text="🚀 导出为 .apkg", command=self.export_anki, bg="#ffcc80", width=15)
        btn_export.pack(side=tk.LEFT, padx=10)

    def start_search(self):
        word = self.entry_word.get().strip()
        if not word:
            return
        
        self.lbl_status.config(text="正在抓取中...", fg="blue")
        # 使用多线程防止界面卡死
        threading.Thread(target=self.run_scrape, args=(word,)).start()

    def run_scrape(self, word):
        data = self.scraper.search_word(word)
        # 回到主线程更新UI
        self.root.after(0, self.update_ui, data)

    def update_ui(self, data):
        if not data:
            self.lbl_status.config(text="未找到单词或网络错误", fg="red")
            return
        
        self.var_front.set(data['word'])
        self.var_phonetic.set(data['phonetic'])
        
        self.text_meaning.delete(1.0, tk.END)
        self.text_meaning.insert(tk.END, data['meaning'])
        
        self.text_examples.delete(1.0, tk.END)
        self.text_examples.insert(tk.END, data['examples'])

        self.current_audio_path = data['audio_path']
        if self.current_audio_path:
            self.lbl_status.config(text=f"抓取成功 (音频已下载)", fg="green")
        else:
            self.lbl_status.config(text=f"抓取成功 (无音频)", fg="#f57f17")

    def add_to_list(self):
        word = self.var_front.get()
        if not word:
            return
        
        card_data = {
            "word": word,
            "phonetic": self.var_phonetic.get(),
            "meaning": self.text_meaning.get(1.0, tk.END).strip(),
            "examples": self.text_examples.get(1.0, tk.END).strip(),
            "audio_path": self.current_audio_path
        }
        
        self.card_list.append(card_data)
        self.lbl_count.config(text=f"当前列表: {len(self.card_list)} 张卡片")
        
        # 清空输入框以便输入下一个
        self.entry_word.delete(0, tk.END)
        self.entry_word.focus_set()
        messagebox.showinfo("成功", f"'{word}' 已加入列表")

    def export_anki(self):
        if not self.card_list:
            messagebox.showwarning("警告", "列表为空，请先添加单词")
            return
        
        deck_name = self.entry_deck.get()
        
        # 定义 Anki 模型 (CSS 样式)
        my_model = genanki.Model(
            random.randrange(1 << 30, 1 << 31),
            'Python Generated Model',
            fields=[
                {'name': 'Word'},
                {'name': 'Phonetic'},
                {'name': 'Audio'},
                {'name': 'Meaning'},
                {'name': 'Examples'},
            ],
            templates=[
                {
                    'name': 'Card 1',
                    'qfmt': '<div class="card-front">{{Word}}</div>',
                    'afmt': '''
                        <div class="card-back">
                            <div class="word">{{Word}} <span class="phonetic">{{Phonetic}}</span></div>
                            <div class="audio">{{Audio}}</div>
                            <hr>
                            <div class="meaning">{{Meaning}}</div>
                            <div class="examples">{{Examples}}</div>
                        </div>
                    ''',
                },
            ],
            css='''
                .card { font-family: arial; font-size: 20px; text-align: center; color: black; background-color: white; }
                .card-front { font-size: 36px; font-weight: bold; color: #2c3e50; }
                .word { font-size: 24px; font-weight: bold; color: #2980b9; }
                .phonetic { font-size: 18px; color: #7f8c8d; font-family: "Lucida Sans Unicode", sans-serif; }
                .meaning { text-align: left; margin: 10px; font-size: 18px; }
                .examples { text-align: left; margin: 10px; font-size: 16px; color: #555; font-style: italic; white-space: pre-wrap; }
            '''
        )

        my_deck = genanki.Deck(random.randrange(1 << 30, 1 << 31), deck_name)
        
        media_files = []

        for card in self.card_list:
            audio_field = ""
            if card['audio_path']:
                filename = os.path.basename(card['audio_path'])
                media_files.append(card['audio_path'])
                audio_field = f"[sound:{filename}]" # Anki 的音频引用格式

            note = genanki.Note(
                model=my_model,
                fields=[
                    card['word'], 
                    card['phonetic'], 
                    audio_field, 
                    card['meaning'], 
                    card['examples']
                ]
            )
            my_deck.add_note(note)

        # 生成 .apkg 文件
        output_file = f"{deck_name}.apkg"
        package = genanki.Package(my_deck)
        package.media_files = media_files
        package.write_to_file(output_file)

        messagebox.showinfo("完成", f"成功导出 {len(self.card_list)} 张卡片到 {output_file}！\n现在双击该文件即可导入 Anki。")
        
        # 导出后清空列表 (可选)
        self.card_list = []
        self.lbl_count.config(text="当前列表: 0 张卡片")

if __name__ == "__main__":
    root = tk.Tk()
    # 简单的样式补丁，让 mt=5 在 pack 中生效需自己封装，这里用 pady 代替
    def pack_patch(self, cnf={}, **kw):
        if 'mt' in kw:
            kw['pady'] = (kw.pop('mt'), 0)
        return self.tk.call(('pack', 'configure', self._w) + self._options(cnf, kw))
    tk.Widget.pack = pack_patch

    app = AnkiCardApp(root)
    root.mainloop()