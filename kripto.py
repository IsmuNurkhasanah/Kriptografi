# Vigenere + XOR + LSB + Base64
from tkinter import *
from tkinter import ttk, filedialog, messagebox
import base64
from PIL import Image

# ---------- Algoritma Vigenere ----------
def vigenere_encrypt(plain_text, key):
    result = ""
    key = key.lower()
    key_index = 0
    for char in plain_text:
        if char.isalpha():
            shift = ord(key[key_index % len(key)]) - ord('a')
            base = ord('A') if char.isupper() else ord('a')
            result += chr((ord(char) - base + shift) % 26 + base)
            key_index += 1
        else:
            result += char
    return result

def vigenere_decrypt(cipher_text, key):
    result = ""
    key = key.lower()
    key_index = 0
    for char in cipher_text:
        if char.isalpha():
            shift = ord(key[key_index % len(key)]) - ord('a')
            base = ord('A') if char.isupper() else ord('a')
            result += chr((ord(char) - base - shift) % 26 + base)
            key_index += 1
        else:
            result += char
    return result

# ---------- Algoritma XOR ----------
def xor_encrypt_decrypt(data_bytes: bytes, key):
    if isinstance(key, int):
        key_bytes = bytes([key])
    elif isinstance(key, str):
        if key.isdigit():
            key_bytes = bytes([int(key)])
        else:
            key_bytes = key.encode('utf-8')
    else:
        raise TypeError("Key harus int atau str")

    res = bytearray(len(data_bytes))
    klen = len(key_bytes)
    for i, b in enumerate(data_bytes):
        k = key_bytes[i % klen]
        res[i] = b ^ k
    return bytes(res)

# ---------- Steganografi LSB ----------
def hide_text_in_image(image_path, text, output_path):
    img = Image.open(image_path)
    binary_text = ''.join(format(ord(i), '08b') for i in text)
    binary_text += '11111111'  # Penanda akhir teks (8 bit)
    data_index = 0
    img_data = list(img.getdata())

    new_data = []
    for pixel in img_data:
        new_pixel = list(pixel)
        for n in range(3):  # RGB
            if data_index < len(binary_text):
                new_pixel[n] = (new_pixel[n] & ~1) | int(binary_text[data_index])
                data_index += 1
        new_data.append(tuple(new_pixel))
    img.putdata(new_data)
    img.save(output_path)
    return True

def extract_text_from_image(image_path):
    img = Image.open(image_path)
    img_data = list(img.getdata())
    binary_text = ''
    for pixel in img_data:
        for n in range(3):
            binary_text += str(pixel[n] & 1)

    chars = [binary_text[i:i + 8] for i in range(0, len(binary_text), 8)]
    text = ''
    for c in chars:
        if c == '11111111':  # penanda akhir 8 bit
            break
        text += chr(int(c, 2))
    return text

# ---------- GUI ----------
def encrypt_and_hide():
    plain = entry_plain.get("1.0", END).strip()
    key_vig = entry_vig.get().strip()
    key_xor = entry_xor.get().strip()
    if not plain or not key_vig or not key_xor:
        messagebox.showerror("Error", "Semua field harus diisi!")
        return
    img_path = filedialog.askopenfilename(title="Pilih gambar PNG", filetypes=[("PNG files", "*.png")])
    if not img_path:
        return

    vig_enc = vigenere_encrypt(plain, key_vig)
    xor_enc = xor_encrypt_decrypt(vig_enc.encode('utf-8'), key_xor)
    cipher_b64 = base64.b64encode(xor_enc).decode('utf-8')

    save_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png")])
    if not save_path:
        return

    try:
        hide_text_in_image(img_path, cipher_b64, save_path)
        text_result_enc.config(state='normal')
        text_result_enc.delete("1.0", END)
        text_result_enc.insert(END, cipher_b64)
        text_result_enc.config(state='disabled')
        messagebox.showinfo("Sukses", f"Data berhasil disembunyikan!\nDisimpan ke: {save_path}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def extract_and_decrypt():
    key_vig = entry_vig_dec.get().strip()
    key_xor = entry_xor_dec.get().strip()
    if not key_vig or not key_xor:
        messagebox.showerror("Error", "Isi semua key untuk dekripsi!")
        return
    img_path = filedialog.askopenfilename(title="Pilih gambar PNG", filetypes=[("PNG files", "*.png")])
    if not img_path:
        return

    try:
        cipher_b64 = extract_text_from_image(img_path)
        xor_dec = base64.b64decode(cipher_b64.encode('utf-8'))
        xor_plain = xor_encrypt_decrypt(xor_dec, key_xor)
        vig_dec = vigenere_decrypt(xor_plain.decode('utf-8'), key_vig)
        text_result_dec.config(state='normal')
        text_result_dec.delete("1.0", END)
        text_result_dec.insert(END, vig_dec)
        text_result_dec.config(state='disabled')
        messagebox.showinfo("Sukses", "Pesan berhasil diekstrak dan didekripsi!")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ---------- Setup GUI ----------
root = Tk()
root.title("🔐 Enkripsi + Steganografi (Vigenere + XOR)")
root.geometry("700x500")
root.configure(bg="#F2F2F2")

style = ttk.Style()
style.theme_use("clam")
style.configure("TNotebook", background="#E0E0E0")
style.configure("TNotebook.Tab", padding=[15, 8], background="#CFCFCF", font=("Segoe UI", 10))
style.map("TNotebook.Tab", background=[("selected", "#B0B0B0")])
style.configure("TFrame", background="#E0E0E0")
style.configure("TLabel", background="#E0E0E0", font=("Segoe UI", 10))
style.configure("TButton", background="#555", foreground="white", font=("Segoe UI", 10, "bold"))
style.map("TButton", background=[("active", "#9E9E9E")])

notebook = ttk.Notebook(root)
tab_encrypt = ttk.Frame(notebook)
tab_decrypt = ttk.Frame(notebook)
notebook.add(tab_encrypt, text="🔒 Enkripsi")
notebook.add(tab_decrypt, text="🔓 Dekripsi")
notebook.pack(expand=1, fill="both")

# ----- Tab Enkripsi -----
ttk.Label(tab_encrypt, text="Plain Text:").pack(pady=5)
entry_plain = Text(tab_encrypt, height=5, width=60, bg="#FFFFFF")
entry_plain.pack()

ttk.Label(tab_encrypt, text="Key Vigenere:").pack(pady=5)
entry_vig = Entry(tab_encrypt, width=40)
entry_vig.pack()

ttk.Label(tab_encrypt, text="Key XOR:").pack(pady=5)
entry_xor = Entry(tab_encrypt, width=40)
entry_xor.pack()

ttk.Button(tab_encrypt, text="Enkripsi & Sembunyikan ke Gambar", command=encrypt_and_hide).pack(pady=10)

ttk.Label(tab_encrypt, text="Hasil Enkripsi (Base64):").pack(pady=5)
text_result_enc = Text(tab_encrypt, height=5, width=60, bg="#FFFFFF", fg="#853131", state='disabled')
text_result_enc.pack(pady=5)

# ----- Tab Dekripsi -----
ttk.Label(tab_decrypt, text="Key Vigenere:").pack(pady=5)
entry_vig_dec = Entry(tab_decrypt, width=40)
entry_vig_dec.pack()

ttk.Label(tab_decrypt, text="Key XOR:").pack(pady=5)
entry_xor_dec = Entry(tab_decrypt, width=40)
entry_xor_dec.pack()

ttk.Button(tab_decrypt, text="Ekstrak & Dekripsi dari Gambar", command=extract_and_decrypt).pack(pady=10)

ttk.Label(tab_decrypt, text="Hasil Dekripsi:").pack(pady=5)
text_result_dec = Text(tab_decrypt, height=5, width=60, bg="#333", fg="#00ffcc", state='disabled')
text_result_dec.pack(pady=5)

root.mainloop()
