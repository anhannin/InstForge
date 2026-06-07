from __future__ import annotations

import queue
import threading
import webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .core.config import AppSettings
from .core.pipeline import InstPipeline, JobRequest

QUALITY_PRESETS = {
    '최고품질 - RoFormer Ensemble (보컬 잔여물 최소)': 'instrumental_clean',
    '균형 - RoFormer Ensemble': 'instrumental_balanced',
    '풍성함 - RoFormer Ensemble': 'instrumental_full',
    '저사양 - 빠른 Ensemble': 'instrumental_low_resource',
}


class InstMakerApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title('Inst Maker - Local AI Instrumental Generator')
        self.geometry('900x720')
        self.minsize(820, 650)
        self.configure(bg='#141821')

        self.message_queue: queue.Queue[tuple[str, object]] = queue.Queue()
        self.worker: threading.Thread | None = None
        self.last_output: Path | None = None

        self.source_type = tk.StringVar(value='url')
        self.url_var = tk.StringVar()
        self.file_var = tk.StringVar()
        self.title_var = tk.StringVar()
        defaults = AppSettings.defaults()
        self.output_dir_var = tk.StringVar(value=str(defaults.output_dir))
        self.output_format_var = tk.StringVar(value='MP3')
        self.bitrate_var = tk.StringVar(value='320k')
        self.quality_var = tk.StringVar(value=list(QUALITY_PRESETS.keys())[0])
        self.keep_intermediate_var = tk.BooleanVar(value=False)

        self._setup_style()
        self._build_ui()
        self.after(100, self._poll_queue)

    def _setup_style(self) -> None:
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('.', background='#141821', foreground='#e8edf7', fieldbackground='#202636')
        style.configure('TFrame', background='#141821')
        style.configure('Card.TFrame', background='#1b2130', relief='flat')
        style.configure('TLabel', background='#141821', foreground='#e8edf7')
        style.configure('Card.TLabel', background='#1b2130', foreground='#e8edf7')
        style.configure('Muted.TLabel', background='#1b2130', foreground='#9aa8bd')
        style.configure('Title.TLabel', background='#141821', foreground='#ffffff', font=('DejaVu Sans', 22, 'bold'))
        style.configure('Accent.TButton', background='#6d7cff', foreground='#ffffff', font=('DejaVu Sans', 12, 'bold'), padding=10)
        style.map('Accent.TButton', background=[('active', '#8591ff'), ('disabled', '#384060')])
        style.configure('TButton', background='#2a3347', foreground='#e8edf7', padding=8)
        style.configure('TRadiobutton', background='#1b2130', foreground='#e8edf7')
        style.configure('TCheckbutton', background='#1b2130', foreground='#e8edf7')
        style.configure('TCombobox', fieldbackground='#202636', background='#202636', foreground='#e8edf7')
        style.configure('Horizontal.TProgressbar', background='#6d7cff', troughcolor='#2a3347')

    def _card(self, parent: ttk.Frame, row: int, title: str) -> ttk.Frame:
        card = ttk.Frame(parent, style='Card.TFrame', padding=18)
        card.grid(row=row, column=0, sticky='ew', pady=(0, 14))
        card.columnconfigure(1, weight=1)
        ttk.Label(card, text=title, style='Card.TLabel', font=('DejaVu Sans', 13, 'bold')).grid(row=0, column=0, columnspan=3, sticky='w', pady=(0, 12))
        return card

    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=24)
        root.pack(fill='both', expand=True)
        root.columnconfigure(0, weight=1)

        ttk.Label(root, text='Inst Maker', style='Title.TLabel').grid(row=0, column=0, sticky='w')
        ttk.Label(root, text='YouTube 링크나 로컬 음원을 로컬 AI로 instrumental 분리합니다.', foreground='#9aa8bd', background='#141821').grid(row=1, column=0, sticky='w', pady=(2, 18))

        source = self._card(root, 2, '1. 소스 선택')
        ttk.Radiobutton(source, text='YouTube 링크', variable=self.source_type, value='url').grid(row=1, column=0, sticky='w')
        ttk.Entry(source, textvariable=self.url_var).grid(row=1, column=1, sticky='ew', padx=10)
        ttk.Radiobutton(source, text='로컬 파일', variable=self.source_type, value='file').grid(row=2, column=0, sticky='w', pady=(10, 0))
        ttk.Entry(source, textvariable=self.file_var).grid(row=2, column=1, sticky='ew', padx=10, pady=(10, 0))
        ttk.Button(source, text='파일 선택', command=self._choose_file).grid(row=2, column=2, pady=(10, 0))
        ttk.Label(source, text='결과 파일명(비워두면 영상/파일 제목 사용)', style='Muted.TLabel').grid(row=3, column=0, sticky='w', pady=(12, 0))
        ttk.Entry(source, textvariable=self.title_var).grid(row=3, column=1, columnspan=2, sticky='ew', padx=10, pady=(12, 0))

        output = self._card(root, 3, '2. 출력 설정')
        ttk.Label(output, text='저장 폴더', style='Card.TLabel').grid(row=1, column=0, sticky='w')
        ttk.Entry(output, textvariable=self.output_dir_var).grid(row=1, column=1, sticky='ew', padx=10)
        ttk.Button(output, text='찾기', command=self._choose_output_dir).grid(row=1, column=2)
        ttk.Label(output, text='출력 형식', style='Card.TLabel').grid(row=2, column=0, sticky='w', pady=(12, 0))
        ttk.Combobox(output, textvariable=self.output_format_var, values=['MP3', 'FLAC', 'WAV'], state='readonly', width=12).grid(row=2, column=1, sticky='w', padx=10, pady=(12, 0))
        ttk.Label(output, text='MP3 음질', style='Card.TLabel').grid(row=3, column=0, sticky='w', pady=(12, 0))
        ttk.Combobox(output, textvariable=self.bitrate_var, values=['128k', '192k', '256k', '320k'], state='readonly', width=12).grid(row=3, column=1, sticky='w', padx=10, pady=(12, 0))

        quality = self._card(root, 4, '3. AI 분리 품질')
        ttk.Combobox(quality, textvariable=self.quality_var, values=list(QUALITY_PRESETS.keys()), state='readonly').grid(row=1, column=0, columnspan=3, sticky='ew')
        ttk.Checkbutton(quality, text='중간 파일 보존(WAV/FLAC 디버그용)', variable=self.keep_intermediate_var).grid(row=2, column=0, columnspan=3, sticky='w', pady=(12, 0))
        ttk.Label(quality, text='첫 실행에는 AI 모델을 다운로드하므로 인터넷과 시간이 필요합니다. 이후에는 로컬 모델을 재사용합니다.', style='Muted.TLabel').grid(row=3, column=0, columnspan=3, sticky='w', pady=(10, 0))

        action = ttk.Frame(root)
        action.grid(row=5, column=0, sticky='ew', pady=(2, 14))
        action.columnconfigure(0, weight=1)
        self.start_button = ttk.Button(action, text='시작하기', style='Accent.TButton', command=self._start)
        self.start_button.grid(row=0, column=0, sticky='ew')
        ttk.Button(action, text='결과 폴더 열기', command=self._open_output_dir).grid(row=0, column=1, padx=(12, 0))

        log_card = self._card(root, 6, '진행 상황')
        self.progress = ttk.Progressbar(log_card, mode='indeterminate')
        self.progress.grid(row=1, column=0, columnspan=3, sticky='ew', pady=(0, 10))
        self.log = tk.Text(log_card, height=12, bg='#0f1320', fg='#d9e2f2', insertbackground='#ffffff', relief='flat', wrap='word')
        self.log.grid(row=2, column=0, columnspan=3, sticky='nsew')
        log_card.rowconfigure(2, weight=1)

    def _choose_file(self) -> None:
        path = filedialog.askopenfilename(filetypes=[('Audio files', '*.mp3 *.wav *.flac *.m4a *.ogg'), ('All files', '*.*')])
        if path:
            self.file_var.set(path)
            self.source_type.set('file')

    def _choose_output_dir(self) -> None:
        path = filedialog.askdirectory()
        if path:
            self.output_dir_var.set(path)

    def _append_log(self, message: str) -> None:
        self.log.insert('end', message + '\n')
        self.log.see('end')

    def _start(self) -> None:
        if self.worker and self.worker.is_alive():
            return
        source_type = self.source_type.get()
        source = self.url_var.get().strip() if source_type == 'url' else self.file_var.get().strip()
        if not source:
            messagebox.showerror('소스 필요', 'YouTube 링크 또는 로컬 파일을 입력하세요.')
            return

        settings = AppSettings(
            app_dir=AppSettings.defaults().app_dir,
            output_dir=Path(self.output_dir_var.get()).expanduser(),
            model_preset=QUALITY_PRESETS[self.quality_var.get()],
            output_format=self.output_format_var.get(),
            mp3_bitrate=self.bitrate_var.get(),
            keep_intermediate=self.keep_intermediate_var.get(),
        )
        request = JobRequest(source_type=source_type, source=source, title=self.title_var.get())
        pipeline = InstPipeline(settings)

        self.log.delete('1.0', 'end')
        self.start_button.configure(state='disabled')
        self.progress.start(10)
        self._append_log('작업 시작...')

        def work() -> None:
            try:
                output = pipeline.run(request, progress=lambda msg: self.message_queue.put(('log', msg)))
                self.message_queue.put(('done', output))
            except Exception as exc:
                self.message_queue.put(('error', exc))

        self.worker = threading.Thread(target=work, daemon=True)
        self.worker.start()

    def _poll_queue(self) -> None:
        try:
            while True:
                kind, payload = self.message_queue.get_nowait()
                if kind == 'log':
                    self._append_log(str(payload))
                elif kind == 'done':
                    self.last_output = Path(payload)
                    self.progress.stop()
                    self.start_button.configure(state='normal')
                    self._append_log(f'완료: {payload}')
                    messagebox.showinfo('완료', f'inst 생성 완료:\n{payload}')
                elif kind == 'error':
                    self.progress.stop()
                    self.start_button.configure(state='normal')
                    self._append_log(f'오류: {payload}')
                    messagebox.showerror('오류', str(payload))
        except queue.Empty:
            pass
        self.after(100, self._poll_queue)

    def _open_output_dir(self) -> None:
        path = Path(self.output_dir_var.get()).expanduser()
        path.mkdir(parents=True, exist_ok=True)
        webbrowser.open(path.resolve().as_uri())


def main() -> None:
    app = InstMakerApp()
    app.mainloop()


if __name__ == '__main__':
    main()
