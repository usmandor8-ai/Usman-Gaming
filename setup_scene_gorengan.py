"""
Blender Scene Auto-Setup Script
Judul   : Siapa yang Makan Gorengan Terakhir? (#Usman-Gaming)
Genre   : Drama Komedi (1 babak, 4 karakter, 1 lokasi)
Durasi  : ~78.9 detik (1894 frame @ 24 fps) - Sinkron dengan MP3 asli

Cara pakai di Blender (3.6 / 4.x):
1. Simpan file ini satu folder dengan `siapa_makan_gorengan_terakhir_drama_audio.mp3`.
2. Buka Blender -> tab Scripting -> Open -> pilih `setup_scene_gorengan.py`.
3. Tekan tombol Run Script (ikon Play ▶).
4. Tekan Spasi di 3D Viewport untuk memutar animasi dengan potongan kamera otomatis!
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

scene = bpy.context.scene
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = FRAME_END
scene.frame_current = 1
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100

# Bersihkan objek default (jika ada)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = FRAME_END
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080

# Helper: buat / ambil Collection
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

# Helper: material Principled BSDF aman untuk Blender 3.x & 4.x
def make_mat(name, rgba, roughness=0.6, metallic=0.0, emission=None, emission_strength=1.0):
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

def add_box(name, loc, scale, mat, col, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    assign_mat(obj, mat)
    move_to_collection(obj, col)
    if parent:
        obj.parent = parent
    return obj

def add_cyl(name, loc, radius, depth, mat, col, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=depth, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    assign_mat(obj, mat)
    move_to_collection(obj, col)
    if parent:
        obj.parent = parent
    return obj

def add_sphere(name, loc, radius, mat, col, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.shade_smooth()
    assign_mat(obj, mat)
    move_to_collection(obj, col)
    if parent:
        obj.parent = parent
    return obj

def sec_to_frame(sec):
    return max(1, int(round(sec * FPS)))

# ==========================================================
# 2. MATERIAL PALETTE
# ==========================================================
mat_wall     = make_mat("MAT_WallKos", (0.85, 0.67, 0.45, 1.0), roughness=0.85)
mat_floor    = make_mat("MAT_FloorWood", (0.34, 0.20, 0.11, 1.0), roughness=0.65)
mat_wood     = make_mat("MAT_TableWood", (0.45, 0.26, 0.13, 1.0), roughness=0.50)
mat_sofa     = make_mat("MAT_SofaGreen", (0.24, 0.34, 0.22, 1.0), roughness=0.90)
mat_skin1    = make_mat("MAT_SkinWarm", (0.86, 0.64, 0.48, 1.0), roughness=0.55)
mat_skin2    = make_mat("MAT_SkinTan", (0.76, 0.53, 0.37, 1.0), roughness=0.55)
mat_hair     = make_mat("MAT_HairDark", (0.06, 0.04, 0.03, 1.0), roughness=0.50)
mat_ratna    = make_mat("MAT_BuRatna_Batik", (0.58, 0.16, 0.06, 1.0), roughness=0.75)
mat_apron    = make_mat("MAT_BuRatna_Apron", (0.95, 0.89, 0.72, 1.0), roughness=0.80)
mat_dodi     = make_mat("MAT_Dodi_Shirt", (0.12, 0.38, 0.88, 1.0), roughness=0.80)
mat_sinta    = make_mat("MAT_Sinta_Cardigan", (0.88, 0.24, 0.56, 1.0), roughness=0.75)
mat_jago     = make_mat("MAT_BangJago_Jacket", (0.08, 0.46, 0.22, 1.0), roughness=0.78)
mat_plate    = make_mat("MAT_Plate", (0.92, 0.94, 0.96, 1.0), roughness=0.20)
mat_oil      = make_mat("MAT_Minyak", (0.85, 0.60, 0.05, 1.0), roughness=0.05)
mat_metal    = make_mat("MAT_SutilMetal", (0.76, 0.80, 0.84, 1.0), roughness=0.22, metallic=0.92)
mat_chili    = make_mat("MAT_CabaiRawit", (0.88, 0.08, 0.06, 1.0), roughness=0.25)
mat_towel    = make_mat("MAT_Handuk", (0.96, 0.78, 0.08, 1.0), roughness=0.92)
mat_bulb     = make_mat("MAT_BulbGlow", (1.0, 0.92, 0.65, 1.0), emission=(1.0, 0.88, 0.50, 1.0), emission_strength=6.0)

# ==========================================================
# 3. ENVIRONMENT: ENV_RuangTengahKos
# ==========================================================
add_box("ENV_Floor", (0, 0, -0.05), (9.0, 7.0, 0.1), mat_floor, col_env)
add_box("ENV_WallBack", (0, 2.4, 2.0), (9.0, 0.15, 4.0), mat_wall, col_env)
add_box("ENV_WallLeft", (-4.4, 0, 2.0), (0.15, 7.0, 4.0), mat_wall, col_env)
add_box("ENV_WallRight", (4.4, 0, 2.0), (0.15, 7.0, 4.0), mat_wall, col_env)

# Sofa belakang (tempat duduk Dodi, Sinta, Bang Jago)
add_box("ENV_SofaSeat", (0.5, 1.35, 0.30), (3.6, 0.85, 0.40), mat_sofa, col_env)
add_box("ENV_SofaBack", (0.5, 1.72, 0.78), (3.6, 0.18, 0.92), mat_sofa, col_env)
add_box("ENV_SofaArmL", (-1.35, 1.35, 0.50), (0.20, 0.90, 0.55), mat_sofa, col_env)
add_box("ENV_SofaArmR", (2.35, 1.35, 0.50), (0.20, 0.90, 0.55), mat_sofa, col_env)

# Meja Tengah
add_box("ENV_TableTop", (0.5, 0.25, 0.56), (2.7, 0.90, 0.08), mat_wood, col_env)
for lx in (-0.75, 1.75):
    for ly in (-0.10, 0.60):
        add_box(f"ENV_TableLeg_{lx:.1f}_{ly:.1f}", (lx, ly, 0.26), (0.09, 0.09, 0.52), mat_wood, col_env)

# Lampu gantung
add_cyl("ENV_LampCord", (0.3, 0.6, 3.2), 0.015, 1.6, mat_hair, col_env)
add_cyl("ENV_LampShade", (0.3, 0.6, 2.42), 0.28, 0.18, mat_hair, col_env)
add_sphere("ENV_LampBulb", (0.3, 0.6, 2.34), 0.08, mat_bulb, col_env)

# ==========================================================
# 4. PROPS: Piring Minyak, Sutil, Cabai Rawit, Handuk
# ==========================================================
# PROP_PiringMinyak
piring = add_cyl("PROP_PiringMinyak", (0.45, 0.22, 0.62), 0.26, 0.035, mat_plate, col_props)
add_cyl("PROP_SisaMinyak", (0.45, 0.22, 0.642), 0.15, 0.006, mat_oil, col_props, parent=piring)

# ==========================================================
# 5. KARAKTER PROXY (Siap diganti mesh final / di-rig)
# ==========================================================
def build_character(name, loc, shirt_mat, skin_mat, seated=False, rot_z=0.0):
    root = bpy.data.objects.new(name, None)
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(rot_z))
    col_chars.objects.link(root)

    torso_z = 0.78 if seated else 1.02
    head_z = 1.24 if seated else 1.48

    add_box(f"{name}_Torso", (0, 0, torso_z), (0.44, 0.26, 0.58), shirt_mat, col_chars, parent=root)
    add_sphere(f"{name}_Head", (0, 0, head_z), 0.19, skin_mat, col_chars, parent=root)
    add_sphere(f"{name}_Hair", (0, 0.04, head_z + 0.07), 0.18, mat_hair, col_chars, parent=root)
    if not seated:
        add_box(f"{name}_LegL", (-0.12, 0, 0.36), (0.16, 0.18, 0.72), shirt_mat, col_chars, parent=root)
        add_box(f"{name}_LegR", (0.12, 0, 0.36), (0.16, 0.18, 0.72), shirt_mat, col_chars, parent=root)
    return root

# 1. Bu Ratna (berdiri di kiri meja, memegang PROP_Sutil)
ch_ratna = build_character("CH_BuRatna", (-1.45, 0.15, 0.0), mat_ratna, mat_skin1, seated=False, rot_z=-58)
add_box("CH_BuRatna_Apron", (0, -0.145, 0.92), (0.34, 0.02, 0.62), mat_apron, col_chars, parent=ch_ratna)
# Pivot lengan sutil
ratna_arm_pivot = bpy.data.objects.new("CH_BuRatna_SutilArm", None)
ratna_arm_pivot.location = (0.28, -0.05, 1.18)
col_chars.objects.link(ratna_arm_pivot)
ratna_arm_pivot.parent = ch_ratna
add_cyl("PROP_Sutil_Handle", (0, -0.28, 0.18), 0.015, 0.42, mat_hair, col_props, rot=(math.radians(55), 0, 0), parent=ratna_arm_pivot)
add_box("PROP_Sutil_Blade", (0, -0.46, 0.34), (0.11, 0.015, 0.14), mat_metal, col_props, parent=ratna_arm_pivot)

# 2. Dodi (duduk kiri sofa, memegang PROP_Handuk tersembunyi sampai 01:11)
ch_dodi = build_character("CH_Dodi", (-0.50, 1.22, 0.0), mat_dodi, mat_skin1, seated=True, rot_z=8)
prop_handuk = add_box("PROP_Handuk", (0.30, -0.18, 0.55), (0.24, 0.07, 0.40), mat_towel, col_props, parent=ch_dodi)

# 3. Sinta (duduk tengah sofa, PROP_CabaiRawit di pipi)
ch_sinta = build_character("CH_Sinta", (0.50, 1.22, 0.0), mat_sinta, mat_skin1, seated=True, rot_z=0)
prop_cabai = add_sphere("PROP_CabaiRawit", (0.11, -0.155, 1.22), 0.030, mat_chili, col_props, parent=ch_sinta)

# 4. Bang Jago (duduk kanan sofa)
ch_jago = build_character("CH_BangJago", (1.50, 1.22, 0.0), mat_jago, mat_skin2, seated=True, rot_z=-12)

# ==========================================================
# 6. PENCAHAYAAN (Sore Hangat + Blackout di Ending)
# ==========================================================
# Lampu jendela sore (Golden Hour)
sun_data = bpy.data.lights.new(name="LIGHT_SoreWindow", type='SUN')
sun_data.energy = 3.2
sun_data.color = (1.0, 0.72, 0.42)
sun_obj = bpy.data.objects.new(name="LIGHT_SoreWindow", object_data=sun_data)
sun_obj.rotation_euler = (math.radians(52), math.radians(12), math.radians(-40))
col_lights.objects.link(sun_obj)

# Lampu gantung ruang tengah (akan padam di 77.6 detik!)
main_light_data = bpy.data.lights.new(name="LIGHT_LampuKos", type='AREA')
main_light_data.energy = 140.0
main_light_data.size = 1.6
main_light_data.color = (1.0, 0.88, 0.68)
main_light = bpy.data.objects.new(name="LIGHT_LampuKos", object_data=main_light_data)
main_light.location = (0.3, 0.4, 2.28)
col_lights.objects.link(main_light)

# Keyframe Blackout lampu padam pada 77.6 detik
f_blackout = sec_to_frame(77.6)
main_light_data.energy = 140.0
main_light_data.keyframe_insert(data_path="energy", frame=f_blackout - 2)
main_light_data.energy = 0.0
main_light_data.keyframe_insert(data_path="energy", frame=f_blackout)
sun_data.energy = 3.2
sun_data.keyframe_insert(data_path="energy", frame=f_blackout - 2)
sun_data.energy = 0.0
sun_data.keyframe_insert(data_path="energy", frame=f_blackout)

# ==========================================================
# 7. KEYFRAME BLOCKING AKSI SEDERHANA (Sinkron Audio)
# ==========================================================
def key_loc(obj, sec, loc):
    obj.location = loc
    obj.keyframe_insert(data_path="location", frame=sec_to_frame(sec))

def key_rot(obj, sec, rot_deg):
    obj.rotation_euler = tuple(math.radians(v) for v in rot_deg)
    obj.keyframe_insert(data_path="rotation_euler", frame=sec_to_frame(sec))

# Bu Ratna mengacungkan sutil saat interogasi & ending
key_rot(ratna_arm_pivot, 0.0, (-35, 0, 0))
key_rot(ratna_arm_pivot, 11.4, (0, 0, 0))
key_rot(ratna_arm_pivot, 39.2, (-35, 0, 0))
key_rot(ratna_arm_pivot, 51.0, (-42, 0, 0))
key_rot(ratna_arm_pivot, 64.6, (-48, 0, 0))
key_rot(ratna_arm_pivot, 75.0, (-55, 0, 0))

# Cabai rawit di pipi Sinta mengecil setelah diusap cepat di 22 detik
prop_cabai.scale = (1.0, 1.0, 1.0)
prop_cabai.keyframe_insert(data_path="scale", frame=sec_to_frame(21.8))
prop_cabai.scale = (0.35, 0.35, 0.35)
prop_cabai.keyframe_insert(data_path="scale", frame=sec_to_frame(24.0))

# Bang Jago berlutut dramatis di 53.0 detik
key_loc(ch_jago, 0.0, (1.50, 1.22, 0.0))
key_loc(ch_jago, 52.8, (1.50, 1.22, 0.0))
key_loc(ch_jago, 53.5, (1.42, 0.90, -0.32))

# Dodi mengangkat handuk saat mengaku makan dua di 71.0 detik
key_loc(prop_handuk, 0.0, (0.30, -0.18, 0.45))
key_loc(prop_handuk, 70.8, (0.30, -0.18, 0.45))
key_loc(prop_handuk, 71.5, (0.30, -0.25, 1.25))

# Sinta pelan-pelan berdiri kabur di 75.0 detik
key_loc(ch_sinta, 0.0, (0.50, 1.22, 0.0))
key_loc(ch_sinta, 74.8, (0.50, 1.22, 0.0))
key_loc(ch_sinta, 77.2, (0.72, 1.15, 0.25))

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
    ("SC01_SH01", 0.0,  (0.15, -3.55, 1.55), (0.20, 0.85, 0.95), 32),  # Wide Shot
    ("SC01_SH03", 6.2,  (-0.55, -0.85, 1.32), (-0.50, 1.22, 1.18), 50),# MCU Dodi
    ("SC01_SH02", 11.4, (0.45, -1.35, 1.48), (-1.35, 0.15, 1.32), 45), # Medium Bu Ratna
    ("SC01_SH04", 14.2, (0.55, -0.35, 1.28), (0.50, 1.22, 1.22), 68),  # Close-Up Sinta
    ("SC01_SH05", 33.0, (0.35, -0.65, 1.35), (1.45, 1.20, 1.18), 55),  # OTS Bang Jago
    ("SC01_SH06", 45.2, (0.15, -3.20, 1.50), (0.45, 1.10, 1.05), 35),  # Wide reaksi hening
    ("SC01_SH07", 51.0, (1.15, -0.55, 0.72), (1.42, 0.95, 0.92), 42),  # Low Angle Bang Jago berlutut
    ("SC01_SH08", 67.6, (1.28, -0.10, 0.96), (1.42, 0.90, 0.90), 65),  # CU Shock Bang Jago
    ("SC01_SH09", 71.0, (-0.45, -1.15, 1.35), (-0.42, 1.18, 1.15), 48),# Medium Dodi handuk
    ("SC01_SH10", 75.0, (0.15, -3.55, 1.55), (0.20, 0.85, 0.95), 32),  # Wide -> Blackout
]

for cam_name, start_sec, loc, target, lens in cam_specs:
    cam_obj = add_camera_aimed(cam_name, loc, target, lens)
    f = sec_to_frame(start_sec)
    marker = scene.timeline_markers.new(name=cam_name, frame=f)
    marker.camera = cam_obj
    if cam_name == "SC01_SH01":
        scene.camera = cam_obj

# ==========================================================
# 9. IMPORT AUDIO OTOMATIS KE VIDEO SEQUENCE EDITOR (JIKA ADA)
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
    print(f"[OK] Audio berhasil dimuat ke Sequencer: {audio_found}")
else:
    print("[INFO] Letakkan siapa_makan_gorengan_terakhir_drama_audio.mp3 di folder yang sama agar otomatis masuk VSE.")

print("[SELESAI] Scene 'Siapa yang Makan Gorengan Terakhir?' siap digunakan! Tekan Spasi untuk Play.")
