"""
图形用户界面
"""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
import logging
from datetime import datetime
from typing import Optional

# 导入控制器和配置 - 尝试相对导入，如果失败则尝试绝对导入
try:
    from .controller import VideoTranslationController, ProcessingProgress
except ImportError:
    from src.controller import VideoTranslationController, ProcessingProgress

try:
    from .config import Config
except ImportError:
    from src.config import Config

logger = logging.getLogger(__name__)

class VideoTranslationGUI:
    """视频翻译图形用户界面"""

    def __init__(self, root):
        self.root = root
        self.root.title("视频实时翻译器")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)

        # 初始化控制器
        self.controller = VideoTranslationController()
        self.is_processing = False
        self.current_task = None

        # 设置样式
        self.setup_styles()

        # 创建界面
        self.create_widgets()

        # 加载配置
        self.load_config()

    def setup_styles(self):
        """设置界面样式"""
        style = ttk.Style()
        style.theme_use('clam')

        # 自定义颜色
        self.root.configure(bg='#f0f0f0')

        style.configure('Title.TLabel', font=('Microsoft YaHei', 16, 'bold'), foreground='#333333')
        style.configure('Section.TLabelframe', font=('Microsoft YaHei', 10, 'bold'), foreground='#555555')
        style.configure('Action.TButton', font=('Microsoft YaHei', 10, 'bold'), padding=5)
        style.configure('Progress.Horizontal.TProgressbar', thickness=20)

    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置行权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)

        # 标题
        title_label = ttk.Label(main_frame, text="视频实时翻译器", style='Title.TLabel')
        title_label.grid(row=0, column=0, pady=(0, 20), sticky=tk.W)

        # 视频选择部分
        video_frame = ttk.LabelFrame(main_frame, text="视频文件", style='Section.TLabelframe', padding="10")
        video_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        video_frame.columnconfigure(1, weight=1)

        # 视频路径
        ttk.Label(video_frame, text="视频路径:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.video_path_var = tk.StringVar()
        video_entry = ttk.Entry(video_frame, textvariable=self.video_path_var, width=50)
        video_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))

        browse_btn = ttk.Button(video_frame, text="浏览...", command=self.browse_video)
        browse_btn.grid(row=0, column=2, padx=(5, 0))

        # 输出目录
        ttk.Label(video_frame, text="输出目录:").grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.output_dir_var = tk.StringVar(value=os.path.join(os.getcwd(), "output"))
        output_entry = ttk.Entry(video_frame, textvariable=self.output_dir_var, width=50)
        output_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(0, 10), pady=(10, 0))

        output_btn = ttk.Button(video_frame, text="浏览...", command=self.browse_output_dir)
        output_btn.grid(row=1, column=2, padx=(5, 0), pady=(10, 0))

        # 配置部分
        config_frame = ttk.LabelFrame(main_frame, text="翻译配置", style='Section.TLabelframe', padding="10")
        config_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        config_frame.columnconfigure(1, weight=1)

        # API密钥
        ttk.Label(config_frame, text="DeepSeek API密钥:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.api_key_var = tk.StringVar()
        api_entry = ttk.Entry(config_frame, textvariable=self.api_key_var, width=50, show="*")
        api_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))

        show_key_btn = ttk.Button(config_frame, text="显示", command=self.toggle_api_key_visibility)
        show_key_btn.grid(row=0, column=2, padx=(5, 0))
        self.api_key_visible = False

        # 源语言
        ttk.Label(config_frame, text="源语言:").grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.source_lang_var = tk.StringVar(value="auto")
        source_lang_combo = ttk.Combobox(config_frame, textvariable=self.source_lang_var,
                                         values=["auto", "zh", "en", "ja", "ko", "fr", "de", "es", "ru"],
                                         width=15, state="readonly")
        source_lang_combo.grid(row=1, column=1, sticky=tk.W, padx=(0, 10), pady=(10, 0))

        # 目标语言
        ttk.Label(config_frame, text="目标语言:").grid(row=2, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.target_lang_var = tk.StringVar(value="zh")
        target_lang_combo = ttk.Combobox(config_frame, textvariable=self.target_lang_var,
                                         values=["zh", "en", "ja", "ko", "fr", "de", "es", "ru", "ar"],
                                         width=15, state="readonly")
        target_lang_combo.grid(row=2, column=1, sticky=tk.W, padx=(0, 10), pady=(10, 0))

        # 字幕样式
        ttk.Label(config_frame, text="字幕字体:").grid(row=3, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.font_var = tk.StringVar(value="Arial")
        font_combo = ttk.Combobox(config_frame, textvariable=self.font_var,
                                  values=["Arial", "Microsoft YaHei", "SimSun", "Times New Roman", "Consolas"],
                                  width=20, state="readonly")
        font_combo.grid(row=3, column=1, sticky=tk.W, padx=(0, 10), pady=(10, 0))

        ttk.Label(config_frame, text="字体大小:").grid(row=4, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.font_size_var = tk.IntVar(value=24)
        font_size_spin = ttk.Spinbox(config_frame, textvariable=self.font_size_var,
                                     from_=12, to=48, width=10)
        font_size_spin.grid(row=4, column=1, sticky=tk.W, padx=(0, 10), pady=(10, 0))

        # 控制按钮部分
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)
        button_frame.columnconfigure(2, weight=1)

        # 测试按钮
        test_btn = ttk.Button(button_frame, text="测试连接", command=self.test_connection,
                              style='Action.TButton')
        test_btn.grid(row=0, column=0, padx=(0, 5), sticky=tk.E)

        # 开始按钮
        self.start_btn = ttk.Button(button_frame, text="开始翻译", command=self.start_translation,
                                    style='Action.TButton')
        self.start_btn.grid(row=0, column=1, padx=5)

        # 停止按钮
        self.stop_btn = ttk.Button(button_frame, text="停止", command=self.stop_translation,
                                   style='Action.TButton', state=tk.DISABLED)
        self.stop_btn.grid(row=0, column=2, padx=(5, 0), sticky=tk.W)

        # 进度部分
        progress_frame = ttk.LabelFrame(main_frame, text="进度", style='Section.TLabelframe', padding="10")
        progress_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        progress_frame.columnconfigure(0, weight=1)

        # 进度条
        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var,
                                           maximum=100, style='Progress.Horizontal.TProgressbar')
        self.progress_bar.grid(row=0, column=0, sticky=(tk.W, tk.E))

        # 进度标签
        self.progress_label = ttk.Label(progress_frame, text="等待开始...")
        self.progress_label.grid(row=1, column=0, sticky=tk.W, pady=(5, 0))

        # 日志部分
        log_frame = ttk.LabelFrame(main_frame, text="日志", style='Section.TLabelframe', padding="10")
        log_frame.grid(row=5, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        # 日志文本框
        self.log_text = scrolledtext.ScrolledText(log_frame, height=12, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置日志处理器
        self.setup_logging()

        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=6, column=0, sticky=(tk.W, tk.E), pady=(5, 0))

    def setup_logging(self):
        """Attach a thread-safe log handler to the GUI text area with buffering to prevent freezing."""
        import queue

        class TextHandler(logging.Handler):
            def __init__(self, app_instance):
                super().__init__()
                self.app = app_instance
                self.log_queue = queue.Queue()
                self._is_gui_text_handler = True
                
                # Start the periodic update
                self.app.root.after(100, self.process_queue)

            def emit(self, record):
                msg = self.format(record)
                self.log_queue.put(msg)
            
            def process_queue(self):
                try:
                    msg_list = []
                    while not self.log_queue.empty():
                        try:
                            msg = self.log_queue.get_nowait()
                            msg_list.append(msg)
                            # Limit batch size to prevent UI lockup if log is flooded
                            if len(msg_list) > 50: 
                                break
                        except queue.Empty:
                            break
                    
                    if msg_list:
                        text_widget = self.app.log_text
                        try:
                            text_widget.configure(state='normal')
                            text_widget.insert(tk.END, '\n'.join(msg_list) + '\n')
                            text_widget.see(tk.END)
                            text_widget.configure(state='disabled')
                        except tk.TclError:
                            pass # Widget might be destroyed
                except Exception:
                    pass
                finally:
                    # Reschedule even if error occurs
                    if hasattr(self.app, 'root') and self.app.root.winfo_exists():
                        self.app.root.after(100, self.process_queue)

        for target_logger in (logger, logging.getLogger()):
            for handler in list(target_logger.handlers):
                if getattr(handler, '_is_gui_text_handler', False):
                    target_logger.removeHandler(handler)

        text_handler = TextHandler(self)
        text_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        logger.addHandler(text_handler)
        logging.getLogger().addHandler(text_handler)

    def browse_video(self):
        """浏览视频文件"""
        filetypes = [
            ("视频文件", "*.mp4 *.avi *.mkv *.mov *.wmv *.flv"),
            ("所有文件", "*.*")
        ]

        filename = filedialog.askopenfilename(
            title="选择视频文件",
            filetypes=filetypes
        )

        if filename:
            self.video_path_var.set(filename)
            # 自动设置输出目录为视频所在目录的output子目录
            video_dir = os.path.dirname(filename)
            output_dir = os.path.join(video_dir, "output")
            self.output_dir_var.set(output_dir)

    def browse_output_dir(self):
        """浏览输出目录"""
        directory = filedialog.askdirectory(title="选择输出目录")
        if directory:
            self.output_dir_var.set(directory)

    def toggle_api_key_visibility(self):
        """切换API密钥可见性"""
        self.api_key_visible = not self.api_key_visible
        children = self.root.winfo_children()[0].winfo_children()[2].winfo_children()
        api_entry = children[1]  # API密钥输入框
        if self.api_key_visible:
            api_entry.configure(show="")
        else:
            api_entry.configure(show="*")

    def load_config(self):
        """加载配置"""
        try:
            config_file = os.path.join(os.path.expanduser("~"), ".video_translator_config.json")
            if os.path.exists(config_file):
                config = Config.load_from_file(config_file)
                self.api_key_var.set(config.deepseek_api_key)
                self.source_lang_var.set(config.source_language)
                self.target_lang_var.set(config.target_language)
                self.font_var.set(config.subtitle_font)
                self.font_size_var.set(config.subtitle_font_size)

                self.log("配置加载成功")
        except Exception as e:
            self.log(f"加载配置失败: {e}", level=logging.ERROR)

    def save_config(self):
        """保存配置"""
        try:
            config = Config()
            config.deepseek_api_key = self.api_key_var.get()
            config.source_language = self.source_lang_var.get()
            config.target_language = self.target_lang_var.get()
            config.subtitle_font = self.font_var.get()
            config.subtitle_font_size = self.font_size_var.get()

            config_file = os.path.join(os.path.expanduser("~"), ".video_translator_config.json")
            config.save_to_file(config_file)

            self.log("配置保存成功")
        except Exception as e:
            self.log(f"保存配置失败: {e}", level=logging.ERROR)

    def test_connection(self):
        """测试连接（后台线程执行，避免阻塞 GUI）"""
        if not self.api_key_var.get():
            messagebox.showerror("错误", "请输入DeepSeek API密钥")
            return

        # 更新控制器配置
        self.update_controller_config()
        self.log("正在测试连接，请稍候...")

        def _run_test():
            try:
                results = self.controller.test_components()
                message = "组件测试结果:\n\n"

                for component, result in results.items():
                    if isinstance(result, bool):
                        status = "✓ 正常" if result else "✗ 异常"
                    else:
                        status = f"⚠ {result}"
                    message += f"{component}: {status}\n"

                self.root.after(0, lambda: messagebox.showinfo("测试结果", message))
                self.root.after(0, lambda: self.log("连接测试完成"))

            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("测试失败", f"测试过程中发生错误:\n{str(e)}"))
                self.root.after(0, lambda: self.log(f"连接测试失败: {e}", level=logging.ERROR))

        threading.Thread(target=_run_test, daemon=True).start()

    def update_controller_config(self):
        """Update controller config from GUI fields."""
        self.controller.config.deepseek_api_key = self.api_key_var.get().strip()
        self.controller.config.source_language = self.source_lang_var.get()
        self.controller.config.target_language = self.target_lang_var.get()
        self.controller.config.subtitle_font = self.font_var.get()
        self.controller.config.subtitle_font_size = self.font_size_var.get()

        # Recreate translator client so latest API key applies immediately.
        try:
            from .translator import DeepSeekTranslator
        except ImportError:
            from src.translator import DeepSeekTranslator
        self.controller.translator = DeepSeekTranslator(self.controller.config)

    def start_translation(self):
        """Start translation in a background thread."""
        if self.is_processing:
            return

        if not self.video_path_var.get():
            messagebox.showerror("Error", "Please select a video file")
            return

        if not os.path.exists(self.video_path_var.get()):
            messagebox.showerror("Error", "Video file does not exist")
            return

        if not self.api_key_var.get().strip():
            messagebox.showerror("Error", "Please enter DeepSeek API key")
            return

        self.update_controller_config()
        self.save_config()

        self.is_processing = True
        self.start_btn.configure(state=tk.DISABLED)
        self.stop_btn.configure(state=tk.NORMAL)
        self.progress_var.set(0)
        self.status_var.set("Starting...")

        self.current_task = threading.Thread(
            target=self.process_video_thread,
            daemon=True,
        )
        self.current_task.start()

    def process_video_thread(self):
        """Worker thread for video processing."""
        try:
            video_path = self.video_path_var.get()
            output_dir = self.output_dir_var.get()
            os.makedirs(output_dir, exist_ok=True)

            self.log(f"Start processing: {os.path.basename(video_path)}")
            self.log(f"Output directory: {output_dir}")

            if not self.controller.translator.test_connection():
                raise RuntimeError(
                    "DeepSeek API authentication or connection failed. "
                    "Please verify API key, base URL, and network."
                )

            def progress_callback(progress: ProcessingProgress):
                self.root.after(0, self.update_progress, progress)

            subtitles_path, video_output_path = self.controller.process_video(
                video_path,
                output_dir,
                progress_callback,
            )

            self.root.after(0, self.on_processing_complete, subtitles_path, video_output_path)
        except Exception as e:
            self.root.after(0, self.on_processing_error, e)

    def update_progress(self, progress: ProcessingProgress):
        """更新进度显示"""
        try:
            self.progress_var.set(progress.progress_percentage)
            self.progress_label.configure(text=f"{progress.current_step}: {progress.message}")
            self.status_var.set(f"{progress.current_step}: {progress.message}")

            # 记录到日志 (仅当完成重要步骤时，且避免频繁写入)
            if progress.progress_percentage == 100 and progress.current_step != "完成":
                 # 使用 debug 级别或者确保 log 队列处理了
                 # 由于已经优化了日志处理，这里直接写入应该是安全的，但为了保险，限制非必要的日志
                 pass 
        except Exception:
            pass

    def on_processing_complete(self, subtitles_path: Optional[str],
                              video_output_path: Optional[str]):
        """处理完成回调"""
        self.is_processing = False
        self.start_btn.configure(state=tk.NORMAL)
        self.stop_btn.configure(state=tk.DISABLED)

        message = "视频处理完成！\n\n"
        if subtitles_path:
            message += f"字幕文件: {subtitles_path}\n"
        if video_output_path:
            message += f"输出视频: {video_output_path}\n"

        self.log("处理完成！")
        messagebox.showinfo("完成", message)

        # 打开输出目录
        if self.output_dir_var.get():
            try:
                os.startfile(self.output_dir_var.get())
            except:
                pass

    def on_processing_error(self, error: Exception):
        """处理错误回调"""
        self.is_processing = False
        self.start_btn.configure(state=tk.NORMAL)
        self.stop_btn.configure(state=tk.DISABLED)

        error_msg = str(error)
        self.log(f"处理失败: {error_msg}", level=logging.ERROR)
        messagebox.showerror("处理失败", f"视频处理过程中发生错误:\n\n{error_msg}")

    def stop_translation(self):
        """停止翻译"""
        if self.is_processing and self.controller:
            self.controller.stop_processing()
            self.log("用户请求停止处理")
            self.status_var.set("正在停止...")

    def log(self, message: str, level=logging.INFO):
        """Log through logger (GUI TextHandler renders it safely)."""
        logger.log(level, message)

    def run(self):
        """运行应用程序"""
        self.root.mainloop()

def main():
    """主函数"""
    root = tk.Tk()
    app = VideoTranslationGUI(root)
    app.run()

if __name__ == "__main__":
    main()
