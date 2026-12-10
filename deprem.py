import requests
from tkinter import *
from sqlite3 import *
from tkinter import messagebox
import re
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime, timedelta
#modüller için yapay  zeka kullandım
turkiyedeki_iller = [
    "Adana", "Adıyaman", "Afyonkarahisar", "Ağrı", "Aksaray", "Amasya", "Ankara", "Antalya", "Ardahan",
    "Artvin", "Aydın", "Balıkesir", "Bartın", "Batman", "Bayburt", "Bilecik", "Bingöl", "Bitlis", "Bolu",
    "Burdur", "Bursa", "Çanakkale", "Çankırı", "Çorum", "Denizli", "Diyarbakır", "Düzce", "Edirne",
    "Elazığ", "Erzincan", "Erzurum", "Eskişehir", "Gaziantep", "Giresun", "Hakkâri", "Hatay", "Iğdır",
    "Isparta", "Istanbul", "Izmir", "Kahramanmaraş", "Karabük", "Karaman", "Kars", "Kastamonu",
    "Kayseri", "Kilis", "Kırıkkale", "Kırklareli", "Kırşehir", "Kocaeli", "Konya", "Kütahya", "Malatya",
    "Manisa", "Mardin", "Mersin", "Muğla", "Muş", "Nevşehir", "Niğde", "Ordu", "Osmaniye", "Rize",
    "Sakarya", "Samsun", "Şanlıurfa", "Siirt", "Sinop", "Sivas", "Şırnak", "Tekirdağ", "Tokat",
    "Trabzon", "Tunceli", "Uşak", "Van", "Yalova", "Yozgat", "Zonguldak"
]
#il listesini internetten aldım
conn = connect("deprem_data.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS Earthquakes (
    ID TEXT PRIMARY KEY, 
    Province TEXT, 
    Location TEXT, 
    Magnitude REAL, 
    Depth REAL, 
    Date TEXT
)""")
conn.commit()

url = "https://deprem.afad.gov.tr/apiv2/event/filter" #API bağlantısı için yapay zeka kullandım

def il_bul(yer_metni):
    bulunan = re.search(r'\((.*?)\)', yer_metni)
    if bulunan:
        il_adi = bulunan.group(1).strip()
        if il_adi:
            il_adi = il_adi[0].upper() + il_adi[1:].lower()
        tr_map = {"i": "İ", "ı": "I"}
        if il_adi and il_adi[0] in tr_map:
            il_adi = tr_map[il_adi[0]] + il_adi[1:]
        return il_adi
    return "Diğer"

from datetime import datetime, timedelta

def sync():
    try:
        end = datetime.now()
        start = end - timedelta(days=7)
        
        params = {
            "start": start.strftime("%Y-%m-%dT%H:%M:%S"),
            "end":   end.strftime("%Y-%m-%dT%H:%M:%S"),
            "orderby": "timedesc",
            "limit": 10000
        }
        
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        earthquakes = response.json() 
        
        if not earthquakes or not isinstance(earthquakes, list):
            messagebox.showwarning("Veri Yok", "API'den veri alınamadı.")
            return
        
        new_records = 0
        for eq in earthquakes:
            try:
                eq_id    = str(eq.get("eventID") or eq.get("id", ""))
                yer      = eq.get("location", "Bilinmiyor")
                il       = il_bul(yer)
                mag      = float(eq.get("magnitude") or 0)
                depth    = float(eq.get("depth") or 0)
                tarih    = eq.get("eventDate") or eq.get("date", "")

                if not eq_id:
                    continue

                cur.execute(
                    "INSERT OR IGNORE INTO Earthquakes VALUES (?,?,?,?,?,?)",
                    [eq_id, il, yer, mag, depth, tarih]
                )
                if cur.rowcount > 0:
                    new_records += 1

            except (ValueError, TypeError) as e:
                print(f"Satır atlandı: {e} | Veri: {eq}")
                continue

        conn.commit()
        statustext.set(f"Senkronizasyon Başarılı! {new_records} yeni deprem eklendi.")
        messagebox.showinfo("Başarılı", f"{new_records} yeni kayıt eklendi.")

    except requests.exceptions.ConnectionError:
        messagebox.showerror("Bağlantı Hatası", "İnternet bağlantısı kurulamadı.")
    except requests.exceptions.Timeout:
        messagebox.showerror("Zaman Aşımı", "API yanıt vermedi.")
    except requests.exceptions.HTTPError as e:
        messagebox.showerror("HTTP Hatası", f"Sunucu hatası: {e}")
    except ValueError as e:
        messagebox.showerror("JSON Hatası", f"API yanıtı hatalı:\n{e}")
    except Exception as e:
        messagebox.showerror("Beklenmedik Hata", f"{type(e).__name__}: {e}")

def getEarthquakes():
    try:
        secilen_il = citylb.selection_get()
        cur.execute("SELECT * FROM Earthquakes WHERE Province=? ORDER BY Date ASC", (secilen_il,))
        rows = cur.fetchall()
        
        lb.delete(0, END)
            
        if not rows:
            defstr.set("Bu ile ait kayıtlı deprem bulunamadı.")
            statustext.set(f"{secilen_il} için veri tabanında kayıt yok.")
            ax.clear()
            ax.set_title(f"{secilen_il} - Deprem Verisi Yok")
            canvas.draw()
            return
            
        max_mag = rows[0][3]
        min_mag = rows[0][3]
        tarihler = []
        buyuklukler = []
        
        for r in rows:
            lb.insert(END, f"{r[5]} / {r[2]} / Mw:{r[3]} / {r[4]}km")
            tarihler.append(r[5].split(" ")[0])
            buyuklukler.append(r[3])
            if r[3] > max_mag: max_mag = r[3]
            if r[3] < min_mag: min_mag = r[3]
            
        defstr.set(f"En Büyük Deprem = {max_mag} | En Küçük Deprem = {min_mag}")
        statustext.set(f"Son incelenen il: {secilen_il} (Toplam {len(rows)} kayıt)")
        
        ax.clear()
        ax.plot(tarihler, buyuklukler, marker='o', linestyle='-', color='red', linewidth=2)
        ax.set_title(f"{secilen_il} İli Deprem Analiz Grafiği", fontsize=10, fontweight='bold')
        ax.set_xlabel("Tarih")
        ax.set_ylabel("Büyüklük (Mw)")
        ax.grid(True, linestyle='--', alpha=0.5)
        
        if len(tarihler) > 10:
            step = len(tarihler) // 10
            ax.set_xticks(range(0, len(tarihler), step))
            ax.set_xticklabels([tarihler[i] for i in range(0, len(tarihler), step)],
                               rotation=30, ha='right', fontsize=8)
        else:
            plt.setp(ax.get_xticklabels(), rotation=30, ha='right', fontsize=8)
            
        fig.tight_layout()
        canvas.draw()
        
    except TclError:
        messagebox.showinfo("Uyarı", "Lütfen listeden bir il seçiniz.")

def getcities():
    input_text = search.get().lower()
    citylb.delete(0, END)
    for city in turkiyedeki_iller:
        if input_text in city.lower():
            citylb.insert(END, city)
def grup_anahtari(tarih_str, mod):
    try:
        tarih_str = tarih_str.replace("T", " ")
        dt = datetime.strptime(tarih_str[:19], "%Y-%m-%d %H:%M:%S")
        if mod == "Saatlik":
            return dt.strftime("%Y-%m-%d %H:00")
        elif mod == "Günlük":
            return dt.strftime("%Y-%m-%d")
        elif mod == "Aylık":
            return dt.strftime("%Y-%m")
    except Exception:
        return tarih_str[:10]

win = Tk()
win.title("Türkiye Deprem Analiz Paneli")
win.geometry("1100x550")
win.resizable(False, False)

try:
    icon = PhotoImage(file="icon.png")
    win.iconphoto(False, icon)
except:
    pass

statustext = StringVar(value="Sistem Hazır. Lütfen veri çekmek için 'Senkronize Et' butonuna basınız.")
status = Label(win, textvariable=statustext, font="Calibri 16 bold", bg="darkred", fg="white")
status.pack(side=TOP, fill="x")

frame = Frame(win, bg="gray")
frame.pack(fill="x", pady=2)

search = Entry(frame, width=30)
search.pack(side=LEFT, padx=10, pady=5)

searchBtn = Button(frame, text="İl Ara", command=getcities, bg="lightgray")
searchBtn.pack(side=LEFT, padx=5)

main_frame = Frame(win)
main_frame.pack(fill="both", expand=True)

citylb = Listbox(main_frame, width=25, height=20, selectmode=SINGLE)
for city in turkiyedeki_iller:
    citylb.insert(END, city)
citylb.pack(side=LEFT, padx=10, pady=10, fill="y")

lb = Listbox(main_frame, width=50, height=20)
lb.pack(side=LEFT, padx=10, pady=10, fill="y")

chart_frame = Frame(main_frame, width=400, height=300, bg="white",
                    highlightbackground="black", highlightthickness=1)
chart_frame.pack(side=LEFT, padx=10, pady=10, fill="both", expand=True)

fig, ax = plt.subplots(figsize=(4, 3), dpi=100)
canvas = FigureCanvasTkAgg(fig, master=chart_frame)
canvas.get_tk_widget().pack(fill="both", expand=True)

frm0 = Frame(win, bg="lightgray")
frm0.pack(side=BOTTOM, fill="x")

defstr = StringVar(value="En Büyük / En Küçük Deprem İstatistikleri burada görünecek.")
tempstatus = Label(frm0, textvariable=defstr, bg="lightgray", font="Calibri 12 italic")
tempstatus.pack(side=TOP, fill="x", pady=2)

btn = Button(frm0, text="Depremleri Listele ve Grafik Çiz", command=getEarthquakes,
             bg="darkred", fg="white", font="Arial 10 bold")
btn.pack(side=RIGHT, padx=20, pady=5)

cmdSync = Button(frm0, text="Verileri API'den Senkronize Et", command=sync,
                 bg="green", fg="white", font="Arial 10 bold")
cmdSync.pack(side=RIGHT, padx=10, pady=5)

win.mainloop()