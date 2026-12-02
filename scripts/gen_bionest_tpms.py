#!/usr/bin/env python3
"""Stage 1: 纯数学 3D 隐式极小曲面流场（Curved & Graded I-WP TPMS）生成 BioNest Pillow 实体高模。

彻底解决 2D 投影拉伸与死板重复感：
- 真三维各向同性 I-WP 四瓣/八向星花极小曲面：枕顶、头窝、45° 枕肩、90° 侧壁全角度 0 拉伸
- 顺应云豆形颈弧与中央头窝的有机流线坐标 + 头窝细密/两翼舒展的疏密呼吸渐变场
- 光滑隐式布尔交集 (smooth_max) 自动生成温润圆角外收口 + 连通域清理孤立微粒（100% 单连通可 3D 打印）
- 2 轮不缩水 Taubin 光顺，表面如光固化角蛋白陶瓷般丝滑
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np
from skimage.measure import marching_cubes

OUT_DIR = Path("/tmp/bionest_3d")


def smin(a: np.ndarray, b: np.ndarray, k: float) -> np.ndarray:
    """Polynomial smooth minimum (soft union)."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1.0 - h) + a * h - k * h * (1.0 - h)


def smax(a: np.ndarray, b: np.ndarray, k: float) -> np.ndarray:
    """Polynomial smooth maximum (soft intersection / rounded subtraction)."""
    return -smin(-a, -b, k)


def taubin_smooth(verts: np.ndarray, faces: np.ndarray, iterations: int = 3, lam: float = 0.45, mu: float = -0.48) -> np.ndarray:
    """向量化 Taubin (λ/μ) 光顺：消除体素阶梯同时严格保持体积与细丝粗细不缩水。"""
    n_v = len(verts)
    # Build undirected edge list from triangle faces
    e01 = faces[:, [0, 1]]
    e12 = faces[:, [1, 2]]
    e20 = faces[:, [2, 0]]
    edges = np.concatenate([e01, e12, e20, e01[:, ::-1], e12[:, ::-1], e20[:, ::-1]], axis=0)
    src = edges[:, 0]
    dst = edges[:, 1]
    deg = np.bincount(src, minlength=n_v).astype(np.float32)
    inv_deg = np.where(deg > 0, 1.0 / deg, 0.0)[:, None]

    v = verts.astype(np.float32, copy=True)
    for _ in range(iterations):
        for w in (lam, mu):
            avg = np.zeros_like(v)
            np.add.at(avg, src, v[dst])
            avg *= inv_deg
            v += w * (avg - v)
    return v


def keep_largest_component(verts: np.ndarray, faces: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """用快速并查集只保留最大单连通实体，彻底清除边界处任何悬浮微粒。"""
    n_v = len(verts)
    parent = np.arange(n_v, dtype=np.int32)

    # Fast vectorized union-find via iterative pointer jumping on triangle edges
    a = faces[:, 0]
    b = faces[:, 1]
    c = faces[:, 2]
    u = np.concatenate([a, b, c])
    v = np.concatenate([b, c, a])

    # Label propagation (converges in ~35 vectorized passes for connected lattice!)
    labels = np.arange(n_v, dtype=np.int32)
    for _ in range(60):
        lu = labels[u]
        lv = labels[v]
        mn = np.minimum(lu, lv)
        changed = (mn < lu) | (mn < lv)
        if not np.any(changed):
            break
        np.minimum.at(labels, u[changed], mn[changed])
        np.minimum.at(labels, v[changed], mn[changed])
        # Pointer compression
        labels = labels[labels]

    # Pick largest component by face count
    f_labels = labels[faces[:, 0]]
    uniq, counts = np.unique(f_labels, return_counts=True)
    main_label = uniq[np.argmax(counts)]
    keep_f = f_labels == main_label
    removed_f = int((~keep_f).sum())
    faces_clean = faces[keep_f]

    # Compact unused vertices
    used_v = np.unique(faces_clean.ravel())
    remap = np.full(n_v, -1, dtype=np.int32)
    remap[used_v] = np.arange(len(used_v), dtype=np.int32)
    verts_clean = verts[used_v]
    faces_clean = remap[faces_clean]
    print(f"Connectivity cleanup: kept {len(faces_clean):,} faces, removed {removed_f:,} tiny floating fragments")
    return verts_clean, faces_clean


def build_tpms_pillow(nx: int = 440, ny: int = 280, nz: int = 112, out_npz: Path | None = None) -> Path:
    t0 = time.time()
    # Physical bounding box (meters): covers 36cm x 23.6cm x 9.6cm with comfortable SDF margin
    x_min, x_max = -0.186, 0.186
    y_min, y_max = -0.116, 0.126
    z_min, z_max = -0.004, 0.094

    xs = np.linspace(x_min, x_max, nx, dtype=np.float32)
    ys = np.linspace(y_min, y_max, ny, dtype=np.float32)
    zs = np.linspace(z_min, z_max, nz, dtype=np.float32)
    dx, dy, dz = float(xs[1] - xs[0]), float(ys[1] - ys[0]), float(zs[1] - zs[0])
    print(f"Voxel grid: {nx}x{ny}x{nz} ({nx*ny*nz/1e6:.2f}M voxels), pitch = {dx*1000:.2f}mm")

    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")

    # =========================================================================
    # 1) 精确云豆形人体工学婴幼儿枕 SDF（< 0 为枕体内部，0 为外表面）
    # =========================================================================
    Rx = np.float32(0.174)
    xn = X / Rx
    # 云豆形微笑弯曲：后缘饱满拱起、前缘柔凹贴合宝宝颈部
    bend = np.float32(0.027) * np.exp(np.float32(-2.6) * xn * xn)
    # 两侧耳翼饱满加宽
    ry_x = np.float32(0.100) * (np.float32(1.0) + np.float32(0.12) * np.exp(np.float32(-4.0) * (np.abs(xn) - np.float32(0.58)) ** 2))
    yc = (Y - bend) / ry_x
    zc = (Z - np.float32(0.044)) / np.float32(0.044)

    # 饱满大圆弧超椭球外壳（各向圆润如云朵，绝不尖锐！）
    p = np.float32(2.35)
    r3 = (np.abs(xn) ** p + np.abs(yc) ** p + np.abs(zc) ** p) ** (np.float32(1.0) / p)
    sdf_outer = (r3 - np.float32(1.0)) * np.float32(0.064)

    # 中央后脑头窝（平滑碗状压模做大圆角布尔差集，贴合婴儿头型）
    bx = X / np.float32(0.088)
    by = (Y - np.float32(0.006)) / np.float32(0.068)
    bz = (Z - np.float32(0.104)) / np.float32(0.056)
    sdf_bowl = (np.sqrt(bx * bx + by * by + bz * bz + np.float32(1e-6)) - np.float32(1.0)) * np.float32(0.062)
    sdf_pillow = smax(sdf_outer, -sdf_bowl, k=0.024)

    # 前缘颈弧微降（仰睡 0.5-1cm 贴合，两翼 2-3cm 饱满护托）
    nx_d = X / np.float32(0.072)
    ny_d = (Y + np.float32(0.066)) / np.float32(0.052)
    nz_d = (Z - np.float32(0.095)) / np.float32(0.050)
    sdf_neck = (np.sqrt(nx_d * nx_d + ny_d * ny_d + nz_d * nz_d + np.float32(1e-6)) - np.float32(1.0)) * np.float32(0.052)
    sdf_pillow = smax(sdf_pillow, -sdf_neck, k=0.022)

    # 底部柔和贴地压平（大圆角过渡，稳稳接触展台产生柔和投影）
    sdf_pillow = smax(sdf_pillow, np.float32(0.004) - Z, k=0.014)

    # =========================================================================
    # 2) 有机流线呼吸坐标系（顺应豆形颈弧与中央头窝，头窝细密聚拢 ↔ 两翼舒展呼吸！）
    # =========================================================================
    # ① 沿云豆形脊线自然微笑弯曲流淌
    y_flow = Y - np.float32(0.88) * bend

    # ② 沿头窝轮廓柔和随形起伏（让纹路顺着碗状凹槽与两翼起伏自然呼吸！）
    cradle_field = np.exp(-((X / np.float32(0.088)) ** 2) - (((Y - np.float32(0.004)) / np.float32(0.068)) ** 2))
    z_flow = Z + np.float32(0.022) * cradle_field

    # ③ 明显的空间疏密呼吸渐变：头窝与颈弧细腻柔密（~9.8mm），向饱满两翼自然舒展放大（~13.2mm）
    r_radial2 = (X / np.float32(0.145)) ** 2 + (y_flow / np.float32(0.095)) ** 2
    breath_scale = np.float32(1.22) - np.float32(0.32) * np.tanh(np.float32(0.95) * r_radial2)

    # 轻柔对称的仿生流线弧度（仿寿带鸟巢羽毛与地衣交织走势，打破直线机械重复感！）
    flow_wave_y = np.float32(0.0042) * np.cos(X * np.float32(18.0)) * (np.float32(1.0) - np.float32(0.35) * cradle_field)
    flow_wave_x = np.float32(0.0032) * np.sin(y_flow * np.float32(26.0)) * np.sign(X) * np.tanh(np.abs(X) * np.float32(18.0))

    # 精致高定晶格基准波长 11.4 mm（体心双节点 -> 精细蕾丝级四瓣星花！）
    base_k = np.float32(2.0 * np.pi / 0.0114)
    u0 = (X + flow_wave_x) * base_k * breath_scale
    v0 = (y_flow + flow_wave_y) * base_k * breath_scale
    # 水平面微旋 45° 让四瓣星花呈优雅菱形花海排布（与原图四瓣走向完美呼应！）
    c45 = np.float32(0.70710678)
    U = c45 * (u0 - v0)
    V = c45 * (u0 + v0)
    W = z_flow * base_k * (np.float32(0.94) + np.float32(0.16) * breath_scale)

    # =========================================================================
    # 3) 真三维各向同性 I-WP 纤细四瓣星花极小曲面骨架（高通透度 + 精致丝径）
    # =========================================================================
    cU, cV, cW = np.cos(U), np.cos(V), np.cos(W)
    g_iwp = np.float32(2.0) * (cU * cV + cV * cW + cW * cU) - (
        np.float32(2.0) * cU * cU + np.float32(2.0) * cV * cV + np.float32(2.0) * cW * cW - np.float32(3.0)
    )

    # 纤细优雅的呼吸壁厚场：
    # - 提高 t_iso 使丝线更纤细精致、孔洞更通透深邃（彻底告别粗孔海绵感！）
    # - 头窝更纤柔通透 (t_iso ~ 1.62)，两翼略饱满扎实 (t_iso ~ 1.32)
    # - 最外表面极薄层微润收口，保持轮廓圆润连贯无悬浮碎屑
    edge_band = np.exp(-((sdf_pillow / np.float32(0.0032)) ** 2))
    t_iso = np.float32(1.30) + np.float32(0.32) * cradle_field - np.float32(0.16) * edge_band

    sdf_lattice = (t_iso - g_iwp) * np.float32(0.0017)

    # 光滑圆角布尔交集（1.8mm 精致圆角收口）
    sdf_final = smax(sdf_pillow, sdf_lattice, k=0.0018)

    del X, Y, Z, u0, v0, U, V, W, cU, cV, cW, g_iwp, sdf_outer, sdf_bowl, sdf_neck, sdf_lattice, sdf_pillow

    print(f"Field evaluated in {time.time() - t0:.2f}s. Running marching cubes...")
    t1 = time.time()
    verts, faces, _, _ = marching_cubes(sdf_final, level=0.0, spacing=(dx, dy, dz))
    verts = verts.astype(np.float32)
    verts[:, 0] += x_min
    verts[:, 1] += y_min
    verts[:, 2] += z_min
    faces = faces.astype(np.int32)
    print(f"Marching cubes: {len(verts):,} verts, {len(faces):,} tris in {time.time() - t1:.2f}s")

    t2 = time.time()
    verts, faces = keep_largest_component(verts, faces)
    print(f"Connected check done in {time.time() - t2:.2f}s")

    t3 = time.time()
    verts = taubin_smooth(verts, faces, iterations=2, lam=0.45, mu=-0.47)
    print(f"Taubin smoothing done in {time.time() - t3:.2f}s")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dest = out_npz or (OUT_DIR / "bionest_tpms_mesh.npz")
    np.savez(dest, verts=verts, faces=faces)
    print(f"Saved mesh -> {dest} ({dest.stat().st_size / (1024*1024):.1f} MB), total {time.time() - t0:.2f}s")
    return dest


if __name__ == "__main__":
    import sys
    nx = int(sys.argv[sys.argv.index("--nx") + 1]) if "--nx" in sys.argv else 500
    ny = int(sys.argv[sys.argv.index("--ny") + 1]) if "--ny" in sys.argv else 320
    nz = int(sys.argv[sys.argv.index("--nz") + 1]) if "--nz" in sys.argv else 128
    build_tpms_pillow(nx=nx, ny=ny, nz=nz)
