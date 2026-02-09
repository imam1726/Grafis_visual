# --- GROUP 1: CORE (Jantung Framework Grafis) ---
# Base: Class induk yang menangani "Wadah" aplikasi (Window, input keyboard/mouse, dan loop waktu).
from core.base import Base
# Camera: Mata pengamat di dunia 3D. Mengatur sudut pandang (Matrix View & Projection).
from core.camera import Camera
# Mesh: Gabungan antara Geometri (bentuk) dan Material (kulit). Ini adalah objek utuh yang bisa ditaruh di Scene.
from core.mesh import Mesh
# Renderer: "Tukang Lukis". Tugasnya mengambil data 3D dan menggambarnya menjadi pixel di layar.
from core.renderer import Renderer
# Scene: Panggung/Dunia. Tempat kita menaruh semua objek (Mesh), kamera, dan cahaya.
from core.scene import Scene
# Texture: Pengelola gambar (jpg/png) untuk dimuat ke memori agar bisa ditempel ke objek 3D.
from core.texture import Texture

# --- GROUP 2: EFFECTS (Filter Post-Processing / "Filter Instagram") ---
# Efek-efek ini bekerja SETELAH gambar selesai dirender (Post-Processing).

# AdditiveBlend: Teknik mencampur dua gambar dengan cara menjumlahkan cahaya (cocok untuk efek glowing).
from effects.additiveBlendEffect import AdditiveBlendEffect
# BrightFilter: Menyaring gambar, hanya menyisakan bagian yang sangat terang (untuk bibit glow).
from effects.brightFilterEffect import BrightFilterEffect
# Horizontal & Vertical Blur: Mengaburkan gambar. Dipisah jadi dua arah agar komputasi lebih ringan/cepat.
from effects.horizontalBlurEffect import HorizontalBlurEffect
from effects.verticalBlurEffect import VerticalBlurEffect

# Efek lain (tidak dipakai di kode utama tapi tersedia di library):
# ColorReducer: Membuat gambar jadi gaya retro (sedikit warna).
from effects.colorReduceEffect import ColorReducerEffect
# Invert: Membalik warna (negatif film).
from effects.invertEffect import InvertEffect
# Pixelate: Membuat gambar jadi kotak-kotak (gaya 8-bit/Minecraft).
from effects.pixelateEffect import PixelateEffect
# Tint: Memberi nuansa warna tertentu ke seluruh layar (misal: nuansa merah sore).
from effects.tintEffect import TintEffect
# Vignette: Memberi bayangan gelap di pinggiran layar (fokus di tengah).
from effects.vignetteEffect import VignetteEffect

# --- GROUP 3: EXTRAS (Alat Bantu Tambahan) ---
# MovementRig: Script siap pakai untuk menggerakkan kamera (biasanya pakai tombol W,A,S,D + Mouse).
from extras.movementRig import MovementRig
# Postprocessor: Manajer efek. Dia yang mengatur urutan filter (misal: Bright -> Blur -> Blend).
from extras.postprocessor import Postprocessor

# --- GROUP 4: GEOMETRY (Kerangka / Tulang) ---
# Berisi data matematika (titik vertex) untuk membentuk bangun ruang.

# BoxGeometry: Membuat kotak/kubus.
from geometry.boxGeometry import BoxGeometry
# RectangleGeometry: Membuat bidang datar persegi panjang (biasanya untuk lantai/tanah).
from geometry.rectangleGeometry import RectangleGeometry
# SphereGeometry: Membuat bola.
from geometry.sphereGeometry import SphereGeometry

# --- GROUP 5: MATERIAL (Kulit / Pembungkus) ---
# Mengatur bagaimana permukaan objek bereaksi terhadap cahaya atau menampilkan gambar.

# SurfaceMaterial: Material dasar (biasanya cuma warna solid).
from material.surfaceMaterial import SurfaceMaterial
# TextureMaterial: Material yang membungkus geometri dengan gambar (Texture).
from material.textureMaterial import TextureMaterial

# Class utama yang mewarisi 'Base', berfungsi untuk menjalankan aplikasi grafis
class Test(Base):
    def initialize(self):
        print("Initializing...")
        
        # 1. SETUP DASAR (Renderer, Scene, Camera)
        # Membuat renderer dengan background warna hitam [R,G,B] = [0,0,0]
        self.renderer = Renderer(clearColor = [0,0,0])        
        self.scene = Scene()
        
        # Setup kamera dengan aspek rasio 800x600
        self.camera = Camera(aspectRatio=800/600)
        self.camera.setPosition([0, 0, 4]) # Posisi awal kamera
        
        # Menambahkan rig kontrol agar kamera bisa digerakkan (WASD + Mouse)
        self.rig = MovementRig()
        self.rig.add(self.camera)
        self.scene.add(self.rig)
        self.rig.setPosition([0,1,4]) # Posisi awal pemain/rig
        
        # 2. MEMBUAT OBJEK DI DUNIA 3D
        
        # A. Membuat Langit (Skybox)
        # Menggunakan bola raksasa (radius 50) yang membungkus scene
        skyGeometry = SphereGeometry(radius=50)
        earthTexture = Texture("images/sky-earth.png")
        skyMaterial = TextureMaterial(earthTexture)
        sky = Mesh(skyGeometry, skyMaterial)
        self.scene.add(sky) # Tambahkan langit ke scene
        
        # B. Membuat Lantai Rumput
        # Geometri datar (rectangle) ukuran 100x100
        grassGeometry = RectangleGeometry(width=100, height=100)
        grassTexture = Texture("images/grass.png")
        # repeatUV=[50,50] membuat tekstur rumput diulang 50 kali agar detail (tiling)
        grassMaterial = TextureMaterial(grassTexture, {"repeatUV":[50,50]})
        grass = Mesh(grassGeometry, grassMaterial)
        grass.rotateX(-3.14*0.5) # Rotasi lantai agar datar (awalnya vertikal)
        self.scene.add(grass)

        # C. Membuat Bola Grid (Objek Tengah)
        sphereGeometry = SphereGeometry()
        sphereTexture = Texture("images/grid.png")
        sphereMaterial = TextureMaterial(sphereTexture)
        self.sphere = Mesh(sphereGeometry, sphereMaterial)
        self.sphere.setPosition([0,1,0]) # Letakkan sedikit di atas tanah
        self.scene.add(self.sphere)

        # 3. SETUP POST-PROCESSING (EFEK VISUAL)
        # Postprocessor bertugas mengambil hasil render mentah dan memberinya filter
        self.postprocessor = Postprocessor(self.renderer, self.scene, self.camera)
            
        # --- ALGORITMA BLOOM (EFEK CAHAYA PENDAR) ---
        # Efek Bloom dibuat dengan menggabungkan 4 tahap filter:

        # Tahap 1: Bright Filter
        # Hanya mengambil bagian gambar yang sangat terang (di atas threshold 2.4).
        # Bagian gelap akan menjadi hitam.
        self.postprocessor.addEffect(BrightFilterEffect(2.4))
        
        # Tahap 2: Horizontal Blur
        # Mengaburkan hasil tahap 1 secara horizontal.
        self.postprocessor.addEffect(HorizontalBlurEffect(textureSize=[800,600], blurRadius=50))
        
        # Tahap 3: Vertical Blur
        # Mengaburkan hasil tahap 2 secara vertikal.
        # Gabungan blur Horizontal + Vertikal = Gaussian Blur (Blur halus ke segala arah).
        self.postprocessor.addEffect(VerticalBlurEffect(textureSize=[800,600], blurRadius=50))
        
        # Tahap 4: Additive Blend (Penggabungan)
        # Mengambil gambar asli scene (mainScene)
        mainScene = self.postprocessor.renderTargetList[0].texture
        # Menggabungkan gambar asli dengan gambar yang sudah di-blur (glowing).
        # originalStrength=2 (kecerahan gambar asli), blendStrength=1 (kekuatan glow)
        self.postprocessor.addEffect(AdditiveBlendEffect(mainScene, originalStrength=2, blendStrength=1))

    
    def update(self):
        # Update posisi kamera berdasarkan input user (keyboard/mouse)
        self.rig.update(self.input, self.deltaTime)
        
        # Render scene menggunakan post-processor (bukan renderer biasa)
        # Agar efek bloom terlihat
        self.postprocessor.render()

    
# Instansiasi class dan jalankan program dengan ukuran layar 800x600
Test(screenSize=[800, 600]).run()