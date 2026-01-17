import tkinter as tk
from tkinter import ttk, messagebox
import psutil
import os
import subprocess
import sys
from threading import Thread
import time

class GameBooster:
    def __init__(self, root):
        self.root = root
        self.root.title("Oyun Hızlandırıcı - Game Booster")
        self.root.geometry("700x600")
        self.root.resizable(False, False)
        
        # Renkler
        self.bg_color = "#1e1e1e"
        self.accent_color = "#00ff88"
        self.text_color = "#ffffff"
        self.card_color = "#2d2d2d"
        
        self.root.configure(bg=self.bg_color)
        
        # Ana başlık
        title_frame = tk.Frame(root, bg=self.bg_color)
        title_frame.pack(pady=20)
        
        title_label = tk.Label(
            title_frame,
            text="🎮 OYUN HIZLANDIRICI",
            font=("Arial", 24, "bold"),
            fg=self.accent_color,
            bg=self.bg_color
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Sistem Performansınızı Artırın",
            font=("Arial", 12),
            fg=self.text_color,
            bg=self.bg_color
        )
        subtitle_label.pack()
        
        # Sistem bilgileri çerçevesi
        info_frame = tk.Frame(root, bg=self.card_color, relief=tk.RAISED, bd=2)
        info_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # CPU ve RAM bilgileri
        self.cpu_label = tk.Label(
            info_frame,
            text="CPU Kullanımı: %0",
            font=("Arial", 11),
            fg=self.text_color,
            bg=self.card_color,
            anchor="w"
        )
        self.cpu_label.pack(pady=5, padx=15, fill=tk.X)
        
        self.ram_label = tk.Label(
            info_frame,
            text="RAM Kullanımı: %0 / 0 GB",
            font=("Arial", 11),
            fg=self.text_color,
            bg=self.card_color,
            anchor="w"
        )
        self.ram_label.pack(pady=5, padx=15, fill=tk.X)
        
        # Optimizasyon seçenekleri
        options_frame = tk.Frame(root, bg=self.bg_color)
        options_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        self.optimize_processes = tk.BooleanVar(value=True)
        self.optimize_ram = tk.BooleanVar(value=True)
        self.optimize_cpu = tk.BooleanVar(value=True)
        self.optimize_services = tk.BooleanVar(value=True)
        
        tk.Checkbutton(
            options_frame,
            text="Gereksiz İşlemleri Kapat",
            variable=self.optimize_processes,
            font=("Arial", 11),
            fg=self.text_color,
            bg=self.bg_color,
            selectcolor=self.card_color,
            activebackground=self.bg_color,
            activeforeground=self.text_color
        ).pack(anchor="w", pady=5)
        
        tk.Checkbutton(
            options_frame,
            text="RAM Temizleme",
            variable=self.optimize_ram,
            font=("Arial", 11),
            fg=self.text_color,
            bg=self.bg_color,
            selectcolor=self.card_color,
            activebackground=self.bg_color,
            activeforeground=self.text_color
        ).pack(anchor="w", pady=5)
        
        tk.Checkbutton(
            options_frame,
            text="CPU Öncelik Optimizasyonu",
            variable=self.optimize_cpu,
            font=("Arial", 11),
            fg=self.text_color,
            bg=self.bg_color,
            selectcolor=self.card_color,
            activebackground=self.bg_color,
            activeforeground=self.text_color
        ).pack(anchor="w", pady=5)
        
        tk.Checkbutton(
            options_frame,
            text="Windows Servis Optimizasyonu",
            variable=self.optimize_services,
            font=("Arial", 11),
            fg=self.text_color,
            bg=self.bg_color,
            selectcolor=self.card_color,
            activebackground=self.bg_color,
            activeforeground=self.text_color
        ).pack(anchor="w", pady=5)
        
        # Butonlar
        button_frame = tk.Frame(root, bg=self.bg_color)
        button_frame.pack(pady=20)
        
        self.boost_button = tk.Button(
            button_frame,
            text="🚀 HIZLANDIR",
            font=("Arial", 14, "bold"),
            bg=self.accent_color,
            fg="#000000",
            activebackground="#00cc70",
            activeforeground="#000000",
            relief=tk.FLAT,
            padx=30,
            pady=10,
            cursor="hand2",
            command=self.start_optimization
        )
        self.boost_button.pack(side=tk.LEFT, padx=10)
        
        self.restore_button = tk.Button(
            button_frame,
            text="↩️ GERİ AL",
            font=("Arial", 14, "bold"),
            bg="#ff4444",
            fg="#ffffff",
            activebackground="#cc0000",
            activeforeground="#ffffff",
            relief=tk.FLAT,
            padx=30,
            pady=10,
            cursor="hand2",
            command=self.restore_system
        )
        self.restore_button.pack(side=tk.LEFT, padx=10)
        
        # Durum çubuğu
        self.status_label = tk.Label(
            root,
            text="Hazır",
            font=("Arial", 10),
            fg=self.accent_color,
            bg=self.bg_color
        )
        self.status_label.pack(pady=10)
        
        # İşlem listesi (kapatılacak)
        self.processes_to_kill = [
            "chrome.exe", "firefox.exe", "msedge.exe", "discord.exe",
            "spotify.exe", "steam.exe", "skype.exe", "teams.exe",
            "zoom.exe", "notepad.exe", "winword.exe", "excel.exe",
            "powerpnt.exe", "outlook.exe", "onedrive.exe"
        ]
        
        # Servisler (durdurabilir)
        self.services_to_stop = [
            "Themes", "Spooler", "WSearch", "SysMain"
        ]
        
        # Sistem bilgilerini güncelle
        self.update_system_info()
        self.root.after(1000, self.update_system_info_loop)
    
    def update_system_info(self):
        try:
            # CPU kullanımı
            cpu_percent = psutil.cpu_percent(interval=0.1)
            self.cpu_label.config(text=f"CPU Kullanımı: %{cpu_percent:.1f}")
            
            # RAM kullanımı
            ram = psutil.virtual_memory()
            ram_percent = ram.percent
            ram_total_gb = ram.total / (1024**3)
            ram_used_gb = ram.used / (1024**3)
            self.ram_label.config(
                text=f"RAM Kullanımı: %{ram_percent:.1f} ({ram_used_gb:.1f} GB / {ram_total_gb:.1f} GB)"
            )
        except Exception as e:
            print(f"Bilgi güncelleme hatası: {e}")
    
    def update_system_info_loop(self):
        self.update_system_info()
        self.root.after(1000, self.update_system_info_loop)
    
    def start_optimization(self):
        """Optimizasyonu başlat"""
        self.status_label.config(text="Optimizasyon başlatılıyor...", fg=self.accent_color)
        self.boost_button.config(state=tk.DISABLED)
        
        # Thread'de çalıştır
        thread = Thread(target=self.optimize_system, daemon=True)
        thread.start()
    
    def optimize_system(self):
        """Sistem optimizasyonunu gerçekleştir"""
        try:
            killed_processes = []
            
            if self.optimize_processes.get():
                self.status_label.config(text="Gereksiz işlemler kapatılıyor...")
                killed_processes = self.kill_unnecessary_processes()
            
            if self.optimize_ram.get():
                self.status_label.config(text="RAM temizleniyor...")
                self.clear_ram()
            
            if self.optimize_cpu.get():
                self.status_label.config(text="CPU öncelikleri ayarlanıyor...")
                self.optimize_cpu_priority()
            
            if self.optimize_services.get():
                self.status_label.config(text="Windows servisleri optimize ediliyor...")
                self.optimize_services_func()
            
            # Başarı mesajı
            message = f"Optimizasyon tamamlandı!\n"
            if killed_processes:
                message += f"{len(killed_processes)} işlem kapatıldı."
            
            self.root.after(0, lambda: messagebox.showinfo("Başarılı", message))
            self.root.after(0, lambda: self.status_label.config(
                text="Optimizasyon tamamlandı!", fg=self.accent_color
            ))
            self.root.after(0, lambda: self.boost_button.config(state=tk.NORMAL))
            
        except Exception as e:
            error_msg = f"Optimizasyon sırasında hata: {str(e)}"
            self.root.after(0, lambda: messagebox.showerror("Hata", error_msg))
            self.root.after(0, lambda: self.status_label.config(
                text="Hata oluştu!", fg="#ff4444"
            ))
            self.root.after(0, lambda: self.boost_button.config(state=tk.NORMAL))
    
    def kill_unnecessary_processes(self):
        """Gereksiz işlemleri kapat"""
        killed = []
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    proc_name = proc.info['name'].lower()
                    if any(target.lower() in proc_name for target in self.processes_to_kill):
                        proc.kill()
                        killed.append(proc.info['name'])
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
        except Exception as e:
            print(f"İşlem kapatma hatası: {e}")
        
        return killed
    
    def clear_ram(self):
        """RAM temizleme (Windows için)"""
        try:
            if sys.platform == "win32":
                # Windows'ta RAM temizleme için
                subprocess.run(
                    ["powershell", "-Command", 
                     "[System.GC]::Collect(); [System.GC]::WaitForPendingFinalizers()"],
                    shell=True,
                    capture_output=True
                )
        except Exception as e:
            print(f"RAM temizleme hatası: {e}")
    
    def optimize_cpu_priority(self):
        """CPU önceliklerini optimize et"""
        try:
            # Mevcut işlemin önceliğini yükselt
            current_process = psutil.Process()
            current_process.nice(psutil.HIGH_PRIORITY_CLASS)
        except Exception as e:
            print(f"CPU öncelik hatası: {e}")
    
    def optimize_services_func(self):
        """Windows servislerini optimize et"""
        try:
            if sys.platform == "win32":
                for service in self.services_to_stop:
                    try:
                        subprocess.run(
                            ["net", "stop", service],
                            shell=True,
                            capture_output=True,
                            timeout=5
                        )
                    except:
                        pass
        except Exception as e:
            print(f"Servis optimizasyon hatası: {e}")
    
    def restore_system(self):
        """Sistem ayarlarını geri al"""
        try:
            self.status_label.config(text="Sistem ayarları geri alınıyor...", fg="#ffaa00")
            
            if sys.platform == "win32":
                # Servisleri başlat
                for service in self.services_to_stop:
                    try:
                        subprocess.run(
                            ["net", "start", service],
                            shell=True,
                            capture_output=True,
                            timeout=5
                        )
                    except:
                        pass
            
            self.status_label.config(text="Sistem ayarları geri alındı!", fg=self.accent_color)
            messagebox.showinfo("Bilgi", "Sistem ayarları geri alındı.")
        except Exception as e:
            messagebox.showerror("Hata", f"Geri alma sırasında hata: {str(e)}")

def main():
    # Yönetici hakları kontrolü
    try:
        is_admin = os.getuid() == 0 if hasattr(os, 'getuid') else False
    except:
        is_admin = False
    
    if sys.platform == "win32":
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
    
    root = tk.Tk()
    app = GameBooster(root)
    
    if not is_admin:
        messagebox.showwarning(
            "Uyarı",
            "Tam optimizasyon için uygulamayı yönetici olarak çalıştırmanız önerilir."
        )
    
    root.mainloop()

if __name__ == "__main__":
    main()
