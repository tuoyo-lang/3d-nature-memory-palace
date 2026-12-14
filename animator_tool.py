from __future__ import annotations

import html
import json
from pathlib import Path
from contracts import MemoryPalacePlan


MOOD_PALETTE = {
    "misty_dawn": {"bg": "#0f172a", "fog": "#1e293b", "ground": "#14532d"},
    "golden_forest": {"bg": "#1c1917", "fog": "#292524", "ground": "#365314"},
    "twilight_ridge": {"bg": "#090d16", "fog": "#1e1b4b", "ground": "#1e3a5f"},
}


def render_3d_palace_html(plan: MemoryPalacePlan, output_path: Path) -> Path:
    """Deterministic visual tool: renders a self-contained Three.js 3D scene."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    palette = MOOD_PALETTE.get(plan.atmosphere_mood, MOOD_PALETTE["misty_dawn"])
    safe_title = html.escape(f"{plan.topic} — {plan.trail_theme}")
    stations_json = json.dumps([s.model_dump() for s in plan.stations])

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>{safe_title}</title>
  <style>
    body {{ margin: 0; overflow: hidden; background: {palette['bg']}; font-family: system-ui, sans-serif; color: #f8fafc; }}
    #hud {{ position: absolute; top: 16px; left: 16px; max-width: 360px; background: rgba(15, 23, 42, 0.82); padding: 14px 16px; border-radius: 10px; border: 1px solid rgba(148, 163, 184, 0.25); }}
    #hud h1 {{ margin: 0 0 6px 0; font-size: 16px; }}
    #station-info {{ font-size: 13px; line-height: 1.45; color: #cbd5e1; }}
  </style>
</head>
<body>
  <div id="hud">
    <h1>{safe_title}</h1>
    <div id="station-info">Click any floating 3D symbol along the trail to inspect its memory story.</div>
  </div>
  <script src="https://unpkg.com/three@0.160.0/build/three.min.js"></script>
  <script>
    const stations = {stations_json};
    const scene = new THREE.Scene();
    scene.background = new THREE.Color("{palette['bg']}");
    scene.fog = new THREE.FogExp2("{palette['fog']}", 0.035);

    const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 200);
    camera.position.set(0, 6, 14);

    const renderer = new THREE.WebGLRenderer({{ antialias: true }});
    renderer.setSize(window.innerWidth, window.innerHeight);
    document.body.appendChild(renderer.domElement);

    scene.add(new THREE.AmbientLight(0xffffff, 0.7));
    const sun = new THREE.DirectionalLight(0xfff1d0, 1.1);
    sun.position.set(10, 18, 8);
    scene.add(sun);

    const groundGeo = new THREE.PlaneGeometry(80, 80, 16, 16);
    const groundMat = new THREE.MeshStandardMaterial({{ color: "{palette['ground']}", flatShading: true }});
    const ground = new THREE.Mesh(groundGeo, groundMat);
    ground.rotation.x = -Math.PI / 2;
    scene.add(ground);

    const meshes = [];
    stations.forEach((s, idx) => {{
      const geom = s.symbol_shape === "orb"
        ? new THREE.IcosahedronGeometry(0.9, 1)
        : s.symbol_shape === "totem"
        ? new THREE.ConeGeometry(0.8, 1.8, 5)
        : new THREE.OctahedronGeometry(0.95, 0);
      const mat = new THREE.MeshStandardMaterial({{ color: s.accent_hex, flatShading: true, emissive: s.accent_hex, emissiveIntensity: 0.25 }});
      const mesh = new THREE.Mesh(geom, mat);
      const x = (idx - (stations.length - 1) / 2) * 4.5;
      const z = -idx * 2.5;
      mesh.position.set(x, 2.2, z);
      mesh.userData = s;
      scene.add(mesh);
      meshes.push(mesh);
    }});

    const raycaster = new THREE.Raycaster();
    const pointer = new THREE.Vector2();
    window.addEventListener("click", (e) => {{
      pointer.x = (e.clientX / window.innerWidth) * 2 - 1;
      pointer.y = -(e.clientY / window.innerHeight) * 2 + 1;
      raycaster.setFromCamera(pointer, camera);
      const hits = raycaster.intersectObjects(meshes);
      if (hits.length > 0) {{
        const s = hits[0].object.userData;
        document.getElementById("station-info").innerHTML =
          `<strong>${{s.station_index}}. ${{s.landmark_name}} — ${{s.concept_title}}</strong><br/>${{s.vivid_story}}`;
      }}
    }});

    function animate() {{
      requestAnimationFrame(animate);
      const t = performance.now() * 0.0015;
      meshes.forEach((m, i) => {{
        m.rotation.y += 0.01;
        m.position.y = 2.2 + Math.sin(t + i) * 0.35;
      }});
      renderer.render(scene, camera);
    }}
    animate();
  </script>
</body>
</html>
"""
    output_path.write_text(html_doc, encoding="utf-8")
    return output_path
