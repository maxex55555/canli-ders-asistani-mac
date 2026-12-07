import io
import os
import platform
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext
from PIL import Image
import mss


APP_TITLE = "Canlı Ders Asistanı (macOS)"
CAPTURE_PATH = os.path.join(os.path.expanduser("~"), "Desktop", "ders_ekrani.png")


def capture_screen_png() -> tuple[bytes, str]:
    """macOS üzerinde ana ekran görüntüsünü alır ve PNG baytları + dosya yolunu döndürür."""
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        shot = sct.grab(monitor)
        img = Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")

        # Görsel boyutunu makul seviyeye getir
        img.thumbnail((1600, 1600))

        # İsteğe bağlı: son yakalanan ekranı kaydet
        try:
            img.save(CAPTURE_PATH, format="PNG", optimize=True)
        except OSError:
            pass

        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True)
        return buf.getvalue(), CAPTURE_PATH


def generate_answer(image_bytes: bytes) -> str:
    """
    Kendi yapay zeka / API / soru-cevap mantığını bu fonksiyona ekleyebilirsin.
    Şu an örnek bir yanıt üretir.
    """
    size_kb = max(1, len(image_bytes) // 1024)
    return (
        f"Ekran başarıyla yakalandı (~{size_kb} KB PNG).\n"
        f"Sistem: {platform.system()} {platform.release()}\n"
        "Kendi API veya soru-cevap kodunu 'generate_answer' içine ekleyerek "
        "ekrandaki soruyu doğrudan analiz ettirebilirsin."
    )


class DersAsistaniApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("540x380")
        self.root.minsize(460, 320)

        self.header = tk.Label(
            root,
            text="Canlı Ders Asistanı",
            font=("Helvetica", 16, "bold"),
            pady=10,
        )
        self.header.pack()

        self.info_label = tk.Label(
            root,
            text="Mac'te ekran yakalama için Gizlilik ve Güvenlik > Ekran Kaydı izni açık olmalıdır.",
            font=("Helvetica", 11),
            wraplength=500,
        )
        self.info_label.pack(pady=(0, 10))

        self.btn_frame = tk.Frame(root)
        self.btn_frame.pack(pady=6)

        self.capture_btn = tk.Button(
            self.btn_frame,
            text="Ekranı Yakala ve Yanıtla",
            font=("Helvetica", 12, "bold"),
            command=self.on_capture_click,
            padx=14,
            pady=6,
        )
        self.capture_btn.pack()

        self.output_box = scrolledtext.ScrolledText(
            root,
            wrap=tk.WORD,
            font=("Menlo", 11),
            height=12,
            padx=10,
            pady=10,
        )
        self.output_box.pack(fill=tk.BOTH, expand=True, padx=14, pady=12)
        self._append_log("Hazır. Butona basarak ekranı yakalayabilirsin.\n")

    def _append_log(self, text: str) -> None:
        self.output_box.insert(tk.END, text + "\n")
        self.output_box.see(tk.END)

    def on_capture_click(self) -> None:
        self.capture_btn.config(state=tk.DISABLED, text="İşleniyor...")
        threading.Thread(target=self._process_capture, daemon=True).start()

    def _process_capture(self) -> None:
        try:
            img_bytes, saved_path = capture_screen_png()
            answer = generate_answer(img_bytes)
            msg = f"[Tamamlandı] Kayıt: {saved_path}\n{answer}\n"
        except Exception as exc:
            msg = (
                f"[Hata] {exc}\n"
                "Not: macOS'ta Ekran Kaydı izni verilmemişse ekran boş veya siyah gelebilir.\n"
            )

        self.root.after(0, self._finish_capture, msg)

    def _finish_capture(self, msg: str) -> None:
        self._append_log(msg)
        self.capture_btn.config(state=tk.NORMAL, text="Ekranı Yakala ve Yanıtla")


def main() -> None:
    root = tk.Tk()
    app = DersAsistaniApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
    