import os
from tkinter import filedialog, messagebox, ttk
import tkinter as tk
from pydub import AudioSegment
from app.plugins.base import PluginBase
from typing import Dict, Any, List
import threading
import logging
import subprocess
import tempfile

logger = logging.getLogger(__name__)


class AudioMergerPlugin(PluginBase):
    def __init__(self):
        super().__init__()
        self.name = "音频合并工具"
        self.version = "1.0.0"
        self.description = "合并多个音频文件为一个文件，支持自定义输出文件名和静音间隔"
        self.author = "PluginsToolbox"
        self.merger = None
        self.frame = None
        self.parent = None
        self.is_merging = False  # 添加合并状态标志
        self.stop_requested = False  # 添加停止请求标志
        
        # 检查FFmpeg是否可用
        try:
            result = subprocess.run(['ffmpeg', '-version'], 
                                 capture_output=True, 
                                 text=True)
            if result.returncode == 0:
                logger.info(f"FFmpeg版本信息:\n{result.stdout.splitlines()[0]}")
            else:
                logger.warning("FFmpeg检查返回非零状态码")
        except Exception as e:
            logger.error(f"FFmpeg检查失败: {str(e)}")

    def get_settings(self) -> Dict[str, Any]:
        """返回插件设置"""
        return {
            "supported_formats": ["mp3", "wav", "ogg", "m4a"],
            "default_output_format": "mp3",
            "default_silence_duration": 500  # 默认静音间隔(毫秒)
        }

    def initialize(self) -> bool:
        """初始化插件"""
        try:
            # 检查FFmpeg是否可用
            try:
                result = subprocess.run(['ffmpeg', '-version'], 
                                     capture_output=True, 
                                     text=True)
                if result.returncode != 0:
                    raise Exception("FFmpeg 命令返回错误")
            except Exception as e:
                messagebox.showerror("错误", 
                    "FFmpeg 工具不可用，请确保系统已正确安装 FFmpeg。\n"
                    "您可以通过 Homebrew 安装：brew install ffmpeg")
                return False
                
            return True
        except Exception as e:
            messagebox.showerror("错误", f"插件初始化失败：{str(e)}")
            return False

    def cleanup(self) -> bool:
        try:
            if self.frame:
                self.frame.destroy()
            return True
        except Exception as e:
            messagebox.showerror("错误", f"插件清理失败：{str(e)}")
            return False

    def create_frame(self, parent: tk.Widget) -> tk.Widget:
        """创建插件的主框架"""
        try:
            self.parent = parent

            # 创建主框架
            self.frame = ttk.Frame(parent, padding="10")

            # 创建音频合并器实例
            self.merger = AudioMerger()

            # 创建界面元素
            self._create_widgets()

            return self.frame

        except Exception as e:
            messagebox.showerror("错误", f"创建插件界面失败：{str(e)}")
            return None

    def execute(self, *args, **kwargs) -> bool:
        """执行合并操作"""
        self._merge_files()
        return True

    def _create_widgets(self):
        # 文件列表框
        list_frame = ttk.LabelFrame(self.frame, text="待合并文件", padding="5")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # 创建文件列表
        self.file_listbox = tk.Listbox(list_frame, selectmode=tk.EXTENDED)
        self.file_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.file_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.file_listbox.configure(yscrollcommand=scrollbar.set)

        # 按钮框架
        btn_frame = ttk.Frame(list_frame)
        btn_frame.pack(side=tk.RIGHT, padx=5)

        # 添加文件按钮
        self.add_btn = ttk.Button(
            btn_frame,
            text="添加文件",
            command=self._select_files,
            width=15
        )
        self.add_btn.pack(pady=5)

        # 添加文件夹按钮
        self.add_folder_btn = ttk.Button(
            btn_frame,
            text="添加文件夹",
            command=self._select_folder,
            width=15
        )
        self.add_folder_btn.pack(pady=5)

        # 移除选中按钮
        self.remove_btn = ttk.Button(
            btn_frame,
            text="移除选中",
            command=self._remove_selected,
            width=15
        )
        self.remove_btn.pack(pady=5)

        # 清空列表按钮
        self.clear_btn = ttk.Button(
            btn_frame,
            text="清空列表",
            command=self._clear_list,
            width=15
        )
        self.clear_btn.pack(pady=5)

        # 设置框架
        settings_frame = ttk.LabelFrame(self.frame, text="合并设置", padding="5")
        settings_frame.pack(fill=tk.X, pady=(0, 10))

        # 静音间隔设置
        ttk.Label(settings_frame, text="静音间隔(毫秒):").pack(side=tk.LEFT, padx=5)
        self.silence_var = tk.StringVar(value="500")
        silence_entry = ttk.Entry(settings_frame, textvariable=self.silence_var, width=10)
        silence_entry.pack(side=tk.LEFT, padx=5)

        # 输出设置框架
        output_frame = ttk.LabelFrame(self.frame, text="输出设置", padding="5")
        output_frame.pack(fill=tk.X, pady=(0, 10))

        # 输出路径
        ttk.Label(output_frame, text="保存位置:").pack(side=tk.LEFT, padx=5)
        self.output_var = tk.StringVar()
        output_entry = ttk.Entry(output_frame, textvariable=self.output_var)
        output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        # 浏览按钮
        browse_btn = ttk.Button(
            output_frame,
            text="浏览",
            command=self._set_output_path,
            width=8
        )
        browse_btn.pack(side=tk.LEFT, padx=5)

        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress = ttk.Progressbar(
            self.frame,
            variable=self.progress_var,
            maximum=100
        )
        self.progress.pack(fill=tk.X, pady=(0, 10))

        # 按钮框架
        button_frame = ttk.Frame(self.frame)
        button_frame.pack(pady=(0, 10))

        # 合并按钮
        self.merge_btn = ttk.Button(
            button_frame,
            text="开始合并",
            command=self._merge_files,
            width=20
        )
        self.merge_btn.pack(side=tk.LEFT, padx=5)

        # 停止按钮
        self.stop_btn = ttk.Button(
            button_frame,
            text="停止合并",
            command=self._stop_merge,
            width=20,
            state=tk.DISABLED  # 初始状态为禁用
        )
        self.stop_btn.pack(side=tk.LEFT, padx=5)

    def _select_files(self):
        """选择多个音频文件"""
        try:
            # 使用 list() 转换返回值，确保是列表类型
            files = list(filedialog.askopenfilenames(
                parent=self.frame,
                title="选择音频文件",
                filetypes=[
                    ("音频文件", "*.mp3;*.wav;*.ogg;*.m4a"),
                    ("所有文件", "*.*")
                ]
            ) or [])  # 如果返回 None 或空元组，转换为空列表

            # 过滤掉无效的文件路径
            valid_files = [f for f in files if f and isinstance(f, str) and f.strip() and os.path.exists(f)]

            if valid_files:
                # 获取当前列表中的所有文件
                current_files = list(self.file_listbox.get(0, tk.END))
                # 合并新文件和现有文件
                all_files = current_files + valid_files
                # 对所有文件进行排序
                all_files.sort()

                # 清空当前列表
                self.file_listbox.delete(0, tk.END)

                # 添加排序后的文件到列表中
                for file in all_files:
                    self.file_listbox.insert(tk.END, file)

            if not valid_files and files:
                messagebox.showwarning("警告", "没有选择有效的音频文件")

        except Exception as e:
            messagebox.showerror("错误", f"选择文件时出错：{str(e)}")

    def _select_folder(self):
        """选择文件夹"""
        try:
            folder = filedialog.askdirectory(
                parent=self.frame,
                title="选择音频文件夹"
            )

            if not folder or not isinstance(folder, str):
                return

            folder = folder.strip()
            if not folder or not os.path.isdir(folder):
                return

            # 收集所有有效的音频文件
            valid_files = []
            supported_formats = [".mp3", ".wav", ".ogg", ".m4a"]

            try:
                for root, _, files in os.walk(folder):
                    for file in files:
                        if any(file.lower().endswith(fmt) for fmt in supported_formats):
                            full_path = os.path.join(root, file)
                            if os.path.isfile(full_path):  # 使用 isfile 替代 exists
                                valid_files.append(full_path)

                # 对文件列表进行排序
                valid_files.sort()  # 按文件名自然排序

                # 清空当前列表
                self.file_listbox.delete(0, tk.END)

                # 批量添加排序后的文件到列表中
                for file in valid_files:
                    self.file_listbox.insert(tk.END, file)

                if not valid_files:
                    messagebox.showinfo("提示", "所选文件夹中没有找到支持的音频文件")

            except Exception as e:
                messagebox.showerror("错误", f"扫描文件夹时出错：{str(e)}")

        except Exception as e:
            messagebox.showerror("错误", f"选择文件夹时出错：{str(e)}")

    def _remove_selected(self):
        """移除选中的文件"""
        selection = self.file_listbox.curselection()
        for index in reversed(selection):
            self.file_listbox.delete(index)

    def _clear_list(self):
        """清空文件列表"""
        self.file_listbox.delete(0, tk.END)

    def _set_output_path(self):
        """设置输出文件路径"""
        path = filedialog.asksaveasfilename(
            title="保存合并后的音频文件",
            defaultextension=".mp3",
            filetypes=[("MP3文件", "*.mp3")]
        )
        if path:
            self.output_var.set(path)

    def _stop_merge(self):
        """停止合并操作"""
        self.stop_requested = True
        self.stop_btn.configure(state=tk.DISABLED)
        self.merge_btn.configure(text="正在停止...", state=tk.DISABLED)

    def _merge_files(self):
        """开始合并文件"""
        if self.file_listbox.size() == 0:
            messagebox.showerror("错误", "请先添加音频文件！")
            return

        if not self.output_var.get():
            messagebox.showerror("错误", "请选择保存位置！")
            return

        try:
            silence_duration = int(self.silence_var.get())
        except ValueError:
            messagebox.showerror("错误", "静音间隔必须是整数！")
            return

        # 重置停止标志
        self.stop_requested = False
        self.is_merging = True

        # 更新按钮状态
        self._set_buttons_state(tk.DISABLED)
        self.stop_btn.configure(state=tk.NORMAL)  # 启用停止按钮

        # 在新线程中执行合并
        thread = threading.Thread(
            target=self._merge_thread,
            args=(
                [self.file_listbox.get(i) for i in range(self.file_listbox.size())],
                self.output_var.get(),
                silence_duration
            )
        )
        thread.start()

    def _merge_thread(self, files: List[str], output_path: str, silence_duration: int):
        """在新线程中执行合并操作"""
        try:
            # 计算总文件大小以用于进度计算
            total_size = sum(os.path.getsize(f) for f in files)
            processed_size = 0
            
            # 确保输出目录存在
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

            # 创建临时文件列表
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
                file_list_path = f.name
                temp_files = []  # 存储需要清理的临时文件
                
                try:
                    # 创建静音文件
                    silence_path = os.path.join(tempfile.gettempdir(), 'silence.mp3')
                    self._create_silence(silence_duration, silence_path)
                    temp_files.append(silence_path)
                    
                    # 写入第一个文件
                    escaped_path = files[0].replace("'", "'\\''")
                    f.write(f"file '{escaped_path}'\n")
                    processed_size += os.path.getsize(files[0])
                    progress = (processed_size / total_size) * 100
                    if self.frame:
                        self.frame.after(0, lambda p=progress: self.progress_var.set(p))
                    
                    # 添加其余文件，每个文件之间添加静音
                    for i, audio_file in enumerate(files[1:], 1):
                        # 检查是否请求停止
                        if self.stop_requested:
                            if self.frame:
                                self.frame.after(0, lambda: messagebox.showinfo("提示", "合并操作已停止"))
                            break
                        
                        # 添加静音和音频文件到列表
                        escaped_silence = silence_path.replace("'", "'\\''")
                        escaped_audio = audio_file.replace("'", "'\\''")
                        f.write(f"file '{escaped_silence}'\n")
                        f.write(f"file '{escaped_audio}'\n")
                        
                        # 更新进度
                        processed_size += os.path.getsize(audio_file)
                        progress = (processed_size / total_size) * 100
                        if self.frame:
                            self.frame.after(0, lambda p=progress: self.progress_var.set(p))
                    
                    # 确保文件写入完成
                    f.flush()
                    os.fsync(f.fileno())
                    
                    if not self.stop_requested:
                        # 使用 FFmpeg 合并所有文件
                        temp_output = output_path + '.temp.mp3'
                        self._merge_files(file_list_path, temp_output)
                        
                        # 检查输出文件
                        if os.path.exists(temp_output):
                            output_size = os.path.getsize(temp_output)
                            logger.info(f"合并后文件大小: {output_size / (1024 * 1024):.2f} MB")
                            
                            if output_size == 0:
                                raise Exception("合并后的文件大小为0，合并失败")
                            
                            # 替换原文件
                            if os.path.exists(output_path):
                                os.remove(output_path)
                            os.replace(temp_output, output_path)
                            
                            # 更新进度为100%并显示完成消息
                            if self.frame:
                                self.frame.after(0, lambda: self.progress_var.set(100))
                                self.frame.after(0, lambda: messagebox.showinfo("成功", "音频文件合并完成！"))
                        else:
                            raise Exception("未找到合并后的临时文件")
                
                finally:
                    # 清理临时文件
                    try:
                        if os.path.exists(file_list_path):
                            os.unlink(file_list_path)
                        if os.path.exists(temp_output):
                            os.unlink(temp_output)
                        # 清理临时的静音文件
                        for temp_file in temp_files:
                            if os.path.exists(temp_file):
                                os.unlink(temp_file)
                    except Exception as e:
                        logger.warning(f"清理临时文件时出错: {str(e)}")
        
        except Exception as e:
            error_msg = str(e)
            logger.error(f"合并过程中出现错误: {error_msg}")
            if self.frame:
                self.frame.after(0, lambda: messagebox.showerror("错误", f"合并过程中出现错误：{error_msg}"))
        
        finally:
            self.is_merging = False
            # 恢复按钮状态
            if self.frame:
                self.frame.after(0, lambda: self._set_buttons_state(tk.NORMAL))
                self.frame.after(0, lambda: self.stop_btn.configure(state=tk.DISABLED))
                self.frame.after(0, lambda: self.merge_btn.configure(text="开始合并"))

    def _set_buttons_state(self, state):
        """设置所有按钮的状态"""
        self.add_btn.configure(state=state)
        self.add_folder_btn.configure(state=state)
        self.remove_btn.configure(state=state)
        self.clear_btn.configure(state=state)
        self.merge_btn.configure(state=state)

    def _get_ffmpeg_cmd(self, input_path: str, output_path: str, options: List[str] = None) -> List[str]:
        """生成FFmpeg命令，处理不同版本的兼容性"""
        try:
            # 获取FFmpeg版本信息
            version_result = subprocess.run(['ffmpeg', '-version'], 
                                         capture_output=True, 
                                         text=True)
            version_info = version_result.stdout.split('\n')[0]
            logger.info(f"使用的FFmpeg版本: {version_info}")
            
            # 基础命令
            cmd = ['ffmpeg', '-y']
            
            # 添加输入选项
            cmd.extend(['-i', input_path])
            
            # 添加自定义选项
            if options:
                cmd.extend(options)
            
            # 添加输出路径
            cmd.append(output_path)
            
            return cmd
        except Exception as e:
            logger.error(f"生成FFmpeg命令时出错: {str(e)}")
            raise

    def _create_silence(self, duration: int, output_path: str) -> None:
        """创建静音文件，处理不同版本的兼容性"""
        try:
            cmd = [
                'ffmpeg', '-y',
                '-f', 'lavfi',
                '-i', f'anullsrc=r=44100:cl=stereo:d={duration/1000}',
                '-c:a', 'libmp3lame',
                '-b:a', '192k',
                '-write_xing', '0',  # 某些版本可能不支持此选项
                output_path
            ]
            
            try:
                subprocess.run(cmd, check=True, capture_output=True, text=True)
            except subprocess.CalledProcessError:
                # 如果失败，尝试移除 -write_xing 选项
                cmd = [x for x in cmd if x not in ['-write_xing', '0']]
                subprocess.run(cmd, check=True, capture_output=True, text=True)
                
        except Exception as e:
            logger.error(f"创建静音文件时出错: {str(e)}")
            raise

    def _merge_files(self, file_list_path: str, output_path: str) -> None:
        """合并文件，处理不同版本的兼容性"""
        try:
            # 基础命令
            cmd = [
                'ffmpeg', '-y',
                '-f', 'concat',
                '-safe', '0',
                '-i', file_list_path,
                '-c', 'copy'
            ]
            
            # 检查是否支持某些新特性
            version_result = subprocess.run(['ffmpeg', '-version'], 
                                         capture_output=True, 
                                         text=True)
            version_info = version_result.stdout.lower()
            
            # 根据版本添加额外选项
            if 'enable-libmp3lame' in version_info:
                cmd.extend(['-c:a', 'libmp3lame', '-b:a', '192k'])
            
            # 添加输出路径
            cmd.append(output_path)
            
            # 执行命令
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                raise Exception(f"FFmpeg错误: {result.stderr}")
                
        except Exception as e:
            logger.error(f"合并文件时出错: {str(e)}")
            raise


class AudioMerger:
    def __init__(self):
        self.audio_files = []
        self.output_path = ""
