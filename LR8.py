import math
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk, ImageDraw


class SimpleImageInterpolationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Интерполяция изображений")
        self.root.geometry("1100x750")

        self.original_image = None
        self.transformed_image = None
        self.image_size = 300
        self.tk_original = None
        self.tk_transformed = None

        self.setup_ui()
        self.create_default_image()

    def setup_ui(self):
        control_frame = ttk.Frame(self.root, padding="10")
        control_frame.pack(side=tk.LEFT, fill=tk.Y)

        image_frame = ttk.Frame(self.root, padding="10")
        image_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        transform_frame = ttk.LabelFrame(control_frame, text="Параметры", padding="10")
        transform_frame.pack(fill=tk.X, pady=5)

        ttk.Label(transform_frame, text="Масштаб X:").grid(row=0, column=0, sticky=tk.W)
        self.scale_x = tk.DoubleVar(value=1.0)
        ttk.Scale(transform_frame, from_=0.1, to=3.0, variable=self.scale_x,
                  orient=tk.HORIZONTAL, command=self.on_parameter_change).grid(row=0, column=1, sticky=tk.EW)

        ttk.Label(transform_frame, text="Масштаб Y:").grid(row=1, column=0, sticky=tk.W)
        self.scale_y = tk.DoubleVar(value=1.0)
        ttk.Scale(transform_frame, from_=0.1, to=3.0, variable=self.scale_y,
                  orient=tk.HORIZONTAL, command=self.on_parameter_change).grid(row=1, column=1, sticky=tk.EW)

        ttk.Label(transform_frame, text="Поворот (°):").grid(row=2, column=0, sticky=tk.W)
        self.rotation = tk.DoubleVar(value=0.0)
        ttk.Scale(transform_frame, from_=-180, to=180, variable=self.rotation,
                  orient=tk.HORIZONTAL, command=self.on_parameter_change).grid(row=2, column=1, sticky=tk.EW)

        ttk.Label(transform_frame, text="Скос X:").grid(row=3, column=0, sticky=tk.W)
        self.skew_x = tk.DoubleVar(value=0.0)
        ttk.Scale(transform_frame, from_=-1.0, to=1.0, variable=self.skew_x,
                  orient=tk.HORIZONTAL, command=self.on_parameter_change).grid(row=3, column=1, sticky=tk.EW)

        ttk.Label(transform_frame, text="Скос Y:").grid(row=4, column=0, sticky=tk.W)
        self.skew_y = tk.DoubleVar(value=0.0)
        ttk.Scale(transform_frame, from_=-1.0, to=1.0, variable=self.skew_y,
                  orient=tk.HORIZONTAL, command=self.on_parameter_change).grid(row=4, column=1, sticky=tk.EW)

        interp_frame = ttk.LabelFrame(control_frame, text="Метод интерполяции", padding="10")
        interp_frame.pack(fill=tk.X, pady=5)

        self.interp_method = tk.StringVar(value="nearest")
        ttk.Radiobutton(interp_frame, text="Ближайший сосед",
                        variable=self.interp_method, value="nearest",
                        command=self.on_parameter_change).pack(anchor=tk.W)
        ttk.Radiobutton(interp_frame, text="Билинейная",
                        variable=self.interp_method, value="bilinear",
                        command=self.on_parameter_change).pack(anchor=tk.W)
        ttk.Radiobutton(interp_frame, text="Бикубическая",
                        variable=self.interp_method, value="bicubic",
                        command=self.on_parameter_change).pack(anchor=tk.W)

        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill=tk.X, pady=10)

        ttk.Button(button_frame, text="Сбросить преобразования",
                   command=self.create_test_image).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Загрузить изображение",
                   command=self.load_image).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Сбросить параметры",
                   command=self.reset_transform).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Сохранить преобразованное изображение",
                   command=self.save_image).pack(fill=tk.X, pady=2)

        stats_frame = ttk.LabelFrame(control_frame, text="Статистика", padding="10")
        stats_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.stats_text = tk.Text(stats_frame, height=15, width=35)
        scrollbar = ttk.Scrollbar(stats_frame, orient=tk.VERTICAL, command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=scrollbar.set)
        self.stats_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        images_frame = ttk.Frame(image_frame)
        images_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(images_frame, text="Исходное изображение",
                  font=('Arial', 12, 'bold')).pack(pady=5)
        self.original_label = ttk.Label(images_frame)
        self.original_label.pack(pady=10)

        ttk.Label(images_frame, text="Преобразованное изображение",
                  font=('Arial', 12, 'bold')).pack(pady=5)
        self.transformed_label = ttk.Label(images_frame)
        self.transformed_label.pack(pady=10)

    def create_default_image(self):
        self.original_image = self.create_test_pattern()
        self.transformed_image = self.original_image.copy()
        self.update_display()

    def create_test_pattern(self):
        size = self.image_size
        image = Image.new('RGB', (size, size), color='white')
        draw = ImageDraw.Draw(image)

        for i in range(size):
            for j in range(size):
                r = (i * 2) % 256
                g = (j * 3) % 256
                b = ((i + j) * 2) % 256
                draw.point((i, j), (r, g, b))

        center = size // 2

        draw.rectangle([center - 50, center - 50, center + 50, center + 50],
                       outline=(255, 0, 0), fill=(255, 128, 128))

        draw.ellipse([center - 30, center - 30, center + 30, center + 30],
                     outline=(0, 255, 0), fill=(128, 255, 128))

        for i in range(0, size, 30):
            draw.line([(i, 0), (i, size)], fill=(0, 0, 255))
            draw.line([(0, i), (size, i)], fill=(0, 0, 255))

        return image

    def create_test_image(self):
        self.original_image = self.create_test_pattern()
        self.apply_transform()
        messagebox.showinfo("Успех", "Сброшены преобразования!")

    def load_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff")]
        )
        if file_path:
            image = Image.open(file_path).convert('RGB')
            image = image.resize((self.image_size, self.image_size))
            self.original_image = image
            self.apply_transform()
            messagebox.showinfo("Успех", "Изображение загружено")

    def save_image(self):
        if self.transformed_image is None:
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[
                ("PNG files", "*.png"),
                ("PPM files", "*.ppm"),
                ("All files", "*.*")
            ],
            title="Сохранить преобразованное изображение"
        )

        if file_path:
            if file_path.lower().endswith('.ppm'):
                self.transformed_image.save(file_path, 'PPM')
            else:
                self.transformed_image.save(file_path, 'PNG')

            messagebox.showinfo("Успех", f"Изображение сохранено как {file_path}")

    def reset_transform(self):
        self.scale_x.set(1.0)
        self.scale_y.set(1.0)
        self.rotation.set(0.0)
        self.skew_x.set(0.0)
        self.skew_y.set(0.0)
        self.apply_transform()

    def on_parameter_change(self, *args):
        self.apply_transform()

    def nearest_neighbor_interpolation(self, image, x, y):
        width, height = image.size
        x_round = int(round(x))
        y_round = int(round(y))

        if 0 <= x_round < width and 0 <= y_round < height:
            return image.getpixel((x_round, y_round))
        else:
            return (0, 0, 0)

    def bilinear_interpolation(self, image, x, y):
        width, height = image.size

        x_floor = int(x)
        y_floor = int(y)

        if x_floor < 0 or x_floor >= width - 1 or y_floor < 0 or y_floor >= height - 1:
            return (0, 0, 0)

        a = x - x_floor
        b = y - y_floor

        f00 = image.getpixel((x_floor, y_floor))
        f01 = image.getpixel((x_floor + 1, y_floor))
        f10 = image.getpixel((x_floor, y_floor + 1))
        f11 = image.getpixel((x_floor + 1, y_floor + 1))

        result_r = (1 - a) * (1 - b) * f00[0] + a * (1 - b) * f01[0] + (1 - a) * b * f10[0] + a * b * f11[0]
        result_g = (1 - a) * (1 - b) * f00[1] + a * (1 - b) * f01[1] + (1 - a) * b * f10[1] + a * b * f11[1]
        result_b = (1 - a) * (1 - b) * f00[2] + a * (1 - b) * f01[2] + (1 - a) * b * f10[2] + a * b * f11[2]

        result_r = max(0, min(255, int(result_r)))
        result_g = max(0, min(255, int(result_g)))
        result_b = max(0, min(255, int(result_b)))

        return (result_r, result_g, result_b)

    def bicubic_interpolation(self, image, x, y):
        return self.bilinear_interpolation(image, x, y)

    def affine_transform(self, image):
        width, height = image.size
        new_image = Image.new('RGB', (width, height), color='black')

        sx = self.scale_x.get()
        sy = self.scale_y.get()
        angle = math.radians(self.rotation.get())
        kx = self.skew_x.get()
        ky = self.skew_y.get()

        cx, cy = width / 2, height / 2

        if self.interp_method.get() == "nearest":
            interp_func = self.nearest_neighbor_interpolation
        elif self.interp_method.get() == "bilinear":
            interp_func = self.bilinear_interpolation
        else:
            interp_func = self.bicubic_interpolation

        for y in range(height):
            for x in range(width):
                dx = x - cx
                dy = y - cy

                src_x = (dx * math.cos(angle) + dy * math.sin(angle)) / sx + cx - kx * dy
                src_y = (-dx * math.sin(angle) + dy * math.cos(angle)) / sy + cy - ky * dx

                if 0 <= src_x < width and 0 <= src_y < height:
                    color = interp_func(image, src_x, src_y)
                    new_image.putpixel((x, y), color)

        return new_image

    def apply_transform(self):
        if self.original_image:
            self.transformed_image = self.affine_transform(self.original_image)
            self.update_display()
            self.update_stats()

    def update_display(self):
        if self.original_image:
            display_size = (300, 300)
            orig_display = self.original_image.resize(display_size, Image.NEAREST)
            trans_display = self.transformed_image.resize(display_size, Image.NEAREST)

            self.tk_original = ImageTk.PhotoImage(orig_display)
            self.tk_transformed = ImageTk.PhotoImage(trans_display)

            self.original_label.configure(image=self.tk_original)
            self.transformed_label.configure(image=self.tk_transformed)

    def update_stats(self):
        if not self.original_image or not self.transformed_image:
            return

        orig_stats = self.calculate_image_stats(self.original_image)
        trans_stats = self.calculate_image_stats(self.transformed_image)

        stats_text = f"""ИСХОДНОЕ ИЗОБРАЖЕНИЕ:
Размер: {orig_stats['size']}
R: {orig_stats['min'][0]}-{orig_stats['max'][0]}
G: {orig_stats['min'][1]}-{orig_stats['max'][1]}
B: {orig_stats['min'][2]}-{orig_stats['max'][2]}
Среднее: {orig_stats['mean']:.2f}
Станд. отклонение: {orig_stats['std']:.2f}

ПРЕОБРАЗОВАННОЕ ИЗОБРАЖЕНИЕ:
Размер: {trans_stats['size']}
R: {trans_stats['min'][0]}-{trans_stats['max'][0]}
G: {trans_stats['min'][1]}-{trans_stats['max'][1]}
B: {trans_stats['min'][2]}-{trans_stats['max'][2]}
Среднее: {trans_stats['mean']:.2f}
Станд. отклонение: {trans_stats['std']:.2f}

ПАРАМЕТРЫ ПРЕОБРАЗОВАНИЯ:
Метод: {self.interp_method.get().upper()}
Масштаб: ({self.scale_x.get():.2f}, {self.scale_y.get():.2f})
Поворот: {self.rotation.get():.1f}°
Скос X: {self.skew_x.get():.2f}
Скос Y: {self.skew_y.get():.2f}

РАЗНИЦА:
Δ Среднее: {trans_stats['mean'] - orig_stats['mean']:.2f}
Δ Станд. отклонение: {trans_stats['std'] - orig_stats['std']:.2f}"""

        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, stats_text)

    def calculate_image_stats(self, image):
        pixels = list(image.getdata())

        r_vals = [p[0] for p in pixels]
        g_vals = [p[1] for p in pixels]
        b_vals = [p[2] for p in pixels]

        all_vals = r_vals + g_vals + b_vals

        mean = sum(all_vals) / len(all_vals)
        variance = sum((p - mean) ** 2 for p in all_vals) / len(all_vals)
        std = math.sqrt(variance)

        return {
            'size': f"{image.width}x{image.height}",
            'min': (min(r_vals), min(g_vals), min(b_vals)),
            'max': (max(r_vals), max(g_vals), max(b_vals)),
            'mean': mean,
            'std': std
        }


def main():
    root = tk.Tk()
    app = SimpleImageInterpolationApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()