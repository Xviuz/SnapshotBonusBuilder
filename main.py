import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os
import shutil

ctk.set_appearance_mode("dark")

MAX_IMAGES = 100


class Trait:

    def __init__(self, label, internal, category):
        self.label = label
        self.internal = internal
        self.category = category


class ImageData:

    def __init__(self, path):

        self.path = path
        self.name = os.path.splitext(os.path.basename(path))[0]

        self.position = "default"
        self.type = "default"
        self.color = "default"

        self.tag1 = ""
        self.tag2 = ""
        self.tag3 = ""


class ModBuilder(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("Snapshot Mod Builder")
        self.geometry("1100x750")

        self.images = []
        self.traits = []

        self.mod_name = ctk.StringVar(value="new_mod")
        self.base_id = ctk.IntVar(value=104000)

        self.default_position = ctk.StringVar(value="upskirt")
        self.default_type = ctk.StringVar(value="plain")
        self.default_color = ctk.StringVar(value="black")

        self.range_label = None

        self.create_ui()

    def create_ui(self):

        top = ctk.CTkFrame(self)
        top.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(top, text="Mod Name").pack(side="left")

        ctk.CTkEntry(top, textvariable=self.mod_name, width=150).pack(side="left", padx=10)

        ctk.CTkLabel(top, text="Base ID").pack(side="left")

        base_entry = ctk.CTkEntry(top, textvariable=self.base_id, width=100)
        base_entry.pack(side="left", padx=5)
        base_entry.bind("<KeyRelease>", lambda e: self.update_range_preview())

        self.range_label = ctk.CTkLabel(top, text="Range: -")
        self.range_label.pack(side="left", padx=10)

        ctk.CTkButton(top, text="Load Images", command=self.load_images).pack(side="left", padx=10)

        ctk.CTkButton(top, text="Traits", command=self.trait_editor).pack(side="left", padx=10)

        ctk.CTkButton(top, text="Export Mod", command=self.export_mod).pack(side="right")

        defaults = ctk.CTkFrame(self)
        defaults.pack(fill="x", padx=10)

        ctk.CTkLabel(defaults, text="Default Position").pack(side="left")
        ctk.CTkEntry(defaults, textvariable=self.default_position, width=100).pack(side="left", padx=5)

        ctk.CTkLabel(defaults, text="Default Type").pack(side="left")
        ctk.CTkEntry(defaults, textvariable=self.default_type, width=100).pack(side="left", padx=5)

        ctk.CTkLabel(defaults, text="Default Color").pack(side="left")
        ctk.CTkEntry(defaults, textvariable=self.default_color, width=100).pack(side="left", padx=5)

        self.gallery = ctk.CTkScrollableFrame(self)
        self.gallery.pack(fill="both", expand=True, padx=10, pady=10)

    def load_images(self):

        paths = filedialog.askopenfilenames(
            filetypes=[("Images", "*.png *.jpg *.jpeg")]
        )

        if not paths:
            return

        remaining = MAX_IMAGES - len(self.images)

        if remaining <= 0:
            messagebox.showwarning(
                "Limit reached",
                f"You already loaded the maximum of {MAX_IMAGES} images."
            )
            return

        if len(paths) > remaining:
            messagebox.showwarning(
                "Too many images",
                f"You can only add {remaining} more images."
            )
            paths = paths[:remaining]

        for p in paths:
            self.images.append(ImageData(p))

        self.refresh_gallery()
        self.update_range_preview()

    def update_range_preview(self):

        if not self.images:
            self.range_label.configure(text="Range: -")
            return

        start = self.base_id.get()
        end = start + len(self.images) - 1

        self.range_label.configure(text=f"Range: {start}-{end}")

    def refresh_gallery(self):

        for widget in self.gallery.winfo_children():
            widget.destroy()

        for i, img_data in enumerate(self.images):

            frame = ctk.CTkFrame(self.gallery)
            frame.grid(row=i//4, column=i%4, padx=10, pady=10)

            img = Image.open(img_data.path)
            img.thumbnail((150,150))
            tkimg = ImageTk.PhotoImage(img)

            label = ctk.CTkLabel(frame, image=tkimg, text="")
            label.image = tkimg
            label.pack()

            ctk.CTkButton(
                frame,
                text="Edit",
                command=lambda d=img_data: self.edit_image(d)
            ).pack(pady=5)

    def edit_image(self, img_data):

        win = ctk.CTkToplevel(self)
        win.geometry("400x550")

        img = Image.open(img_data.path)
        img.thumbnail((300,300))
        tkimg = ImageTk.PhotoImage(img)

        lbl = ctk.CTkLabel(win, image=tkimg, text="")
        lbl.image = tkimg
        lbl.pack(pady=10)

        pos = ctk.StringVar(value=img_data.position)
        typ = ctk.StringVar(value=img_data.type)
        col = ctk.StringVar(value=img_data.color)

        ctk.CTkLabel(win, text="Position").pack()
        ctk.CTkEntry(win, textvariable=pos).pack()

        ctk.CTkLabel(win, text="Type").pack()
        ctk.CTkEntry(win, textvariable=typ).pack()

        ctk.CTkLabel(win, text="Color").pack()
        ctk.CTkEntry(win, textvariable=col).pack()

        def save():
            img_data.position = pos.get()
            img_data.type = typ.get()
            img_data.color = col.get()
            win.destroy()

        ctk.CTkButton(win, text="Save", command=save).pack(pady=15)

    def trait_editor(self):

        win = ctk.CTkToplevel(self)
        win.geometry("400x500")

        frame = ctk.CTkScrollableFrame(win)
        frame.pack(fill="both", expand=True)

        for t in self.traits:
            ctk.CTkLabel(frame, text=f"{t.label} ({t.internal})").pack()

        label = ctk.StringVar()
        internal = ctk.StringVar()
        category = ctk.StringVar()

        ctk.CTkLabel(win, text="Label").pack()
        ctk.CTkEntry(win, textvariable=label).pack()

        ctk.CTkLabel(win, text="Internal").pack()
        ctk.CTkEntry(win, textvariable=internal).pack()

        ctk.CTkLabel(win, text="Category").pack()
        ctk.CTkEntry(win, textvariable=category).pack()

        def add_trait():

            self.traits.append(
                Trait(label.get(), internal.get(), category.get())
            )

            win.destroy()
            self.trait_editor()

        ctk.CTkButton(win, text="Add Trait", command=add_trait).pack(pady=10)

    def export_mod(self):

        modname = self.mod_name.get()

        folder = filedialog.askdirectory()

        if not folder:
            return

        mod_folder = os.path.join(folder, modname)
        data_folder = os.path.join(mod_folder, "data")

        os.makedirs(data_folder, exist_ok=True)

        names = []

        for i, img in enumerate(self.images):

            new_name = f"{modname}_{i+1:03}.png"
            names.append(new_name.replace(".png",""))

            shutil.copy(img.path, os.path.join(data_folder, new_name))

        start = self.base_id.get()
        end = start + len(self.images) - 1

        ini_path = os.path.join(mod_folder, f"{modname}.ini")

        with open(ini_path, "w") as f:

            f.write("[Mod]\n")
            f.write(f"id={modname}\n")
            f.write(f"idrange={start}-{end}\n")
            f.write(f"title={modname}\n\n")

            f.write("[Defaults]\n")
            f.write(f"position={self.default_position.get()}\n")
            f.write(f"type={self.default_type.get()}\n")
            f.write(f"color={self.default_color.get()}\n\n")

            if self.traits:

                f.write("[Special Traits]\n")

                for t in self.traits:
                    f.write(
                        f'specialType="{t.label}",{t.internal},{t.category}\n'
                    )

                f.write("\n")

            f.write("[Photos]\n\n")

            f.write("names=" + ",".join(names) + "\n\n")

            for i, img in enumerate(self.images):

                name = names[i]

                if img.position != "default":
                    f.write(f"{name}.position={img.position}\n")

                if img.type != "default":
                    f.write(f"{name}.type={img.type}\n")

                if img.color != "default":
                    f.write(f"{name}.color={img.color}\n")

                f.write("\n")

        print("Mod exported!")


if __name__ == "__main__":

    app = ModBuilder()
    app.mainloop()
