"""
Blender Scene Auto-Setup Script (Cartoon 3D Upgraded Edition)
Judul   : Siapa yang Makan Gorengan Terakhir? (#Usman-Gaming)
Genre   : Drama Komedi (1 babak, 4 karakter ekspresif, 1 lokasi)
Durasi  : ~78.9 detik (1894 frame @ 24 fps) - Sinkron dengan MP3 asli

Fitur upgrade:
- Karakter kartun 3D lengkap: leher, telinga, hidung, mata berkilau, alis ekspresif,
  rambut bergaya (konde Bu Ratna, jambul Dodi, bob Sinta, jaket Bang Jago),
  lengan & tangan sungguhan (sutil & handuk benar-benar dipegang!).
- Lip-sync otomatis (mulut membuka & menutup sinkron dengan waktu dialog).
- Ruangan kos lebih hidup: jendela sore, karpet, lukisan dinding, bantal sofa,
  meja kayu berbingkai, piring berminyak lengkap dengan remah bakwan.
- Pencahayaan sore hangat kontras + blackout total di detik 77.6.

Kompatibel dengan Blender 3.6 LTS & 4.x (termasuk headless GitHub Actions).
"""

import os
import math
import bpy

# ==========================================================
# 1. KONFIGURASI DASAR & TIMELINE
# ==========================================================
FPS = 24
DURATION_SEC = 78.9
FRAME_END = int(math.ceil(DURATION_SEC * FPS))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = FRAME_END
scene.frame_current = 1
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100

# Color management lebih kaya & tidak pucat
scene.view_settings.view_transform = 'Standard' if bpy.app.version < (4, 0, 0) else 'AgX'
try:
    scene.view_settings.look = 'AgX - Medium High Contrast' if bpy.app.version >= (4, 0, 0) else 'Medium High Contrast'
except Exception:
    pass
scene.view_settings.exposure = 0.0

def sec_to_frame(sec):
    return max(1, int(round(sec * FPS)))

def get_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col

col_env = get_collection("ENV_RuangTengahKos")
col_chars = get_collection("CHARACTERS")
col_props = get_collection("PROPS")
col_cams = get_collection("CAMERAS")
col_lights = get_collection("LIGHTING")

def move_to_collection(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)

def smooth(obj):
    if obj and obj.type == 'MESH' and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True

def make_mat(name, rgba, roughness=0.55, metallic=0.0, emission=None, emission_strength=1.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
        if emission and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        elif emission and "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = emission
    return mat

def assign_mat(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)

def add_box(name, loc, scale, mat, col, rot=(0, 0, 0), parent=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=tuple(math.radians(a) for a in rot))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    if bevel > 0.0:
        mod = obj.modifiers.new(name="Bevel", type='BEVEL')
        mod.width = bevel
        mod.segments = 2
        smooth(obj)
    assign_mat(obj, mat)
    move_to_collection(obj, col)
    if parent:
        obj.parent = parent
    return obj

def add_cyl(name, loc, radius, depth, mat, col, rot=(0, 0, 0), parent=None, segs=24):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=segs, radius=radius, depth=depth,
        location=loc, rotation=tuple(math.radians(a) for a in rot)
    )
    obj = bpy.context.active_object
    obj.name = name
    smooth(obj)
    assign_mat(obj, mat)
    move_to_collection(obj, col)
    if parent:
        obj.parent = parent
    return obj

def add_sphere(name, loc, radius, mat, col, scale=(1, 1, 1), rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24, ring_count=16, radius=radius,
        location=loc, rotation=tuple(math.radians(a) for a in rot)
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    smooth(obj)
    assign_mat(obj, mat)
    move_to_collection(obj, col)
    if parent:
        obj.parent = parent
    return obj

def make_empty(name, loc, col, rot=(0, 0, 0), parent=None):
    obj = bpy.data.objects.new(name, None)
    obj.location = loc
    obj.rotation_euler = tuple(math.radians(a) for a in rot)
    col.objects.link(obj)
    if parent:
        obj.parent = parent
    return obj

# ==========================================================
# 2. MATERIAL PALETTE (Warna Kartun Hangat & Kontras)
# ==========================================================
mat_wall       = make_mat("MAT_WallKos", (0.76, 0.56, 0.36, 1.0), roughness=0.88)
mat_wainscot   = make_mat("MAT_Wainscot", (0.42, 0.25, 0.14, 1.0), roughness=0.72)
mat_floor      = make_mat("MAT_FloorWood", (0.28, 0.15, 0.08, 1.0), roughness=0.60)
mat_rug        = make_mat("MAT_Rug", (0.58, 0.22, 0.16, 1.0), roughness=0.95)
mat_wood       = make_mat("MAT_TableWood", (0.38, 0.20, 0.09, 1.0), roughness=0.45)
mat_sofa       = make_mat("MAT_SofaGreen", (0.14, 0.29, 0.19, 1.0), roughness=0.90)
mat_pillow_a   = make_mat("MAT_PillowWarm", (0.85, 0.52, 0.16, 1.0), roughness=0.92)
mat_pillow_b   = make_mat("MAT_PillowCream", (0.88, 0.80, 0.64, 1.0), roughness=0.92)
mat_frame      = make_mat("MAT_ArtFrame", (0.18, 0.11, 0.06, 1.0), roughness=0.45)
mat_art_bg     = make_mat("MAT_ArtBg", (0.92, 0.86, 0.72, 1.0), roughness=0.85)
mat_art_sun    = make_mat("MAT_ArtSun", (0.88, 0.36, 0.12, 1.0), roughness=0.80)
mat_sky_sore   = make_mat("MAT_SkySore", (1.0, 0.58, 0.24, 1.0), emission=(1.0, 0.55, 0.20, 1.0), emission_strength=3.2)

mat_skin_warm  = make_mat("MAT_SkinWarm", (0.84, 0.57, 0.40, 1.0), roughness=0.52)
mat_skin_tan   = make_mat("MAT_SkinTan", (0.72, 0.45, 0.30, 1.0), roughness=0.52)
mat_skin_sinta = make_mat("MAT_SkinSinta", (0.88, 0.64, 0.49, 1.0), roughness=0.48)
mat_hair_dark  = make_mat("MAT_HairDark", (0.04, 0.03, 0.02, 1.0), roughness=0.42)
mat_hair_brown = make_mat("MAT_HairBrown", (0.10, 0.05, 0.03, 1.0), roughness=0.42)

mat_eye_white  = make_mat("MAT_EyeWhite", (0.98, 0.98, 0.98, 1.0), roughness=0.15)
mat_pupil      = make_mat("MAT_Pupil", (0.02, 0.02, 0.02, 1.0), roughness=0.08)
mat_mouth_in   = make_mat("MAT_MouthIn", (0.16, 0.03, 0.03, 1.0), roughness=0.70)
mat_cheek      = make_mat("MAT_CheekBlush", (0.88, 0.42, 0.42, 1.0), roughness=0.75)

mat_ratna      = make_mat("MAT_BuRatna_Batik", (0.52, 0.11, 0.05, 1.0), roughness=0.72)
mat_apron      = make_mat("MAT_BuRatna_Apron", (0.94, 0.87, 0.70, 1.0), roughness=0.82)
mat_dodi       = make_mat("MAT_Dodi_Shirt", (0.08, 0.32, 0.82, 1.0), roughness=0.78)
mat_sinta      = make_mat("MAT_Sinta_Cardigan", (0.84, 0.18, 0.48, 1.0), roughness=0.75)
mat_white_tee  = make_mat("MAT_WhiteTee", (0.93, 0.92, 0.90, 1.0), roughness=0.80)
mat_jago       = make_mat("MAT_BangJago_Jacket", (0.06, 0.40, 0.18, 1.0), roughness=0.75)
mat_pants      = make_mat("MAT_PantsDark", (0.10, 0.12, 0.16, 1.0), roughness=0.82)
mat_shoes      = make_mat("MAT_Shoes", (0.16, 0.09, 0.05, 1.0), roughness=0.55)

mat_plate      = make_mat("MAT_Plate", (0.94, 0.95, 0.97, 1.0), roughness=0.16)
mat_oil        = make_mat("MAT_Minyak", (0.82, 0.56, 0.04, 1.0), roughness=0.05)
mat_crumb      = make_mat("MAT_Crumb", (0.58, 0.34, 0.10, 1.0), roughness=0.85)
mat_metal      = make_mat("MAT_SutilMetal", (0.80, 0.83, 0.87, 1.0), roughness=0.20, metallic=0.92)
mat_glasses    = make_mat("MAT_Glasses", (0.10, 0.08, 0.07, 1.0), roughness=0.25, metallic=0.60)
mat_chili      = make_mat("MAT_CabaiRawit", (0.92, 0.06, 0.04, 1.0), roughness=0.20)
mat_chili_seed = make_mat("MAT_CabaiSeed", (0.95, 0.82, 0.36, 1.0), roughness=0.50)
mat_towel      = make_mat("MAT_Handuk", (0.95, 0.72, 0.06, 1.0), roughness=0.92)
mat_shade      = make_mat("MAT_LampShade", (0.18, 0.14, 0.11, 1.0), roughness=0.45, metallic=0.35)
mat_bulb       = make_mat("MAT_BulbGlow", (1.0, 0.90, 0.58, 1.0), emission=(1.0, 0.86, 0.48, 1.0), emission_strength=8.0)

# ==========================================================
# 3. ENVIRONMENT: ENV_RuangTengahKos (Detail & Hangat)
# ==========================================================
add_box("ENV_Floor", (0, 0, -0.05), (9.5, 7.5, 0.10), mat_floor, col_env)
add_box("ENV_Rug", (0.45, 0.55, 0.008), (3.8, 2.2, 0.016), mat_rug, col_env, bevel=0.02)

# Dinding + panel kayu bawah (wainscot)
add_box("ENV_WallBack", (0, 2.45, 2.0), (9.5, 0.15, 4.0), mat_wall, col_env)
add_box("ENV_WainscotBack", (0, 2.36, 0.42), (9.5, 0.05, 0.84), mat_wainscot, col_env)
add_box("ENV_WallLeft", (-4.4, 0, 2.0), (0.15, 7.5, 4.0), mat_wall, col_env)
add_box("ENV_WallRight", (4.4, 0, 2.0), (0.15, 7.5, 4.0), mat_wall, col_env)

# Jendela sore di dinding belakang kiri
add_box("ENV_WindowFrame", (-2.65, 2.34, 1.72), (1.35, 0.08, 1.15), mat_frame, col_env)
add_box("ENV_WindowSky", (-2.65, 2.36, 1.72), (1.18, 0.03, 0.98), mat_sky_sore, col_env)
add_box("ENV_WindowBarV", (-2.65, 2.32, 1.72), (0.05, 0.06, 1.05), mat_frame, col_env)
add_box("ENV_WindowBarH", (-2.65, 2.32, 1.72), (1.25, 0.06, 0.05), mat_frame, col_env)

# Hiasan dinding / lukisan minimalis di atas sofa
add_box("ENV_ArtFrame1", (0.50, 2.35, 2.05), (1.15, 0.05, 0.72), mat_frame, col_env)
add_box("ENV_ArtBg1", (0.50, 2.32, 2.05), (1.02, 0.02, 0.59), mat_art_bg, col_env)
add_sphere("ENV_ArtSun1", (0.50, 2.31, 2.05), 0.16, mat_art_sun, col_env, scale=(1.0, 0.12, 1.0))

# Kalender / poster kecil kanan
add_box("ENV_ArtFrame2", (2.35, 2.35, 1.88), (0.62, 0.04, 0.78), mat_frame, col_env)
add_box("ENV_ArtBg2", (2.35, 2.32, 1.88), (0.52, 0.02, 0.68), mat_pillow_b, col_env)
add_box("ENV_ArtHeader2", (2.35, 2.31, 2.12), (0.52, 0.02, 0.16), mat_ratna, col_env)

# Sofa belakang dengan bantal
add_box("ENV_SofaSeat", (0.50, 1.38, 0.28), (3.65, 0.90, 0.36), mat_sofa, col_env, bevel=0.06)
add_box("ENV_SofaBack", (0.50, 1.76, 0.76), (3.65, 0.24, 0.94), mat_sofa, col_env, bevel=0.07)
add_box("ENV_SofaArmL", (-1.36, 1.38, 0.48), (0.24, 0.92, 0.58), mat_sofa, col_env, bevel=0.05)
add_box("ENV_SofaArmR", (2.36, 1.38, 0.48), (0.24, 0.92, 0.58), mat_sofa, col_env, bevel=0.05)
add_box("ENV_PillowL", (-1.08, 1.48, 0.62), (0.34, 0.16, 0.34), mat_pillow_a, col_env, rot=(14, 0, -18), bevel=0.06)
add_box("ENV_PillowR", (2.08, 1.48, 0.62), (0.34, 0.16, 0.34), mat_pillow_b, col_env, rot=(14, 0, 18), bevel=0.06)

# Meja Tengah
add_box("ENV_TableTop", (0.48, 0.22, 0.55), (2.75, 0.92, 0.08), mat_wood, col_env, bevel=0.02)
add_box("ENV_TableApron", (0.48, 0.22, 0.48), (2.55, 0.76, 0.08), mat_wainscot, col_env)
for lx in (-0.75, 1.71):
    for ly in (-0.12, 0.56):
        add_cyl(f"ENV_TableLeg_{lx:.1f}_{ly:.1f}", (lx, ly, 0.24), 0.045, 0.48, mat_wood, col_env)

# Lampu gantung lebih jelas & rapi
add_cyl("ENV_LampCord", (0.35, 0.45, 3.25), 0.014, 1.55, mat_hair_dark, col_env)
bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.34, radius2=0.09, depth=0.26, location=(0.35, 0.45, 2.46))
shade = bpy.context.active_object
shade.name = "ENV_LampShade"
smooth(shade)
assign_mat(shade, mat_shade)
move_to_collection(shade, col_env)
add_sphere("ENV_LampBulb", (0.35, 0.45, 2.34), 0.09, mat_bulb, col_env)

# ==========================================================
# 4. PROPS: Piring Minyak + Remah Gorengan
# ==========================================================
piring = add_cyl("PROP_PiringMinyak", (0.48, 0.20, 0.61), 0.28, 0.03, mat_plate, col_props, segs=32)
add_cyl("PROP_PiringRim", (0.48, 0.20, 0.625), 0.30, 0.02, mat_plate, col_props, segs=32, parent=piring)
add_cyl("PROP_SisaMinyak", (0.48, 0.20, 0.638), 0.17, 0.008, mat_oil, col_props, segs=24, parent=piring)
for i, (cx, cy, cr) in enumerate([(0.40, 0.16, 0.024), (0.55, 0.24, 0.020), (0.49, 0.12, 0.018), (0.43, 0.27, 0.015)]):
    add_sphere(f"PROP_Remah_{i}", (cx, cy, 0.642), cr, mat_crumb, col_props, scale=(1.2, 0.9, 0.55), parent=piring)

# ==========================================================
# 5. PEMBANGUN KARAKTER KARTUN 3D (Wajah, Rambut, Tangan, Mulut)
# ==========================================================
def build_cartoon_character(name, loc, shirt_mat, skin_mat, hair_mat,
                            seated=False, rot_z=0.0, body_width=0.25,
                            hair_style="short", glasses=False, inner_white=False,
                            brow_tilt_deg=0.0):
    root = make_empty(name, loc, col_chars, rot=(0, 0, rot_z))

    if seated:
        # Paha & betis duduk di sofa
        add_box(f"{name}_Lap", (0, -0.10, 0.46), (body_width * 1.85, 0.46, 0.18), mat_pants, col_chars, parent=root, bevel=0.06)
        add_cyl(f"{name}_ShinL", (-0.11, -0.28, 0.24), 0.075, 0.42, mat_pants, col_chars, parent=root)
        add_cyl(f"{name}_ShinR", (0.11, -0.28, 0.24), 0.075, 0.42, mat_pants, col_chars, parent=root)
        torso_z = 0.78
        head_z = 1.24
    else:
        # Kaki berdiri & sepatu
        add_cyl(f"{name}_LegL", (-0.11, 0, 0.34), 0.078, 0.64, mat_pants, col_chars, parent=root)
        add_cyl(f"{name}_LegR", (0.11, 0, 0.34), 0.078, 0.64, mat_pants, col_chars, parent=root)
        add_sphere(f"{name}_ShoeL", (-0.11, -0.05, 0.05), 0.085, mat_shoes, col_chars, scale=(0.95, 1.45, 0.58), parent=root)
        add_sphere(f"{name}_ShoeR", (0.11, -0.05, 0.05), 0.085, mat_shoes, col_chars, scale=(0.95, 1.45, 0.58), parent=root)
        torso_z = 0.92
        head_z = 1.38

    # Badan membulat (stylized cartoon)
    add_sphere(f"{name}_Torso", (0, 0, torso_z), 1.0, shirt_mat, col_chars, scale=(body_width, 0.16, 0.31), parent=root)
    if inner_white:
        add_box(f"{name}_InnerShirt", (0, -0.138, torso_z + 0.04), (0.14, 0.04, 0.36), mat_white_tee, col_chars, parent=root, bevel=0.015)

    # Leher & Kepala
    add_cyl(f"{name}_Neck", (0, 0, head_z - 0.19), 0.068, 0.14, skin_mat, col_chars, parent=root)
    head = make_empty(f"{name}_HeadPivot", (0, 0, head_z), col_chars, parent=root)
    add_sphere(f"{name}_Head", (0, 0, 0), 0.215, skin_mat, col_chars, scale=(0.96, 0.94, 1.02), parent=head)

    # Telinga
    add_sphere(f"{name}_EarL", (-0.20, 0.0, -0.01), 0.046, skin_mat, col_chars, scale=(0.55, 0.75, 1.0), parent=head)
    add_sphere(f"{name}_EarR", (0.20, 0.0, -0.01), 0.046, skin_mat, col_chars, scale=(0.55, 0.75, 1.0), parent=head)

    # Hidung kartun mungil
    add_sphere(f"{name}_Nose", (0, -0.195, -0.025), 0.032, skin_mat, col_chars, scale=(1.0, 1.15, 0.85), parent=head)

    # Pipi merona halus
    add_sphere(f"{name}_CheekL", (-0.11, -0.165, -0.055), 0.038, mat_cheek, col_chars, scale=(1.1, 0.25, 0.65), parent=head)
    add_sphere(f"{name}_CheekR", (0.11, -0.165, -0.055), 0.038, mat_cheek, col_chars, scale=(1.1, 0.25, 0.65), parent=head)

    # Mata berkilau (putih + pupil + catchlight)
    for side, sx in (("L", -0.072), ("R", 0.072)):
        add_sphere(f"{name}_EyeW_{side}", (sx, -0.172, 0.028), 0.044, mat_eye_white, col_chars, scale=(0.92, 0.55, 1.08), parent=head)
        add_sphere(f"{name}_Pupil_{side}", (sx, -0.196, 0.026), 0.022, mat_pupil, col_chars, scale=(0.9, 0.55, 1.05), parent=head)
        add_sphere(f"{name}_Shine_{side}", (sx - 0.008, -0.208, 0.037), 0.008, mat_eye_white, col_chars, parent=head)

    # Alis ekspresif
    brow_l = add_box(f"{name}_BrowL", (-0.074, -0.178, 0.088), (0.075, 0.025, 0.018), hair_mat, col_chars,
                     rot=(0, brow_tilt_deg, 0), parent=head, bevel=0.005)
    brow_r = add_box(f"{name}_BrowR", (0.074, -0.178, 0.088), (0.075, 0.025, 0.018), hair_mat, col_chars,
                     rot=(0, -brow_tilt_deg, 0), parent=head, bevel=0.005)

    # Mulut (skala Z dianimasikan untuk lip-sync!)
    mouth = add_sphere(f"{name}_Mouth", (0, -0.180, -0.098), 0.042, mat_mouth_in, col_chars,
                       scale=(1.25, 0.35, 0.25), parent=head)

    # Kacamata detektif (khusus Bu Ratna)
    if glasses:
        for side, sx in (("L", -0.072), ("R", 0.072)):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.052, minor_radius=0.007, location=(sx, -0.192, 0.028),
                                             rotation=(math.radians(90), 0, 0))
            rim = bpy.context.active_object
            rim.name = f"{name}_Glass_{side}"
            smooth(rim)
            assign_mat(rim, mat_glasses)
            move_to_collection(rim, col_chars)
            rim.parent = head
        add_box(f"{name}_GlassBridge", (0, -0.196, 0.032), (0.042, 0.012, 0.012), mat_glasses, col_chars, parent=head)

    # Gaya rambut berbeda tiap karakter
    add_sphere(f"{name}_HairCap", (0, 0.028, 0.068), 0.218, hair_mat, col_chars, scale=(0.99, 0.96, 0.88), parent=head)
    if hair_style == "konde":
        add_sphere(f"{name}_Konde", (0, 0.195, 0.135), 0.095, hair_mat, col_chars, parent=head)
    elif hair_style == "bob":
        add_box(f"{name}_HairSideL", (-0.185, 0.03, -0.04), (0.08, 0.18, 0.26), hair_mat, col_chars, parent=head, bevel=0.03)
        add_box(f"{name}_HairSideR", (0.185, 0.03, -0.04), (0.08, 0.18, 0.26), hair_mat, col_chars, parent=head, bevel=0.03)
        add_box(f"{name}_Bangs", (0, -0.125, 0.145), (0.28, 0.10, 0.08), hair_mat, col_chars, rot=(18, 0, 0), parent=head, bevel=0.03)
    elif hair_style == "spiky":
        for i, (hx, rot_y) in enumerate([(-0.08, -22), (0.0, 0), (0.08, 22)]):
            add_sphere(f"{name}_Spike_{i}", (hx, -0.09, 0.22), 0.075, hair_mat, col_chars,
                       scale=(0.75, 0.85, 1.35), rot=(25, rot_y, 0), parent=head)
    else:  # swept cool Bang Jago
        add_sphere(f"{name}_Quiff", (0.02, -0.11, 0.205), 0.105, hair_mat, col_chars, scale=(1.35, 0.95, 0.72), rot=(15, -12, 0), parent=head)

    # Lengan & tangan kiri/kanan dengan pivot di bahu
    arm_l = make_empty(f"{name}_ArmL", (-(body_width + 0.03), 0.0, torso_z + 0.16), col_chars, parent=root)
    add_cyl(f"{name}_ArmL_Mesh", (0, -0.03, -0.17), 0.056, 0.36, shirt_mat, col_chars, rot=(12, 0, 0), parent=arm_l)
    add_sphere(f"{name}_HandL", (0, -0.07, -0.35), 0.058, skin_mat, col_chars, parent=arm_l)

    arm_r = make_empty(f"{name}_ArmR", (body_width + 0.03, 0.0, torso_z + 0.16), col_chars, parent=root)
    add_cyl(f"{name}_ArmR_Mesh", (0, -0.03, -0.17), 0.056, 0.36, shirt_mat, col_chars, rot=(12, 0, 0), parent=arm_r)
    add_sphere(f"{name}_HandR", (0, -0.07, -0.35), 0.058, skin_mat, col_chars, parent=arm_r)

    return {
        "root": root, "head": head, "mouth": mouth,
        "brow_l": brow_l, "brow_r": brow_r,
        "arm_l": arm_l, "arm_r": arm_r,
    }

# 1. Bu Ratna (berdiri di kiri depan meja, kacamata + konde + apron + memegang SUTIL di tangan kanan!)
ratna = build_cartoon_character(
    "CH_BuRatna", (-1.42, 0.12, 0.0), mat_ratna, mat_skin_warm, mat_hair_dark,
    seated=False, rot_z=-42, body_width=0.25, hair_style="konde",
    glasses=True, brow_tilt_deg=-16
)
add_box("CH_BuRatna_Apron", (0, -0.155, 0.84), (0.31, 0.035, 0.56), mat_apron, col_chars, parent=ratna["root"], bevel=0.015)

# Tangan kiri berkacak pinggang
ratna["arm_l"].rotation_euler = (math.radians(-18), math.radians(22), math.radians(25))

# Sutil langsung menempel di tangan kanan Bu Ratna (bukan melayang di belakang!)
ratna_hand_r = bpy.data.objects.get("CH_BuRatna_HandR")
add_cyl("PROP_Sutil_Handle", (0, -0.16, -0.02), 0.016, 0.42, mat_hair_dark, col_props,
        rot=(80, 0, 0), parent=ratna_hand_r)
add_box("PROP_Sutil_Blade", (0, -0.37, 0.02), (0.12, 0.15, 0.016), mat_metal, col_props,
        rot=(-10, 0, 0), parent=ratna_hand_r, bevel=0.005)
ratna["arm_r"].rotation_euler = (math.radians(-68), math.radians(-10), math.radians(-10))

# 2. Dodi (duduk kiri sofa, sedikit berisi, kaos biru, memegang HANDUK kuning di tangan kanan)
dodi = build_cartoon_character(
    "CH_Dodi", (-0.52, 1.24, 0.0), mat_dodi, mat_skin_warm, mat_hair_brown,
    seated=True, rot_z=8, body_width=0.275, hair_style="spiky",
    brow_tilt_deg=6
)
dodi_hand_r = bpy.data.objects.get("CH_Dodi_HandR")
prop_handuk = add_box("PROP_Handuk", (0.04, -0.08, -0.08), (0.24, 0.065, 0.36), mat_towel, col_props,
                      rot=(12, 0, 0), parent=dodi_hand_r, bevel=0.02)
dodi["arm_l"].rotation_euler = (math.radians(-42), 0, math.radians(-12))
dodi["arm_r"].rotation_euler = (math.radians(-30), 0, math.radians(10))

# 3. Sinta (duduk tengah sofa, kardigan pink + inner putih, rambut bob, CABAI RAWIT di pipi!)
sinta = build_cartoon_character(
    "CH_Sinta", (0.50, 1.24, 0.0), mat_sinta, mat_skin_sinta, mat_hair_dark,
    seated=True, rot_z=0, body_width=0.225, hair_style="bob",
    inner_white=True, brow_tilt_deg=10
)
prop_cabai = add_sphere("PROP_CabaiRawit", (0.115, -0.178, -0.055), 0.030, mat_chili, col_props,
                        scale=(1.2, 0.65, 0.72), parent=sinta["head"])
add_sphere("PROP_CabaiSeed", (0.015, -0.022, 0.005), 0.009, mat_chili_seed, col_props, parent=prop_cabai)
sinta["arm_l"].rotation_euler = (math.radians(-46), 0, math.radians(-14))
sinta["arm_r"].rotation_euler = (math.radians(-46), 0, math.radians(14))

# 4. Bang Jago (duduk kanan sofa, jaket hijau + inner putih, rambut jambul santai)
jago = build_cartoon_character(
    "CH_BangJago", (1.52, 1.24, 0.0), mat_jago, mat_skin_tan, mat_hair_dark,
    seated=True, rot_z=-12, body_width=0.245, hair_style="swept",
    inner_white=True, brow_tilt_deg=-4
)
jago["arm_l"].rotation_euler = (math.radians(-38), 0, math.radians(-18))
jago["arm_r"].rotation_euler = (math.radians(-38), 0, math.radians(18))

# ==========================================================
# 6. PENCAHAYAAN HANGAT SORE + BLACKOUT TOTAL (77.6s)
# ==========================================================
if not scene.world:
    scene.world = bpy.data.worlds.new("World")
scene.world.use_nodes = True
bg_node = scene.world.node_tree.nodes.get("Background")
f_blackout = sec_to_frame(77.6)

if bg_node:
    bg_node.inputs["Color"].default_value = (0.05, 0.03, 0.02, 1.0)
    bg_node.inputs["Strength"].default_value = 0.28
    bg_node.inputs["Strength"].keyframe_insert("default_value", frame=f_blackout - 2)
    bg_node.inputs["Strength"].default_value = 0.0
    bg_node.inputs["Strength"].keyframe_insert("default_value", frame=f_blackout)

# Matahari sore (golden hour dari kiri)
sun_data = bpy.data.lights.new("LIGHT_SoreWindow", type='SUN')
sun_data.energy = 2.6
sun_data.color = (1.0, 0.68, 0.36)
sun_obj = bpy.data.objects.new("LIGHT_SoreWindow", sun_data)
sun_obj.rotation_euler = (math.radians(56), math.radians(10), math.radians(-42))
col_lights.objects.link(sun_obj)

# Lampu gantung ruang tengah
main_light_data = bpy.data.lights.new("LIGHT_LampuKos", type='AREA')
main_light_data.energy = 155.0
main_light_data.size = 1.4
main_light_data.color = (1.0, 0.86, 0.64)
main_light = bpy.data.objects.new("LIGHT_LampuKos", main_light_data)
main_light.location = (0.35, 0.45, 2.26)
col_lights.objects.link(main_light)

# Fill light lembut dari depan agar wajah karakter selalu terbaca jelas
fill_light_data = bpy.data.lights.new("LIGHT_FillFront", type='AREA')
fill_light_data.energy = 42.0
fill_light_data.size = 3.2
fill_light_data.color = (0.85, 0.90, 1.0)
fill_light = bpy.data.objects.new("LIGHT_FillFront", fill_light_data)
fill_light.location = (0.2, -2.5, 1.6)
fill_light.rotation_euler = (math.radians(78), 0, 0)
col_lights.objects.link(fill_light)

# Blackout semua lampu & bohlam di detik 77.6
for ldata, val in [(main_light_data, 155.0), (sun_data, 2.6), (fill_light_data, 42.0)]:
    ldata.energy = val
    ldata.keyframe_insert("energy", frame=f_blackout - 2)
    ldata.energy = 0.0
    ldata.keyframe_insert("energy", frame=f_blackout)

bsdf_bulb = mat_bulb.node_tree.nodes.get("Principled BSDF")
if bsdf_bulb and "Emission Strength" in bsdf_bulb.inputs:
    bsdf_bulb.inputs["Emission Strength"].default_value = 8.0
    bsdf_bulb.inputs["Emission Strength"].keyframe_insert("default_value", frame=f_blackout - 2)
    bsdf_bulb.inputs["Emission Strength"].default_value = 0.0
    bsdf_bulb.inputs["Emission Strength"].keyframe_insert("default_value", frame=f_blackout)

# ==========================================================
# 7. LIP-SYNC OTOMATIS & BLOCKING AKSI KARTUN
# ==========================================================
def key_loc(obj, sec, loc):
    obj.location = loc
    obj.keyframe_insert(data_path="location", frame=sec_to_frame(sec))

def key_rot(obj, sec, rot_deg):
    obj.rotation_euler = tuple(math.radians(v) for v in rot_deg)
    obj.keyframe_insert(data_path="rotation_euler", frame=sec_to_frame(sec))

def animate_talk(char, start_sec, end_sec, head_nod_deg=4.0, step_frames=4):
    mouth = char["mouth"]
    head = char["head"]
    f0 = sec_to_frame(start_sec)
    f1 = sec_to_frame(end_sec)
    mouth.scale = (1.25, 0.35, 0.22)
    mouth.keyframe_insert(data_path="scale", frame=max(1, f0 - 1))
    open_state = True
    for f in range(f0, f1, step_frames):
        mouth.scale = (1.15, 0.35, 0.88 if open_state else 0.24)
        mouth.keyframe_insert(data_path="scale", frame=f)
        head.rotation_euler = (math.radians(head_nod_deg if open_state else -head_nod_deg * 0.5), 0, 0)
        head.keyframe_insert(data_path="rotation_euler", frame=f)
        open_state = not open_state
    mouth.scale = (1.25, 0.35, 0.22)
    mouth.keyframe_insert(data_path="scale", frame=f1 + 1)
    head.rotation_euler = (0, 0, 0)
    head.keyframe_insert(data_path="rotation_euler", frame=f1 + 2)

# Jadwal bicara (sinkron dengan audio 01:19)
animate_talk(ratna, 0.1, 5.7, head_nod_deg=5.0)
animate_talk(dodi,  6.3, 11.1, head_nod_deg=4.0)
animate_talk(ratna, 11.5, 14.1, head_nod_deg=5.5)
animate_talk(sinta, 14.4, 21.5, head_nod_deg=3.5)
animate_talk(sinta, 24.5, 32.5, head_nod_deg=4.0)
animate_talk(jago,  33.2, 44.5, head_nod_deg=3.5)
animate_talk(jago,  51.5, 64.0, head_nod_deg=6.0)
animate_talk(ratna, 64.7, 67.4, head_nod_deg=5.0)
animate_talk(jago,  67.7, 70.6, head_nod_deg=7.0)
animate_talk(dodi,  71.2, 74.6, head_nod_deg=5.0)
animate_talk(ratna, 75.1, 77.3, head_nod_deg=6.0)

# Bu Ratna mengacungkan sutil saat interogasi & klimaks
key_rot(ratna["arm_r"], 0.0,  (-68, -10, -10))
key_rot(ratna["arm_r"], 2.5,  (-92, -10, -12))
key_rot(ratna["arm_r"], 5.8,  (-64, -10, -10))
key_rot(ratna["arm_r"], 11.4, (-96, -12, -8))
key_rot(ratna["arm_r"], 14.2, (-64, -10, -10))
key_rot(ratna["arm_r"], 64.6, (-96, -10, -12))
key_rot(ratna["arm_r"], 75.0, (-115, -14, -8))

# Sinta mengusap cabai di pipinya di detik 21.8-24.0
key_rot(sinta["arm_r"], 0.0,  (-46, 0, 14))
key_rot(sinta["arm_r"], 21.4, (-46, 0, 14))
key_rot(sinta["arm_r"], 22.1, (-118, -18, 22))
key_rot(sinta["arm_r"], 23.6, (-46, 0, 14))
prop_cabai.scale = (1.2, 0.65, 0.72)
prop_cabai.keyframe_insert(data_path="scale", frame=sec_to_frame(21.8))
prop_cabai.scale = (0.28, 0.20, 0.20)
prop_cabai.keyframe_insert(data_path="scale", frame=sec_to_frame(23.8))

# Bang Jago berlutut dramatis di 53.0 detik
key_loc(jago["root"], 0.0,  (1.52, 1.24, 0.0))
key_loc(jago["root"], 52.8, (1.52, 1.24, 0.0))
key_loc(jago["root"], 53.6, (1.42, 0.88, -0.34))
key_rot(jago["arm_l"], 52.8, (-38, 0, -18))
key_rot(jago["arm_l"], 53.6, (-118, 12, -25))
key_rot(jago["arm_r"], 52.8, (-38, 0, 18))
key_rot(jago["arm_r"], 53.6, (-118, -12, 25))

# Dodi mengangkat handuk kuning saat mengaku makan dua di 71.0 detik
key_rot(dodi["arm_r"], 0.0,  (-30, 0, 10))
key_rot(dodi["arm_r"], 70.8, (-30, 0, 10))
key_rot(dodi["arm_r"], 71.5, (-132, -8, 12))

# Sinta pelan-pelan kabur di detik 75.0
key_loc(sinta["root"], 0.0,  (0.50, 1.24, 0.0))
key_loc(sinta["root"], 74.8, (0.50, 1.24, 0.0))
key_loc(sinta["root"], 77.3, (0.78, 1.15, 0.26))

# ==========================================================
# 8. KAMERA & MARKER OTOMATIS (SC01_SH01 - SC01_SH10)
# ==========================================================
def add_camera_aimed(name, loc, target, lens=35.0):
    cam_data = bpy.data.cameras.new(name=name)
    cam_data.lens = lens
    cam_obj = bpy.data.objects.new(name, cam_data)
    cam_obj.location = loc
    col_cams.objects.link(cam_obj)

    tgt = bpy.data.objects.new(f"{name}_Target", None)
    tgt.location = target
    col_cams.objects.link(tgt)

    c = cam_obj.constraints.new(type='TRACK_TO')
    c.target = tgt
    c.track_axis = 'TRACK_NEGATIVE_Z'
    c.up_axis = 'UP_Y'
    return cam_obj

cam_specs = [
    ("SC01_SH01", 0.0,  (0.18, -3.55, 1.50), (0.18, 0.90, 0.98), 32),   # Wide Shot
    ("SC01_SH03", 6.2,  (-0.36, -0.75, 1.28), (-0.52, 1.24, 1.18), 44), # MCU Dodi (pas wajah + bahu!)
    ("SC01_SH02", 11.4, (0.38, -1.25, 1.46), (-1.38, 0.12, 1.26), 44),  # Medium Bu Ratna
    ("SC01_SH04", 14.2, (0.56, -0.32, 1.28), (0.50, 1.24, 1.22), 58),   # Close-Up Sinta + cabai
    ("SC01_SH05", 33.0, (0.48, -0.68, 1.32), (1.52, 1.24, 1.18), 48),   # OTS Bang Jago
    ("SC01_SH06", 45.2, (0.18, -3.20, 1.48), (0.45, 1.10, 1.04), 34),   # Wide reaksi hening
    ("SC01_SH07", 51.0, (1.12, -0.60, 0.72), (1.42, 0.90, 0.88), 38),   # Low Angle Bang Jago berlutut
    ("SC01_SH08", 67.6, (1.26, -0.18, 0.94), (1.42, 0.88, 0.90), 56),   # CU Shock Bang Jago
    ("SC01_SH09", 71.0, (-0.36, -1.18, 1.35), (-0.42, 1.24, 1.16), 42), # Medium Dodi + handuk
    ("SC01_SH10", 75.0, (0.18, -3.55, 1.50), (0.18, 0.90, 0.98), 32),   # Wide -> Blackout
]

for cam_name, start_sec, loc, target, lens in cam_specs:
    cam_obj = add_camera_aimed(cam_name, loc, target, lens)
    marker = scene.timeline_markers.new(name=cam_name, frame=sec_to_frame(start_sec))
    marker.camera = cam_obj
    if cam_name == "SC01_SH01":
        scene.camera = cam_obj

# ==========================================================
# 9. IMPORT AUDIO OTOMATIS KE VIDEO SEQUENCE EDITOR
# ==========================================================
script_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
audio_candidates = [
    os.path.join(script_dir, "siapa_makan_gorengan_terakhir_drama_audio.mp3"),
    os.path.join(script_dir, "audio", "siapa_makan_gorengan_terakhir_drama_audio.mp3"),
]
audio_found = next((p for p in audio_candidates if os.path.exists(p)), None)
if audio_found:
    if not scene.sequence_editor:
        scene.sequence_editor_create()
    scene.sequence_editor.sequences.new_sound(
        name="VO_GorenganTerakhir",
        filepath=audio_found,
        channel=1,
        frame_start=1
    )
    print(f"[OK] Audio dimuat ke Sequencer: {audio_found}")
else:
    print("[INFO] MP3 belum ditemukan di folder skrip.")

print("[SELESAI] Scene Kartun 3D 'Siapa yang Makan Gorengan Terakhir?' siap digunakan!")
